const chapterPlayer = document.getElementById("chapter-audio");
const listenButton = document.getElementById("listen-toggle");
const listenStatus = document.getElementById("listen-status");
let listenChapter;
let loadedChapter;
let loadedAudioRequest;
let playRequested = false;
let playbackCounted = false;
let playbackEpoch;
let audioLoadController;
let nextAudio;

function clearPendingAudio() {
  audioLoadController?.abort();
  audioLoadController = undefined;
}

function listeningRoute(hash) {
  return /^#read\/([\w-]+)\/(\d+)\/(\d+)/.exec(hash)?.[0];
}

function updateListenButton() {
  listenButton.textContent = playRequested ? "⏸ Pause" : "▶ Play";
  listenButton.setAttribute("aria-label", playRequested ? "Pause chapter" : "Play chapter");
}

function stopListeningUnless(route) {
  if (!chapterPlayer || route === loadedChapter) return;
  if (playRequested && loadedChapter === listenChapter?.route && route && route === listenChapter.next) {
    playListeningChapter(route);
    return;
  }
  countChapterPlayback();
  clearPendingAudio();
  nextAudio?.controller.abort();
  nextAudio = undefined;
  playRequested = false;
  loadedChapter = undefined;
  loadedAudioRequest = undefined;
  chapterPlayer.pause();
  if (chapterPlayer.hasAttribute("src")) {
    chapterPlayer.removeAttribute("src");
    chapterPlayer.load();
  }
  listenStatus.textContent = "";
  updateListenButton();
  if ("mediaSession" in navigator) navigator.mediaSession.metadata = null;
}

function selectListeningChapter(chapter) {
  if (!chapterPlayer) return;
  listenChapter = chapter;
  if (loadedChapter === chapter.route && playRequested) prepareNextAudio();
  if (!("mediaSession" in navigator)) return;
  navigator.mediaSession.metadata = new MediaMetadata({
    title: chapter.title,
    artist: chapter.edition,
    album: chapter.book,
  });
  navigator.mediaSession.setActionHandler("nexttrack", chapter.next ? advanceListening : null);
}

function chapterAudioRequest(route) {
  const translationLanguage = route.split("/")[1].split("_")[0];
  const engine = readingProfile.settings.audioEngine || "kokoro";
  const setting = engine === "edge" ? "edgeAudioVoices" : "audioVoices";
  const voice = readingProfile.settings[setting]?.[translationLanguage];
  const params = new URLSearchParams({ engine });
  if (engine !== "espeak" && voice) params.set("voice", voice);
  return { engine, url: `${route.replace("#read/", "/api/audio/")}?${params}` };
}

async function waitForChapterAudio(url, signal, onGenerating) {
  while (!signal.aborted) {
    const response = await fetch(url, { method: "HEAD", cache: "no-store", signal });
    if (response.status === 200) return;
    if (response.status !== 202) throw new Error(`Audio request failed (${response.status})`);
    onGenerating?.();
    const retrySeconds = Number(response.headers.get("Retry-After")) || 2;
    await new Promise(resolve => setTimeout(resolve, retrySeconds * 1000));
  }
}

function prepareNextAudio() {
  if (!listenChapter?.next || loadedChapter !== listenChapter.route) return;
  const { url } = chapterAudioRequest(listenChapter.next);
  if (nextAudio?.url === url) return;
  nextAudio?.controller.abort();
  const request = { url, ready: false, controller: new AbortController() };
  nextAudio = request;
  void waitForChapterAudio(url, request.controller.signal).then(() => {
    request.ready = !request.controller.signal.aborted;
  }).catch(() => {});
}

