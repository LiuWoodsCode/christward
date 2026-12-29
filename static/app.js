const $ = id => document.getElementById(id);
const library = $("library");
const reader = $("reader");
const language = $("language");
const search = $("search");
const theme = $("theme");
const offline = $("offline");
let catalog = [];
let editions = new Map();
let activeBible;
let renderVersion = 0;
let readingVisit;
let readingTimer;
const minimumReadingTime = 10000;

function preference(key, value) {
  try {
    if (value === undefined) return localStorage.getItem(key);
    localStorage.setItem(key, value);
  } catch {
    return null;
  }
}

function status(message = "") {
  $("status").textContent = message;
}

function linkFor(id, book = 0, chapter = 0) {
  return `#read/${id}/${book + 1}/${chapter + 1}`;
}

function option(select, value, label) {
  select.add(new Option(label, value));
}

const paletteProperties = {
  background: "--bg", surface: "--surface", text: "--ink", accent: "--accent", border: "--line",
};

function lightColor(hex) {
  const channels = [1, 3, 5].map(offset => parseInt(hex.slice(offset, offset + 2), 16) / 255);
  const [r, g, b] = channels.map(channel =>
    channel <= .04045 ? channel / 12.92 : ((channel + .055) / 1.055) ** 2.4);
  return .2126 * r + .7152 * g + .0722 * b > .179;
}

function applyTheme() {
  const root = document.documentElement;
  if (theme.value === "system") delete root.dataset.theme;
  else root.dataset.theme = theme.value;
  const custom = theme.value === "custom";
  const palette = readPalette();
  for (const [name, property] of Object.entries(paletteProperties)) {
    if (custom && palette[name]) root.style.setProperty(property, palette[name]);
    else root.style.removeProperty(property);
  }
  if (custom && palette.background) {
    root.style.setProperty("color-scheme", lightColor(palette.background) ? "light" : "dark");
    root.style.setProperty("--white", lightColor(palette.accent) ? "#000000" : "#ffffff");
  } else {
    root.style.removeProperty("color-scheme");
    root.style.removeProperty("--white");
  }
  if ($("custom-theme")) $("custom-theme").hidden = !custom;
  document.querySelector('meta[name="theme-color"]').content =
    getComputedStyle(document.documentElement).getPropertyValue("--bg").trim();
}

theme.value = preference("scripture-theme") || "system";
if (!theme.value) theme.value = "system";
applyTheme();
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", applyTheme);

function languageCode(id) {
  return id.split("_")[0];
}

function setupLanguages() {
  const languages = new Map(catalog.map(entry => [languageCode(entry.id), entry.language]));
  const aliases = { el: "grc", no: "nb", fil: "tl", ku: "ckb", tw: "ak" };
  const candidates = (navigator.languages?.length ? navigator.languages : [navigator.language])
    .filter(Boolean).map(locale => locale.toLowerCase().split("-")[0])
    .map(code => languages.has(code) ? code : aliases[code]);
  const detected = candidates.find(code => languages.has(code)) || (languages.has("en") ? "en" : "all");
  language.dataset.detected = detected;
  option(language, "auto", `Automatic · ${languages.get(detected) || "All languages"}`);
  option(language, "all", "All languages");
  for (const [code, name] of [...languages].sort((a, b) => a[1].localeCompare(b[1]))) {
    option(language, code, name);
  }
  language.value = preference("scripture-language") || "auto";
  if (!language.value) language.value = "auto";
}

function showLibrary() {
  activeBible = null;
  if (sheet.open) sheet.close();
  reader.hidden = true;
  library.hidden = false;
  if ($("settings-page")) $("settings-page").hidden = true;
  document.title = "Christward";
  $("dashboard").hidden = true;

  const code = language.value === "auto" ? language.dataset.detected : language.value;
  const term = search.value.trim().toLocaleLowerCase();
  const matches = catalog.filter(entry => (code === "all" || languageCode(entry.id) === code) &&
    `${entry.name} ${entry.id} ${entry.language}`.toLocaleLowerCase().includes(term));
  $("count").textContent = matches.length ? `${matches.length} translation${matches.length === 1 ? "" : "s"}` :
    "No translations match your search.";
  const cards = matches.map(entry => {
    const item = document.createElement("li");
    const link = document.createElement("a");
    const title = document.createElement("strong");
    const caption = document.createElement("small");
    title.textContent = entry.name;
    caption.textContent = `${entry.id.split("_")[1].toUpperCase()} · ${entry.language}`;
    link.href = linkFor(entry.id);
    link.append(title, caption);
    item.append(link);
    return item;
  });
  $("translations").replaceChildren(...cards);
}

