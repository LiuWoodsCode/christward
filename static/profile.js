const defaultSections = ["Daily verse", "Encouragement"];
const homeSectionNames = ["Daily verse", "Random verses"];
const emptyProfile = () => ({ settings: {}, days: {}, streakDays: [], completed: [], last: "", statsEpoch: 0 });
let readingPhrase = "";
let readingProfile = emptyProfile();
let pendingChanges = [];
let syncingProfile = null;
let changingProfile = false;
let deletingStats = false;
let verseTopics = {};
let audiobookVoices = {};
let edgeAudiobookVoices;
let edgeVoiceLoad;
let edgeVoiceLoadFailed = false;
const sectionVerses = new Map();

async function profileRequest(path = "", { method = "GET", phrase = readingPhrase, changes } = {}) {
  const headers = { "X-Reading-Phrase": phrase };
  if (changes) headers["Content-Type"] = "application/json";
  const response = await fetch(`/api/profile${path}`, {
    method, headers, body: changes ? JSON.stringify(changes) : undefined, cache: "no-store", keepalive: Boolean(changes) && JSON.stringify(changes).length < 60000,
  });
  if (!response.ok) throw new Error(response.status === 404
    ? "That passphrase was not found on this server."
    : response.status === 400 ? "Enter the four words from your reading profile." : "Could not reach your reading profile.");
  return response.json();
}

function saveProfile() {
  if (!readingPhrase) return;
  preference("scripture-profile-phrase", readingPhrase);
  preference(`scripture-profile:${readingPhrase}`, JSON.stringify({ readingProfile, pendingChanges }));
}

function trackingEnabled(metric) {
  return readingProfile.settings.tracking?.[metric] !== false;
}

function addStatTime(profile, metrics, day, chapter, timer, elapsed) {
  const buckets = [];
  if (metrics.includes("chapterTime")) buckets.push((profile.chapterTime ??= {})[chapter] ??= {});
  if (metrics.includes("dailyTime")) buckets.push((profile.dailyTime ??= {})[day] ??= {});
  if (metrics.includes("totalTime")) buckets.push(profile.totalTime ??= {});
  if (metrics.includes("chapterTime") && metrics.includes("dailyTime")) {
    const editions = (profile.versionTime ??= {})[day] ??= {};
    buckets.push(editions[chapter.split("/")[1]] ??= {});
  }
  for (const samples of buckets) samples[timer] = Math.max(samples[timer] || 0, elapsed);
}

function normalizeProfile(profile) {
  if (profile.statsEpoch !== undefined) return profile;
  profile.statsEpoch = 0;
  profile.streakDays = Object.keys(profile.days);
  profile.completed = [...new Set(Object.values(profile.days).flat())];
  for (const [day, chapters] of Object.entries(profile.readingTime || {})) {
    for (const [chapter, timers] of Object.entries(chapters)) {
      for (const [timer, elapsed] of Object.entries(timers)) {
        addStatTime(profile, ["chapterTime", "dailyTime", "totalTime"], day, chapter, `${day}/${timer}`, elapsed);
      }
    }
  }
  delete profile.readingTime;
  return profile;
}

function applyLocalChange(change) {
  if (change.settings) {
    const { tracking, audioVoices, edgeAudioVoices, ...settings } = change.settings;
    Object.assign(readingProfile.settings, settings);
    if (tracking) Object.assign(readingProfile.settings.tracking ??= {}, tracking);
    for (const [name, updates, catalog] of [
      ["audioVoices", audioVoices, audiobookVoices],
      ["edgeAudioVoices", edgeAudioVoices, undefined],
    ]) {
      if (!updates) continue;
      const choices = readingProfile.settings[name] ??= {};
      for (const [code, voice] of Object.entries(updates)) {
        if (voice === null || voice === catalog?.[code]?.default) delete choices[code];
        else choices[code] = voice;
      }
    }
  }
  if ((change.statsEpoch ?? 0) !== readingProfile.statsEpoch) return;
  const { day, chapter } = change;
  const metrics = (change.metrics || (day ? (change.timer ? ["chapterTime", "dailyTime", "totalTime"] :
    change.positionOnly ? ["position"] : ["position", "streak", "chapters", "completion"]) : []))
    .filter(trackingEnabled);
  if (change.timer) addStatTime(readingProfile, metrics, day, chapter,
    change.metrics ? change.timer : `${day}/${change.timer}`, change.elapsed);
  if (metrics.includes("streak") && !readingProfile.streakDays.includes(day)) readingProfile.streakDays.push(day);
  if (metrics.includes("chapters")) {
    const chapters = readingProfile.days[day] ??= [];
    if (!chapters.includes(chapter)) chapters.push(chapter);
  }
  if (metrics.includes("completion") && !readingProfile.completed.includes(chapter)) {
    readingProfile.completed.push(chapter);
  }
  if (metrics.includes("position") && day >= (readingProfile.lastDay || "")) {
    readingProfile.last = chapter;
    readingProfile.lastDay = day;
  }
}