function playListeningChapter(route) {
  if (!route) return;
  const { engine, url } = chapterAudioRequest(route);
  if (loadedChapter !== route || loadedAudioRequest !== url || chapterPlayer.error) {
    const resetPlaybackCount = loadedChapter !== route || chapterPlayer.error;
    countChapterPlayback();
    sampleReadingTime(false);
    checkpointReadingTime();
    clearPendingAudio();
    chapterPlayer.pause();
    chapterPlayer.removeAttribute("src");
    chapterPlayer.load();
    if (resetPlaybackCount) {
      playbackCounted = false;
      playbackEpoch = readingProfile.statsEpoch;
    }
    loadedChapter = route;
    loadedAudioRequest = url;
  }
  playRequested = true;
  listenStatus.textContent = chapterPlayer.hasAttribute("src") ? "" : "Preparing chapter audio…";
  updateListenButton();
  if (audioLoadController) return;
  const controller = new AbortController();
  audioLoadController = controller;
  void (async () => {
    try {
      if (!chapterPlayer.hasAttribute("src")) {
        const prepared = nextAudio?.url === url && nextAudio.ready;
        nextAudio?.controller.abort();
        nextAudio = undefined;
        if (!prepared) {
          await waitForChapterAudio(url, controller.signal, () => {
            listenStatus.textContent = `Preparing chapter audio with ${engine === "edge" ? "Edge TTS" : engine === "espeak" ? "eSpeak" : "Kokoro"}…`;
          });
        }
        if (controller.signal.aborted) return;
        chapterPlayer.src = url;
      }
      await chapterPlayer.play();
    } catch (error) {
      if (controller.signal.aborted || loadedChapter !== route || error.name === "AbortError") return;
      playRequested = false;
      updateListenButton();
      listenStatus.textContent = error.name === "NotAllowedError"
        ? "Tap Play to continue listening." : "Could not prepare this chapter. Check your connection or try another speech engine.";
    } finally {
      if (audioLoadController === controller) audioLoadController = undefined;
    }
  })();
}

function pauseListening() {
  playRequested = false;
  audioLoadController?.abort();
  audioLoadController = undefined;
  chapterPlayer.pause();
  listenStatus.textContent = "";
  updateListenButton();
}

function countChapterPlayback() {
  if (playbackCounted || !loadedChapter ||
      !Number.isFinite(chapterPlayer.duration) || chapterPlayer.duration <= 0) return;
  let playedSeconds = 0;
  for (let index = 0; index < chapterPlayer.played.length; index++) {
    playedSeconds += chapterPlayer.played.end(index) - chapterPlayer.played.start(index);
  }
  if (playedSeconds >= chapterPlayer.duration / 4) {
    playbackCounted = true;
    recordReading(loadedChapter, playbackEpoch);
  }
}

function advanceListening() {
  if (!listenChapter?.next || loadedChapter !== listenChapter.route) {
    pauseListening();
    return;
  }
  countChapterPlayback();
  const next = listenChapter.next;
  location.hash = next;
  playListeningChapter(next);
}

if (chapterPlayer) {
  listenButton.addEventListener("click", () => {
    if (playRequested) pauseListening();
    else playListeningChapter(listenChapter?.route);
  });
  chapterPlayer.addEventListener("playing", () => {
    listenStatus.textContent = "";
    playRequested = true;
    updateListenButton();
    prepareNextAudio();
  });
  chapterPlayer.addEventListener("pause", () => {
    countChapterPlayback();
    if (chapterPlayer.ended || !chapterPlayer.paused || !chapterPlayer.hasAttribute("src")) return;
    playRequested = false;
    updateListenButton();
  });
  chapterPlayer.addEventListener("timeupdate", countChapterPlayback);
  chapterPlayer.addEventListener("ended", () => {
    sampleReadingTime(false);
    checkpointReadingTime();
    countChapterPlayback();
    if (playRequested) advanceListening();
  });
  for (const event of ["visibilitychange", "pagehide", "pageshow"]) {
    (event === "visibilitychange" ? document : window).addEventListener(event, countChapterPlayback);
  }
  if ("mediaSession" in navigator) {
    navigator.mediaSession.setActionHandler("play", () => playListeningChapter(listenChapter?.route));
    navigator.mediaSession.setActionHandler("pause", pauseListening);
  }
}