async function getBibleFile(url) {
  const cache = "caches" in window ? await openTranslationCache().catch(() => null) : null;
  const response = (await cache?.match(url)) || await fetch(url);
  if (!response.ok) throw new Error("Translation unavailable");
  return response;
}

function showChapterLink(id, entry, books, bookIndex, chapterIndex) {
  const link = $(id);
  link.hidden = !books[bookIndex]?.chapters[chapterIndex];
  if (!link.hidden) link.href = linkFor(entry.id, bookIndex, chapterIndex);
}

function evaluateReadingVisit() {
  clearTimeout(readingTimer);
  const visit = readingVisit;
  if (!visit || visit.counted || document.hidden || listeningRoute(location.hash) !== visit.chapter) return;
  if (!visit.scrolled) return;
  const remaining = minimumReadingTime - visit.visibleTime - (performance.now() - visit.visibleSince);
  if (remaining > 0) {
    readingTimer = setTimeout(evaluateReadingVisit, remaining);
    return;
  }
  visit.counted = true;
  recordReading(visit.chapter, visit.epoch);
}

function beginReadingVisit(chapter) {
  if (readingVisit?.chapter !== chapter || readingVisit.epoch !== readingProfile.statsEpoch) {
    readingVisit = {
      chapter,
      epoch: readingProfile.statsEpoch,
      startScroll: window.scrollY,
      visibleTime: 0,
      visibleSince: document.hidden ? null : performance.now(),
      scrolled: false,
      counted: false,
    };
  } else if (!readingVisit.scrolled) {
    readingVisit.startScroll = window.scrollY;
  }
  saveReadingPosition(chapter);
}

window.addEventListener("scroll", () => {
  if (!readingVisit || document.hidden || window.scrollY === readingVisit.startScroll) return;
  readingVisit.startScroll = window.scrollY;
  readingVisit.scrolled = true;
  noteReadingScroll();
  evaluateReadingVisit();
}, { passive: true });

