const idleReadingLimit = 120000;
const minimumAudioTime = 60000;
const samplePeriod = 5000;
const checkpointPeriod = 15000;
let timedVisit;
let currentCompletion;
const chapterCounts = new Map();

function durationLabel(milliseconds) {
  const seconds = Math.floor(milliseconds / 1000);
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor(seconds / 60) % 60;
  return [hours && `${hours}h`, minutes && `${minutes}m`, (!hours || seconds % 60) && `${seconds % 60}s`]
    .filter(Boolean).join(" ");
}

function sumSamples(samples = {}) {
  return Object.values(samples).reduce((total, value) => total + value, 0);
}

function updateReadingStats(preferred) {
  const today = $("today-time");
  if (!today) return;
  today.textContent = durationLabel(sumSamples(readingProfile.dailyTime?.[localDate()]));
  $("all-time").textContent = durationLabel(sumSamples(readingProfile.totalTime));
  const panel = $("version-completion");
  panel.hidden = !preferred;
  currentCompletion = preferred?.id;
  if (!preferred) return;
  $("completion-version").textContent = preferred.name;
  const completed = readingProfile.completed.filter(chapter => chapter.split("/")[1] === preferred.id).length;
  const total = chapterCounts.get(preferred.id) || Number(preference(`scripture-chapter-count:${preferred.id}`));
  $("completion-bar").hidden = !total;
  if (total) {
    $("completion-bar").max = total;
    $("completion-bar").value = completed;
  }
  $("completion-count").textContent = total
    ? `${completed} of ${total} chapters read · ${(completed * 100 / total).toFixed(1)}%`
    : `${completed} chapters read`;

  if (!total && !chapterCounts.has(preferred.id)) {
    chapterCounts.set(preferred.id, 0);
    fetch(`/api/chapter-count/${preferred.id}`).then(response => {
      if (!response.ok) throw new Error("Chapter count unavailable");
      return response.json();
    }).then(result => {
      rememberChapterCount(preferred.id, result.total);
      if (currentCompletion === preferred.id) updateReadingStats(preferred);
    }).catch(() => {});
  }
}

function rememberChapterCount(id, total) {
  if (!Number.isInteger(total) || total < 1 || chapterCounts.get(id) === total) return;
  chapterCounts.set(id, total);
  preference(`scripture-chapter-count:${id}`, total);
}

function readingTimeMode(visit, now) {
  const selected = document.querySelector("#verse-dialog[open], #image-dialog[open]");
  if (!timeMetrics().length) return null;
  if (loadedChapter === visit.chapter && chapterPlayer && !chapterPlayer.paused &&
      !chapterPlayer.seeking && !chapterPlayer.ended) return "audio";
  if (!document.hidden && document.hasFocus() && !selected && now < visit.activeUntil) return "text";
  return null;
}

function addReadingInterval(target, start, end) {
  while (start < end) {
    const date = new Date(start);
    const day = [date.getFullYear(), date.getMonth() + 1, date.getDate()]
      .map(part => String(part).padStart(2, "0")).join("-");
    date.setHours(24, 0, 0, 0);
    const boundary = Math.min(end, date.getTime());
    target[day] = (target[day] || 0) + boundary - start;
    start = boundary;
  }
}

function sampleReadingTime(nextMode = true) {
  const visit = timedVisit;
  if (!visit) return;
  if (visit.epoch !== readingProfile.statsEpoch) {
    timedVisit = undefined;
    if (nextMode) startReadingTime(visit.chapter);
    return;
  }
  const now = Date.now();
  const audioPosition = chapterPlayer?.currentTime ?? 0;
  const elapsed = now - visit.sampledAt;
  if (elapsed > 0 && visit.mode === "text" && elapsed <= samplePeriod * 3) {
    addReadingInterval(visit.time, visit.sampledAt, Math.min(now, visit.activeUntil));
  } else if (elapsed > 0 && visit.mode === "audio" && loadedChapter === visit.chapter && !chapterPlayer.seeking) {
    // Background timers can run late. Credit only media progress, capped at elapsed wall time.
    const played = (audioPosition - visit.audioPosition) * 1000;
    if (played > 0 && played <= elapsed * Math.max(visit.playbackRate, 1) + 500) {
      const duration = Math.min(played, elapsed);
      addReadingInterval(visit.audio, now - duration, now);
    }
  }
  visit.sampledAt = now;
  visit.audioPosition = audioPosition;
  visit.playbackRate = chapterPlayer?.playbackRate ?? 1;
  visit.mode = nextMode ? readingTimeMode(visit, now) : null;
  displayChapterTime();
}