function queueStatChange(metrics, details) {
  if (metrics.length) queueProfileChange({ metrics, statsEpoch: readingProfile.statsEpoch, ...details });
}

function queueProfileChange(change) {
  applyLocalChange(change);
  pendingChanges.push(change);
  saveProfile();
  void syncProfile();
}

function syncProfile() {
  if (syncingProfile || deletingStats || !readingPhrase) return syncingProfile;
  syncingProfile = (async () => {
    try {
      do {
        const changes = pendingChanges.slice(0, 100);
        const remote = await profileRequest("", changes.length ? { method: "PATCH", changes } : {});
        pendingChanges.splice(0, changes.length);
        readingProfile = normalizeProfile(remote);
        pendingChanges.forEach(applyLocalChange);
        saveProfile();
      } while (pendingChanges.length);
    } catch {
      saveProfile();
    } finally {
      syncingProfile = null;
    }
  })();
  return syncingProfile;
}

function localDate(offset = 0) {
  const now = new Date();
  now.setDate(now.getDate() + offset);
  return [now.getFullYear(), now.getMonth() + 1, now.getDate()]
    .map(part => String(part).padStart(2, "0")).join("-");
}

function recordReading(chapter, epoch = readingProfile.statsEpoch) {
  if (epoch !== readingProfile.statsEpoch) return;
  const day = localDate();
  const metrics = [];
  if (trackingEnabled("streak") && !readingProfile.streakDays.includes(day)) metrics.push("streak");
  if (trackingEnabled("chapters") && !readingProfile.days[day]?.includes(chapter)) metrics.push("chapters");
  if (trackingEnabled("completion") && !readingProfile.completed.includes(chapter)) metrics.push("completion");
  const details = {};
  if (metrics.includes("streak") || metrics.includes("chapters")) details.day = day;
  if (metrics.includes("chapters") || metrics.includes("completion")) details.chapter = chapter;
  queueStatChange(metrics, details);
}

function saveReadingPosition(chapter) {
  if (trackingEnabled("position") && readingProfile.last !== chapter) {
    queueStatChange(["position"], { day: localDate(), chapter });
  }
}


function updateVersionOptions() {
  const select = $("preferred-version");
  const code = language.value === "auto" ? language.dataset.detected : language.value;
  select.replaceChildren(new Option("Automatic", ""));
  catalog.filter(entry => code === "all" || languageCode(entry.id) === code)
    .forEach(entry => option(select, entry.id, entry.name));
  select.value = readingProfile.settings.version || "";
  if (select.selectedIndex < 0) select.value = "";
}

function loadEdgeVoices() {
  if (edgeVoiceLoad || edgeAudiobookVoices || edgeVoiceLoadFailed) return;
  edgeVoiceLoad = fetch("/api/audio/edge-voices").then(response => {
    if (!response.ok) throw new Error("Edge TTS voices unavailable");
    return response.json();
  }).then(voices => {
    edgeAudiobookVoices = voices;
  }).catch(() => {
    edgeVoiceLoadFailed = true;
  }).finally(() => {
    edgeVoiceLoad = undefined;
    renderAudioVoiceSettings();
  });
}