async function render() {
  const version = ++renderVersion;
  const route = listeningRoute(location.hash);
  if (route !== readingVisit?.chapter) {
    finishReadingTime();
    readingVisit = undefined;
    clearTimeout(readingTimer);
  }
  stopListeningUnless(route);
  status();
  const extra = $("extra-pages");
  if (extra) extra.hidden = true;
  const guide = /^#extra(?:\/([a-z-]+)(?:\/(\d+))?)?$/.exec(location.hash);
  const settingsRoute = ["#settings", "#settings/home-sections"].includes(location.hash);
  const currentView = guide ? "extra" : settingsRoute ? "settings" : route ? null : "home";
  for (const tab of document.querySelectorAll(".app-viewbar [data-view]")) {
    if (tab.dataset.view === currentView) tab.setAttribute("aria-current", "page");
    else tab.removeAttribute("aria-current");
  }
  if (guide && extra) {
    showExtra(guide[1] || "index", guide[2]);
    return;
  }
  const [, id, bookNumber, chapterNumber, verseNumber] = /^#read\/([\w-]+)\/(\d+)\/(\d+)(?:\/(\d+))?$/.exec(location.hash) || [];
  const entry = editions.get(id);
  if (!entry) {
    if (location.hash === "#translations") showLibrary();
    else if (settingsRoute && $("settings-page")) {
      showSettingsPage(location.hash.endsWith("/home-sections"));
    } else showDashboard();
    return;
  }

  try {
    if (activeBible?.id !== id) {
      status("Opening translation…");
      const response = await getBibleFile(`/api/bibles/${id}`);
      const books = await response.json();
      const notice = entry.notice ? await getBibleFile(`/api/notices/${id}`).then(file => file.text()) : "";
      if (version !== renderVersion) return;
      activeBible = { id, books, notice };
      if (matchMedia("(max-width: 650px)").matches) $("contents").open = false;
    }
    const { books, notice } = activeBible;
    const bookIndex = Number(bookNumber) - 1;
    const chapterIndex = Number(chapterNumber) - 1;
    const book = books[bookIndex];
    const verses = book?.chapters[chapterIndex];
    if (!verses) {
      if (location.hash === linkFor(id)) throw new Error("Empty translation");
      location.replace(linkFor(id));
      return;
    }

    const lang = languageCode(id);
    const title = `${book.name} ${chapterNumber}`;
    $("open-contents").textContent = title;
    $("open-contents").dir = "auto";
    $("edition").textContent = entry.name;
    $("chapter-title").textContent = title;
    $("chapter-title").lang = lang;
    $("chapter-title").dir = "auto";
    $("notice-text").textContent = notice;
    $("notice").hidden = !notice;
    $("book").replaceChildren();
    books.forEach((item, index) => option($("book"), index, item.name));
    $("book").value = bookIndex;
    $("book").onchange = () => { location.hash = linkFor(id, Number($("book").value)); };
    $("chapters").replaceChildren(...book.chapters.map((_, index) => {
      const link = document.createElement("a");
      link.textContent = index + 1;
      link.href = linkFor(id, bookIndex, index);
      if (index === chapterIndex) link.setAttribute("aria-current", "page");
      return link;
    }));
    $("verses").lang = lang;
    $("verses").replaceChildren(...verses.flatMap((verse, index) => {
      if (!verse) return [];
      const paragraph = document.createElement("p");
      paragraph.id = `verse-${index + 1}`;
      if (Number(verseNumber) === index + 1) paragraph.dataset.targetVerse = "";
      const number = document.createElement("sup");
      number.textContent = index + 1;
      const button = document.createElement("button");
      button.type = "button";
      button.className = "verse-button";
      button.dir = "auto";
      button.setAttribute("aria-haspopup", "dialog");
      button.append(number, String(verse));
      button.addEventListener("click", () => openVerseActions({
        verse: String(verse),
        citation: `${title}:${index + 1}`,
        edition: id.split("_")[1].toUpperCase(),
        lang,
        direction: getComputedStyle(button).direction,
      }));
      paragraph.append(button);
      return [paragraph];
    }));
    if (!$("verses").childElementCount) $("verses").textContent = "This chapter has no text in this edition.";
    const previousBook = chapterIndex ? bookIndex : bookIndex - 1;
    const previousChapter = chapterIndex ? chapterIndex - 1 : (books[previousBook]?.chapters.length ?? 0) - 1;
    const nextInBook = chapterIndex + 1 < book.chapters.length;
    showChapterLink("previous", entry, books, previousBook, previousChapter);
    showChapterLink("next", entry, books, nextInBook ? bookIndex : bookIndex + 1, nextInBook ? chapterIndex + 1 : 0);
    selectListeningChapter({
      route: linkFor(id, bookIndex, chapterIndex),
      next: $("next").hidden ? null : $("next").hash,
      title,
      book: book.name,
      edition: entry.name,
    });
    library.hidden = true;
    if ($("settings-page")) $("settings-page").hidden = true;
    $("dashboard").hidden = true;
    reader.hidden = false;
    document.title = `${title} · Christward`;
    status();
    window.scrollTo(0, 0);
    const target = verseNumber && $(`verse-${Number(verseNumber)}`);
    if (target) {
      target.scrollIntoView({ block: "center" });
      target.querySelector("button").focus({ preventScroll: true });
    } else $("chapter-title").focus({ preventScroll: true });
    beginReadingVisit(linkFor(id, bookIndex, chapterIndex));
    startReadingTime(linkFor(id, bookIndex, chapterIndex));
    rememberChapterCount(id, books.reduce((sum, item) => sum + item.chapters.length, 0));

    offline.hidden = !supportsOffline();
    offline.disabled = true;
    offline.textContent = "Save for offline";
    if (!offline.hidden) {
      const cache = await openTranslationCache().catch(() => null);
      const saved = cache && await isTranslationSaved(entry, cache);
      if (version !== renderVersion) return;
      offline.disabled = !cache || Boolean(saved);
      offline.textContent = saved ? "Saved offline" : "Save for offline";
      offline.onclick = async () => {
        offline.disabled = true;
        offline.textContent = "Saving…";
        try {
          await saveTranslation(entry, cache);
          if (version === renderVersion) offline.textContent = "Saved offline";
        } catch {
          if (version !== renderVersion) return;
          offline.disabled = false;
          offline.textContent = "Save for offline";
          status("Could not save this translation. Check your connection and try again.");
        }
      };
    }
  } catch {
    if (version !== renderVersion) return;
    finishReadingTime();
    readingVisit = undefined;
    stopListeningUnless();
    showDashboard();
    status("Could not open this translation. If you are offline, choose a saved translation.");
    history.replaceState(null, "", location.pathname);
  }
}