function qualifiedTime(visit) {
  const time = { ...visit.time };
  const audioTotal = Object.values(visit.audio).reduce((sum, value) => sum + value, 0);
  if (audioTotal >= minimumAudioTime) {
    for (const [day, value] of Object.entries(visit.audio)) time[day] = (time[day] || 0) + value;
  }
  return time;
}

function timeMetrics() {
  return ["chapterTime", "dailyTime", "totalTime"].filter(trackingEnabled);
}

function displayChapterTime() {
  const output = $("chapter-time");
  const visit = timedVisit;
  if (!output || !visit) return;
  const relevant = readingProfile.chapterTime?.[visit.chapter] ?? {};
  const currentTimers = new Set(Object.values(visit.timers));
  const previous = sumSamples(Object.fromEntries(Object.entries(relevant).filter(([id]) => !currentTimers.has(id))));
  const current = trackingEnabled("chapterTime") ? sumSamples(qualifiedTime(visit)) : 0;
  output.hidden = !trackingEnabled("chapterTime") && !previous;
  output.textContent = `${durationLabel(previous + current)} spent on this chapter`;
}

function checkpointReadingTime() {
  const visit = timedVisit;
  if (!visit || visit.epoch !== readingProfile.statsEpoch) return;
  const metrics = timeMetrics();
  if (!metrics.length) return;
  for (const [day, value] of Object.entries(qualifiedTime(visit))) {
    const elapsed = Math.floor(value);
    if (elapsed <= (visit.saved[day] || 0)) continue;
    visit.saved[day] = elapsed;
    const timer = visit.timers[day] ??= Array.from(crypto.getRandomValues(new Uint8Array(16)),
      byte => byte.toString(16).padStart(2, "0")).join("");
    const details = { timer, elapsed, statsEpoch: visit.epoch };
    if (metrics.includes("dailyTime")) details.day = day;
    if (metrics.includes("chapterTime")) details.chapter = visit.chapter;
    queueStatChange(metrics, details);
  }
  visit.checkpoint = Date.now();
}

function startReadingTime(chapter) {
  if (timedVisit?.chapter === chapter) return;
  finishReadingTime();
  const now = Date.now();
  timedVisit = { chapter, epoch: readingProfile.statsEpoch, activeUntil: 0, time: {}, audio: {}, saved: {}, timers: {},
    sampledAt: now, checkpoint: now, audioPosition: chapterPlayer?.currentTime ?? 0, mode: null };
  sampleReadingTime();
}

function finishReadingTime() {
  sampleReadingTime(false);
  checkpointReadingTime();
  timedVisit = undefined;
}

function noteReadingScroll() {
  if (!timedVisit || document.hidden || !document.hasFocus() ||
      document.querySelector("#verse-dialog[open], #image-dialog[open]")) return;
  const chapter = timedVisit.chapter;
  sampleReadingTime(false);
  if (!timedVisit) startReadingTime(chapter);
  timedVisit.activeUntil = Date.now() + idleReadingLimit;
  sampleReadingTime();
}

function readingTimeTransition() {
  sampleReadingTime();
  if (timedVisit && (document.hidden || !timedVisit.mode)) checkpointReadingTime();
}

window.addEventListener("focus", readingTimeTransition);
window.addEventListener("blur", readingTimeTransition);
window.addEventListener("pagehide", readingTimeTransition);
window.addEventListener("pageshow", readingTimeTransition);
document.addEventListener("visibilitychange", readingTimeTransition);

const readingDialogObserver = new MutationObserver(readingTimeTransition);
for (const id of ["verse-dialog", "image-dialog"]) {
  const dialog = document.getElementById(id);
  if (dialog) readingDialogObserver.observe(dialog, { attributes: true, attributeFilter: ["open"] });
}

for (const event of ["playing", "pause", "waiting", "seeking", "seeked", "ended", "ratechange"]) {
  chapterPlayer?.addEventListener(event, readingTimeTransition);
}

setInterval(() => {
  if (!timedVisit) return;
  sampleReadingTime();
  if (Date.now() - timedVisit.checkpoint >= checkpointPeriod) checkpointReadingTime();
}, samplePeriod);