function renderAudioVoiceSettings() {
  const languages = $("audio-language");
  const voices = $("audio-voice");
  if (!languages || !voices) return;
  const engine = $("audio-engine")?.value || "kokoro";

  if (!languages.length) {
    const names = new Map(catalog.map(entry => [languageCode(entry.id), entry.language]));
    const supported = [...names.keys()].sort((a, b) =>
      (names.get(a) || a).localeCompare(names.get(b) || b));
    for (const code of supported) option(languages, code, names.get(code) || code);
    const preferred = $("preferred-version").value;
    const suggested = preferred ? languageCode(preferred)
      : (language.value === "auto" ? language.dataset.detected : language.value);
    if (names.has(suggested)) languages.value = suggested;
    else if (names.has("en")) languages.value = "en";
  }

  const available = (engine === "edge" ? edgeAudiobookVoices : audiobookVoices)?.[languages.value];
  voices.replaceChildren();
  languages.disabled = false;
  $("audio-voice-label").hidden = engine === "espeak";
  voices.disabled = engine === "espeak" || !available;
  if (engine === "espeak") {
    $("audio-voice-status").textContent = "eSpeak uses the voices installed on the server and works offline.";
    return;
  }
  if (engine === "edge" && !edgeAudiobookVoices) {
    loadEdgeVoices();
    $("audio-voice-status").textContent = edgeVoiceLoadFailed
      ? "Could not load Edge TTS voices. Reconnect and reload to try again."
      : "Loading Edge TTS voices…";
    return;
  }
  if (!available) {
    $("audio-voice-status").textContent = engine === "edge"
      ? "Edge TTS does not have a voice for this language."
      : "Kokoro does not have a voice for this language. Choose eSpeak or Edge TTS.";
    return;
  }
  const defaultVoice = available.choices.find(choice => choice.id === available.default);
  option(voices, "", `Default · ${defaultVoice.name}`);
  for (const voice of available.choices) {
    if (voice.id !== available.default) option(voices, voice.id, voice.name);
  }
  const setting = engine === "edge" ? "edgeAudioVoices" : "audioVoices";
  voices.value = readingProfile.settings[setting]?.[languages.value] || "";
  if (voices.selectedIndex < 0) voices.value = "";
  $("audio-voice-status").textContent = engine === "edge"
    ? "Edge TTS needs internet access and sends the chapter text to Microsoft's online speech service."
    : "This voice applies to audiobooks in the selected language.";
}

function paletteInputs() {
  return [...($("custom-theme")?.querySelectorAll('input[type="color"]') ?? [])];
}

function readPalette() {
  return Object.fromEntries(paletteInputs().map(input => [input.name, input.value]));
}

function applyProfilePreferences() {
  for (const input of paletteInputs()) {
    input.value = readingProfile.settings.palette?.[input.name] || input.defaultValue;
  }
  theme.value = readingProfile.settings.theme || "system";
  if ($("audio-engine")) $("audio-engine").value = readingProfile.settings.audioEngine || "kokoro";
  if (!theme.value) theme.value = "system";
  language.value = readingProfile.settings.language || "auto";
  if (!language.value) language.value = "auto";
  applyTheme();
  updateVersionOptions();
  renderAudioVoiceSettings();
  renderDashboard();
  renderPrivacySettings();
  if ($("settings-page") && !$("settings-page").hidden) refreshOfflineSettings();
}

function updateSettings(settings) {
  queueProfileChange({ settings });
  applyProfilePreferences();
  if (!library.hidden) showLibrary();
}

function verseCard(verse) {
  const link = document.createElement("a");
  link.className = "home-verse";
  link.href = verse.href;
  const quote = document.createElement("p");
  quote.textContent = verse.text;
  const citation = document.createElement("small");
  citation.textContent = `${verse.citation} · KJV`;
  link.append(quote, citation);
  return link;
}

function randomVerse(pool, previous) {
  const choices = previous ? pool.filter(verse => verse.href !== previous.href) : pool;
  return choices[Math.floor(Math.random() * choices.length)];
}

function preferredEdition() {
  const code = language.value === "auto" ? language.dataset.detected : language.value;
  const fallback = (["all", "en"].includes(code) && editions.get("en_kjv")) ||
    catalog.find(entry => languageCode(entry.id) === code) || catalog[0];
  return editions.get($("preferred-version").value) || fallback;
}

