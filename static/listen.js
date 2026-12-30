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
let chapterAudioUrl;

function clearPendingAudio() {
  audioLoadController?.abort();
  audioLoadController = undefined;
  if (chapterAudioUrl) URL.revokeObjectURL(chapterAudioUrl);
  chapterAudioUrl = undefined;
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
  clearPendingAudio();
  playRequested = false;
  loadedChapter = undefined;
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
  if (!("mediaSession" in navigator)) return;
  navigator.mediaSession.metadata = new MediaMetadata({
    title: chapter.title,
    artist: chapter.edition,
    album: chapter.book,
  });
  navigator.mediaSession.setActionHandler("nexttrack", chapter.next ? advanceListening : null);
}

function playListeningChapter(route) {
  if (!route) return;
  const translationLanguage = route.split("/")[1].split("_")[0];
  const engine = readingProfile.settings.audioEngine || "kokoro";
  const setting = engine === "edge" ? "edgeAudioVoices" : "audioVoices";
  const voice = readingProfile.settings[setting]?.[translationLanguage];
  const params = new URLSearchParams({ engine });
  if (engine !== "espeak" && voice) params.set("voice", voice);
  const url = `${route.replace("#read/", "/api/audio/")}?${params}`;
  if (loadedChapter !== route || loadedAudioRequest !== url || chapterPlayer.error) {
    clearPendingAudio();
    chapterPlayer.pause();
    chapterPlayer.removeAttribute("src");
    chapterPlayer.load();
    if (loadedChapter !== route || chapterPlayer.error) {
      playbackCounted = false;
      playbackEpoch = readingProfile.statsEpoch;
    }
    loadedChapter = route;
    loadedAudioRequest = url;
  }
  playRequested = true;
  listenStatus.textContent = chapterPlayer.hasAttribute("src") ? "" : "Preparing chapter audio…";
  updateListenButton();
  if (chapterPlayer.hasAttribute("src")) {
    chapterPlayer.play().catch(error => {
      if (loadedChapter !== route || error.name === "AbortError") return;
      playRequested = false;
      updateListenButton();
      listenStatus.textContent = error.name === "NotAllowedError"
        ? "Tap Play to continue listening." : "Could not play this chapter. Check your connection or try again.";
    });
    return;
  }
  if (audioLoadController) return;
  const controller = new AbortController();
  audioLoadController = controller;
  void (async () => {
    let waitedForAudio = false;
    try {
      while (!controller.signal.aborted && loadedChapter === route && playRequested) {
        const response = await fetch(url, { signal: controller.signal });
        if (response.status === 202) {
          waitedForAudio = true;
          const retrySeconds = Number(response.headers.get("Retry-After")) || 2;
          listenStatus.textContent = `Preparing chapter audio with ${engine === "edge" ? "Edge TTS" : engine === "espeak" ? "eSpeak" : "Kokoro"}…`;
          await new Promise(resolve => setTimeout(resolve, retrySeconds * 1000));
          continue;
        }
        if (!response.ok) throw new Error(`Audio request failed (${response.status})`);
        const audio = await response.blob();
        if (controller.signal.aborted || loadedChapter !== route || !playRequested) return;
        chapterAudioUrl = URL.createObjectURL(audio);
        chapterPlayer.src = chapterAudioUrl;
        if (waitedForAudio) {
          playRequested = false;
          listenStatus.textContent = "Audio is ready. Tap Play to start.";
          updateListenButton();
          return;
        }
        listenStatus.textContent = "";
        await chapterPlayer.play();
        return;
      }
    } catch (error) {
      if (loadedChapter !== route || error.name === "AbortError") return;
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
  if (playbackCounted || !loadedChapter || listeningRoute(location.hash) !== loadedChapter ||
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
  });
  chapterPlayer.addEventListener("pause", () => {
    if (chapterPlayer.ended || !chapterPlayer.paused) return;
    playRequested = false;
    updateListenButton();
  });
  chapterPlayer.addEventListener("timeupdate", countChapterPlayback);
  chapterPlayer.addEventListener("ended", () => {
    if (typeof sampleReadingTime === "function") sampleReadingTime(false);
    countChapterPlayback();
    advanceListening();
  });
  if ("mediaSession" in navigator) {
    navigator.mediaSession.setActionHandler("play", () => playListeningChapter(listenChapter?.route));
    navigator.mediaSession.setActionHandler("pause", pauseListening);
  }
}
