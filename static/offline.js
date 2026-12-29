const downloadStore = "scripture-translations";
const refreshFlag = "scripture-client-refreshed";
let offlineSettingsVersion = 0;
let downloadingPreferred = false;

function supportsOffline() {
  return "serviceWorker" in navigator && "caches" in window;
}

function openTranslationCache() {
  return caches.open(downloadStore);
}

function translationResources(entry) {
  const files = [`/api/bibles/${entry.id}`];
  if (entry.notice) files.push(`/api/notices/${entry.id}`);
  return files;
}

async function isTranslationSaved(entry, cache) {
  const responses = await Promise.all(translationResources(entry).map(file => cache.match(file)));
  return responses.every(Boolean);
}

async function saveTranslation(entry, cache) {
  const storage = cache || await openTranslationCache();
  await storage.addAll(translationResources(entry));
}

async function registerOfflineWorker() {
  if (!supportsOffline()) return;
  try {
    const registration = await navigator.serviceWorker.getRegistration("/");
    const worker = registration?.installing || registration?.waiting || registration?.active;
    const url = worker && new URL(worker.scriptURL);
    const existing = url?.origin === location.origin && url.pathname === "/sw.js";
    await navigator.serviceWorker.register(existing ? url.href : "/sw.js", { updateViaCache: "none" });
  } catch {
    // Reading online is still available when registration fails.
  }
}

function waitForOfflineWorker(worker) {
  return new Promise((resolve, reject) => {
    const timeout = setTimeout(() => finish(new Error("Offline installation timed out")), 45000);
    function finish(error) {
      clearTimeout(timeout);
      worker.removeEventListener("statechange", check);
      if (error) reject(error);
      else resolve();
    }
    function check() {
      if (worker.state === "activated") finish();
      else if (worker.state === "redundant") finish(new Error("Offline installation failed"));
    }
    worker.addEventListener("statechange", check);
    check();
  });
}

async function refreshOfflineClient() {
  const button = $("refresh-offline-client");
  const status = $("offline-client-status");
  button.disabled = true;
  status.textContent = "Downloading the current app…";
  try {
    const newURL = new URL("/sw.js", location.origin);
    newURL.searchParams.set("refresh", String(Date.now()));
    const server = await fetch(newURL, { cache: "no-store" });
    if (!server.ok) throw new Error("The server is unavailable");

    const current = await navigator.serviceWorker.getRegistration("/");
    if (current) await current.unregister();
    const replacement = await navigator.serviceWorker.register(newURL.href, { updateViaCache: "none" });
    const worker = [replacement.installing, replacement.waiting, replacement.active]
      .find(candidate => candidate?.scriptURL === newURL.href);
    if (!worker) throw new Error("The replacement service worker was not registered");
    await waitForOfflineWorker(worker);
    try { sessionStorage.setItem(refreshFlag, "1"); } catch {}
    status.textContent = "Offline app refreshed. Reloading…";
    location.reload();
  } catch {
    status.textContent = "Could not refresh the offline app. Check your connection and try again.";
    button.disabled = false;
  }
}

async function refreshOfflineSettings() {
  const button = $("download-preferred-bible");
  if (!button || !supportsOffline()) return;
  const version = ++offlineSettingsVersion;
  const entry = preferredEdition();
  const description = $("offline-bible-description");
  button.disabled = true;
  if (!entry) return;
  description.textContent = `Save every chapter of ${entry.name} on this device.`;
  if (downloadingPreferred) return;
  try {
    const cache = await openTranslationCache();
    const saved = await isTranslationSaved(entry, cache);
    if (version !== offlineSettingsVersion || downloadingPreferred) return;
    button.textContent = saved ? "Preferred Bible saved" : "Download preferred Bible";
    button.disabled = saved;
  } catch {
    if (version === offlineSettingsVersion) $("offline-bible-status").textContent = "Offline storage is unavailable.";
  }
}

function setupOfflineSettings() {
  const refresh = $("refresh-offline-client");
  const download = $("download-preferred-bible");
  if (!refresh || !download) return;
  if (!supportsOffline()) {
    refresh.disabled = true;
    download.disabled = true;
    $("offline-client-status").textContent = "Offline storage requires a supported browser on HTTPS or localhost.";
    return;
  }
  try {
    if (sessionStorage.getItem(refreshFlag)) {
      sessionStorage.removeItem(refreshFlag);
      $("offline-client-status").textContent = "The current app is saved on this device.";
    }
  } catch {}
  refresh.onclick = refreshOfflineClient;
  download.onclick = async () => {
    const entry = preferredEdition();
    if (!entry || downloadingPreferred) return;
    downloadingPreferred = true;
    download.disabled = true;
    download.textContent = "Downloading…";
    const status = $("offline-bible-status");
    status.textContent = "";
    try {
      await saveTranslation(entry);
      status.textContent = `${entry.name} is available offline.`;
    } catch {
      status.textContent = "Could not download the translation. Check your connection and available storage.";
    } finally {
      downloadingPreferred = false;
      void refreshOfflineSettings();
    }
  };
}