function renderDashboard() {
  const days = [...readingProfile.streakDays].sort();
  const daySet = new Set(days);
  let current = 0;
  let offset = daySet.has(localDate()) ? 0 : -1;
  while (daySet.has(localDate(offset--))) current++;
  let best = 0;
  let run = 0;
  let previous = 0;
  for (const day of days) {
    const time = Date.parse(day);
    run = time - previous === 86400000 ? run + 1 : 1;
    best = Math.max(best, run);
    previous = time;
  }
  $("current-streak").textContent = `${current} ${current === 1 ? "day" : "days"}`;
  $("best-streak").textContent = `${best} ${best === 1 ? "day" : "days"}`;
  $("total-days").textContent = days.length;
  $("total-chapters").textContent = Object.values(readingProfile.days).reduce((sum, chapters) => sum + chapters.length, 0);
  $("week-days").replaceChildren(...Array.from({ length: 7 }, (_, index) => {
    const day = localDate(index - 6);
    const item = document.createElement("li");
    const date = new Date(`${day}T12:00:00`);
    item.textContent = date.toLocaleDateString(undefined, { weekday: "short" });
    item.title = `${date.toLocaleDateString()} · ${daySet.has(day) ? "Read" : "No reading"}`;
    item.setAttribute("aria-label", item.title);
    if (daySet.has(day)) item.dataset.read = "";
    return item;
  }));

  const preferred = preferredEdition();
  updateReadingStats(preferred);
  const last = readingProfile.last;
  const canResume = last && editions.has(last.split("/")[1]);
  const resume = $("resume");
  resume.hidden = !preferred;
  if (preferred) resume.href = canResume ? last : linkFor(preferred.id);
  resume.textContent = canResume ? "Continue reading" : "Start reading";
  let preferredRead = $("preferred-read");
  if (!preferredRead) {
    preferredRead = document.createElement("a");
    preferredRead.id = "preferred-read";
    resume.after(preferredRead);
  }
  preferredRead.hidden = !preferred || !canResume || last.split("/")[1] === preferred.id;
  if (!preferredRead.hidden) {
    preferredRead.href = linkFor(preferred.id);
    preferredRead.textContent = `Read ${preferred.name}`;
  }
  const subtitle = $("reading-subtitle");
  const readToday = daySet.has(localDate());
  subtitle.textContent = readToday ? "You’ve already read today. Nice work!" : preferred?.name || "";
  subtitle.hidden = !subtitle.textContent;

  const container = $("home-verses");
  container.replaceChildren();
  const sections = readingProfile.settings.sections ?? defaultSections;
  const verses = Object.values(verseTopics).flat();
  if (!sections.length || !verses.length) {
    container.textContent = sections.length ? "Verse collections are unavailable right now." : "Choose verse sections in Customize.";
    return;
  }
  const daily = verses[Math.floor(Date.parse(localDate()) / 86400000) % verses.length];
  for (const section of sections) {
    const group = document.createElement("section");
    group.className = "home-verse-group";
    if (section === "Daily verse") group.dataset.daily = "";
    const heading = document.createElement("h3");
    heading.textContent = section;
    const header = document.createElement("div");
    header.className = "section-heading";
    header.append(heading);
    const cards = document.createElement("div");
    cards.className = "home-verse-cards";
    const pool = section === "Random verses" ? verses : verseTopics[section] || [];
    if (section !== "Daily verse" && !pool.length) continue;
    const renderCard = verse => cards.replaceChildren(verseCard(verse));
    if (section === "Daily verse") {
      renderCard(daily);
    } else {
      let selected = sectionVerses.get(section) || randomVerse(pool);
      sectionVerses.set(section, selected);
      renderCard(selected);
      if (pool.length > 1) {
        const shuffle = document.createElement("button");
        shuffle.textContent = "Another verse";
        shuffle.setAttribute("aria-label", `Another verse from ${section}`);
        shuffle.onclick = () => {
          selected = randomVerse(pool, selected);
          sectionVerses.set(section, selected);
          renderCard(selected);
        };
        header.append(shuffle);
      }
    }
    group.append(header, cards);
    container.append(group);
  }
}

function setPhraseDisplay() {
  const phrase = $("settings-phrase");
  phrase.textContent = readingPhrase;
  phrase.hidden = true;
  $("reveal-phrase").textContent = "Show my phrase";
  $("reveal-phrase").disabled = !readingPhrase;
  $("replace-phrase").disabled = !readingPhrase;
}

function showSettingsPage(customize) {
  activeBible = null;
  if (sheet.open) sheet.close();
  reader.hidden = true;
  library.hidden = true;
  $("dashboard").hidden = true;
  $("settings-page").hidden = false;
  document.title = "Settings · Christward";
  renderSectionOptions();
  renderPrivacySettings();
  refreshOfflineSettings();
  setPhraseDisplay();
  $("profile-status").textContent = readingPhrase ? "" : "Connect to the server to create a passphrase.";
  if (customize) {
    $("home-sections").scrollIntoView({ block: "start" });
    $("section-options").querySelector("input")?.focus({ preventScroll: true });
  } else {
    window.scrollTo(0, 0);
    $("settings-heading").focus({ preventScroll: true });
  }
}

function showNewPhrase() {
  $("welcome-phrase").textContent = readingPhrase;
  setPhraseDisplay();
  $("welcome-dialog").showModal();
}