function showExtra(slug, step) {
  activeBible = null;
  if (sheet.open) sheet.close();
  reader.hidden = true;
  library.hidden = true;
  $("dashboard").hidden = true;
  if ($("settings-page")) $("settings-page").hidden = true;
  const extra = $("extra-pages");
  const page = extra.querySelector(`#extra-${slug}`) || $("extra-index");
  for (const entry of extra.querySelectorAll(".extra-page")) entry.hidden = entry !== page;
  extra.hidden = false;
  const heading = page.querySelector("h1");
  document.title = `${heading.textContent} · Christward`;
  const target = step && page.querySelector(`#extra-step-${slug}-${step} h2`);
  if (target) {
    target.scrollIntoView({ block: "start" });
    target.focus({ preventScroll: true });
  } else {
    window.scrollTo(0, 0);
    heading.focus({ preventScroll: true });
  }
}

function showDashboard() {
  activeBible = null;
  if (sheet.open) sheet.close();
  reader.hidden = true;
  library.hidden = true;
  $("dashboard").hidden = false;
  if ($("settings-page")) $("settings-page").hidden = true;
  document.title = "Christward";
  renderDashboard();
}

document.addEventListener("visibilitychange", () => {
  if (readingVisit) {
    const now = performance.now();
    if (document.hidden && readingVisit.visibleSince !== null) {
      readingVisit.visibleTime += now - readingVisit.visibleSince;
      readingVisit.visibleSince = null;
    } else if (!document.hidden && readingVisit.visibleSince === null) {
      readingVisit.visibleSince = now;
    }
    evaluateReadingVisit();
  }
  if (document.hidden) return;
  if (!$("dashboard").hidden) {
    renderDashboard();
    void syncProfile()?.then(refreshProfileView);
  }
});

search.addEventListener("input", showLibrary);
window.addEventListener("beforeinstallprompt", event => {
  event.preventDefault();
  $("install").hidden = false;
  $("install").onclick = async () => {
    $("install").hidden = true;
    await event.prompt();
  };
});
window.addEventListener("appinstalled", () => { $("install").hidden = true; });

async function start() {
  status("Loading translations…");
  try {
    const response = await fetch("/api/catalog");
    if (!response.ok) throw new Error("Catalog unavailable");
    catalog = await response.json();
    if (!Array.isArray(catalog)) throw new Error("Invalid catalog");
  } catch {
    status("Could not load translations. Check your connection and reload.");
    return;
  }
  try {
    editions = new Map(catalog.map(entry => [entry.id, entry]));
    setupLanguages();
    window.addEventListener("hashchange", render);
    setupProfileControls();
    await initializeProfile();
    await render();
  } catch (error) {
    console.error("Could not initialize the reading dashboard", error);
    showLibrary();
    status("Could not open the reading dashboard. You can still browse translations.");
  }
}

void registerOfflineWorker();
start();

const sheet = $("contents-sheet");
const contents = $("contents");
const contentsControls = [$("book").previousElementSibling, $("book"), $("chapter-label"), $("chapters")];
$("open-contents").addEventListener("click", () => {
  $("sheet-body").append(...contentsControls);
  sheet.showModal();
  $("chapters").querySelector("[aria-current]")?.focus({ preventScroll: true });
});
sheet.addEventListener("close", () => {
  contents.append(...contentsControls);
  if (!reader.hidden) $("chapter-title").focus({ preventScroll: true });
});
sheet.addEventListener("click", event => {
  if (event.target === sheet) {
    const bounds = sheet.getBoundingClientRect();
    if (event.clientY < bounds.top || event.clientY > bounds.bottom) sheet.close();
  }
});
$("chapters").addEventListener("click", event => {
  if (sheet.open && event.target.closest("a")) sheet.close();
});
matchMedia("(max-width: 650px)").addEventListener("change", event => {
  if (!event.matches && sheet.open) sheet.close();
});