async function initializeProfile() {
  readingPhrase = preference("scripture-profile-phrase") || "";
  if (readingPhrase) {
    try {
      const cached = JSON.parse(preference(`scripture-profile:${readingPhrase}`));
      if (cached) {
        readingProfile = normalizeProfile(cached.readingProfile);
        pendingChanges = cached.pendingChanges;
      }
    } catch {
      // The server can restore the profile if local storage cannot be read.
    }
    void syncProfile().then(refreshProfileView);
  } else {
    readingProfile.settings = { theme: theme.value, language: language.value };
    const last = preference("scripture-last");
    if (last) readingProfile.last = last;
    void createInitialProfile();
  }

  renderSectionOptions();

  applyProfilePreferences();
  if ($("audio-language")) {
    void fetch("/api/audio/voices").then(response => {
      if (!response.ok) throw new Error("Audiobook voices unavailable");
      return response.json();
    }).then(voices => {
      audiobookVoices = voices;
      renderAudioVoiceSettings();
    }).catch(() => {
      $("audio-voice-status").textContent = "Could not load audiobook voices. Reconnect and reload to try again.";
    });
  }
  void fetch("/api/topics").then(response => {
    if (!response.ok) throw new Error("Topics unavailable");
    return response.json();
  }).then(topics => {
    verseTopics = topics;
    renderSectionOptions();
    renderDashboard();
  }).catch(() => {});
}

function renderSectionOptions() {
  const options = $("section-options");
  const enabled = readingProfile.settings.sections ?? defaultSections;
  const available = [...homeSectionNames, ...Object.keys(verseTopics)];
  const names = [...enabled, ...available.filter(name => !enabled.includes(name))];
  const rows = new Map();
  options.replaceChildren();

  for (const name of names) {
    const index = enabled.indexOf(name);
    const item = document.createElement("li");
    const label = document.createElement("label");
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.value = name;
    checkbox.checked = index !== -1;
    checkbox.onchange = () => {
      updateSettings({ sections: checkbox.checked
        ? [...enabled, name]
        : enabled.filter(section => section !== name) });
      renderSectionOptions().get(name).checkbox.focus();
    };
    label.append(checkbox, name);
    item.append(label);
    const controls = { checkbox };

    if (index !== -1 && enabled.length > 1) {
      const buttons = document.createElement("div");
      buttons.className = "section-moves";
      for (const [step, direction, icon] of [[-1, "up", "↑"], [1, "down", "↓"]]) {
        const button = document.createElement("button");
        const destination = index + step;
        button.type = "button";
        button.textContent = icon;
        button.setAttribute("aria-label", `Move ${name} ${direction}`);
        button.disabled = destination < 0 || destination >= enabled.length;
        button.onclick = () => {
          const sections = [...enabled];
          [sections[index], sections[destination]] = [sections[destination], sections[index]];
          updateSettings({ sections });
          const moved = renderSectionOptions().get(name);
          const sameDirection = moved[direction];
          (sameDirection.disabled ? moved[step < 0 ? "down" : "up"] : sameDirection).focus();
          $("section-order-status").textContent = `${name} moved to position ${destination + 1} of ${sections.length}.`;
        };
        controls[direction] = button;
        buttons.append(button);
      }
      item.append(buttons);
    }

    options.append(item);
    rows.set(name, controls);
  }
  return rows;
}

function refreshProfileView() {
  applyProfilePreferences();
  if (!library.hidden) showLibrary();
}

let creatingProfile = false;
async function createInitialProfile() {
  if (creatingProfile || readingPhrase || changingProfile) return;
  creatingProfile = true;
  try {
    const result = await profileRequest("/create", { method: "POST" });
    readingPhrase = result.phrase;
    pendingChanges.unshift({ settings: { ...readingProfile.settings } });
    saveProfile();
    showNewPhrase();
    void syncProfile();
  } catch {
    // Profile creation is retried when the browser reconnects.
  } finally {
    creatingProfile = false;
  }
}

function renderPrivacySettings() {
  for (const checkbox of $("privacy-options")?.querySelectorAll("input") ?? []) {
    checkbox.checked = trackingEnabled(checkbox.name);
  }
}

async function deleteReadingStats() {
  if (changingProfile || creatingProfile) return;
  if (!window.confirm("Delete all saved reading stats and your last reading position? This affects every browser using this profile.")) return;
  const status = $("privacy-status");
  const button = $("delete-stats");
  changingProfile = true;
  button.disabled = true;
  deletingStats = true;
  try {
    await syncingProfile;
    if (readingPhrase) {
      readingProfile = normalizeProfile(await profileRequest("/clear-stats", {
        method: "POST", changes: { statsEpoch: readingProfile.statsEpoch },
      }));
    } else {
      readingProfile = { ...emptyProfile(), settings: readingProfile.settings };
    }
    pendingChanges = pendingChanges.filter(change => change.settings);
    pendingChanges.forEach(applyLocalChange);
    try { localStorage.removeItem("scripture-last"); } catch {}
    saveProfile();
    refreshProfileView();
    status.textContent = "Saved reading stats and reading position deleted.";
  } catch {
    status.textContent = "Could not delete saved stats. Reconnect to the server and try again.";
  } finally {
    deletingStats = false;
    changingProfile = false;
    button.disabled = false;
    if (pendingChanges.length) void syncProfile();
  }
}

function setupProfileControls() {
  setupOfflineSettings();
  for (const checkbox of $("privacy-options")?.querySelectorAll("input") ?? []) {
    checkbox.onchange = () => updateSettings({ tracking: { [checkbox.name]: checkbox.checked } });
  }
  if ($("delete-stats")) $("delete-stats").onclick = deleteReadingStats;
  theme.onchange = () => updateSettings({ theme: theme.value });
  for (const input of paletteInputs()) {
    input.oninput = applyTheme;
    input.onchange = () => updateSettings({ palette: readPalette() });
  }
  if ($("reset-custom-theme")) {
    $("reset-custom-theme").onclick = () => {
      for (const input of paletteInputs()) input.value = input.defaultValue;
      updateSettings({ palette: readPalette() });
    };
  }
  language.onchange = () => updateSettings({ language: language.value, version: "" });
  $("preferred-version").onchange = () => updateSettings({ version: $("preferred-version").value });
  if ($("audio-language") && $("audio-voice")) {
    $("audio-engine").onchange = () => {
      edgeVoiceLoadFailed = false;
      updateSettings({ audioEngine: $("audio-engine").value });
    };
    $("audio-language").onchange = renderAudioVoiceSettings;
    $("audio-voice").onchange = () => {
      const setting = $("audio-engine").value === "edge" ? "edgeAudioVoices" : "audioVoices";
      updateSettings({ [setting]: { [$("audio-language").value]: $("audio-voice").value || null } });
    };
  }
  $("reveal-phrase").onclick = () => {
    const phrase = $("settings-phrase");
    phrase.hidden = !phrase.hidden;
    $("reveal-phrase").textContent = phrase.hidden ? "Show my phrase" : "Hide my phrase";
  };

  $("switch-profile").onsubmit = async event => {
    event.preventDefault();
    if (changingProfile || creatingProfile) return;
    const input = $("other-phrase");
    const phrase = input.value.trim().toLowerCase().replace(/\s+/g, " ");
    changingProfile = true;
    try {
      const profile = await profileRequest("", { phrase });
      await syncProfile();
      readingPhrase = phrase;
      readingProfile = normalizeProfile(profile);
      try {
        pendingChanges = JSON.parse(preference(`scripture-profile:${phrase}`))?.pendingChanges || [];
      } catch {
        pendingChanges = [];
      }
      pendingChanges.forEach(applyLocalChange);
      saveProfile();
      void syncProfile();
      input.value = "";
      setPhraseDisplay();
      renderSectionOptions();
      refreshProfileView();
      if (location.hash.startsWith("#read/")) location.hash = "";
      $("profile-status").textContent = "This browser now uses the selected profile.";
    } catch (error) {
      $("profile-status").textContent = error.message;
    } finally {
      changingProfile = false;
    }
  };

  $("replace-phrase").onclick = async () => {
    if (changingProfile || !window.confirm("Replace this profile’s passphrase? The previous phrase will stop working.")) return;
    changingProfile = true;
    try {
      await syncProfile();
      const previousPhrase = readingPhrase;
      const result = await profileRequest("/replace-phrase", { method: "POST" });
      readingPhrase = result.phrase;
      saveProfile();
      try { localStorage.removeItem(`scripture-profile:${previousPhrase}`); } catch {}
      setPhraseDisplay();
      showNewPhrase();
      void syncProfile();
    } catch (error) {
      $("profile-status").textContent = error.message;
    } finally {
      changingProfile = false;
    }
  };

  window.addEventListener("online", () => {
    if (readingPhrase) void syncProfile()?.then(refreshProfileView);
    else void createInitialProfile();
  });
}
