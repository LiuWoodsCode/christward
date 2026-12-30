import asyncio
import fcntl
import json
import logging
import shutil
import subprocess
import threading
import wave
from concurrent.futures import Future, ThreadPoolExecutor
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from flask import abort, current_app, send_file

logger = logging.getLogger(__name__)
AUDIO_EXECUTOR = ThreadPoolExecutor(max_workers=1, thread_name_prefix="audiobible")
AUDIO_JOBS: dict[Path, Future] = {}
AUDIO_JOBS_LOCK = threading.Lock()


KOKORO_VOICES = {
    "en": ("en-us", "af_heart"),
    "es": ("es", "ef_dora"),
    "fr": ("fr-fr", "ff_siwis"),
    "hi": ("hi", "hf_alpha"),
    "it": ("it", "if_sara"),
    "ja": ("ja", "jf_alpha"),
    "pt": ("pt-br", "pf_dora"),
    "zh": ("cmn", "zf_xiaobei"),
}


VOICE_NAMES = {
    "en": {
        "en-us": "af_heart af_alloy af_aoede af_bella af_jessica af_kore af_nicole af_nova af_river af_sarah af_sky "
                 "am_adam am_echo am_eric am_fenrir am_liam am_michael am_onyx am_puck am_santa",
        "en-gb": "bf_alice bf_emma bf_isabella bf_lily bm_daniel bm_fable bm_george bm_lewis",
    },
    "es": {"es": "ef_dora em_alex em_santa"},
    "fr": {"fr-fr": "ff_siwis"},
    "hi": {"hi": "hf_alpha hf_beta hm_omega hm_psi"},
    "it": {"it": "if_sara im_nicola"},
    "ja": {"ja": "jf_alpha jf_gongitsune jf_nezumi jf_tebukuro jm_kumo"},
    "pt": {"pt-br": "pf_dora pm_alex pm_santa"},
    "zh": {"cmn": "zf_xiaobei zf_xiaoni zf_xiaoxiao zf_xiaoyi zm_yunjian zm_yunxi zm_yunxia zm_yunyang"},
}
VOICE_LOCALES = {
    language: {voice: locale for locale, names in locales.items() for voice in names.split()}
    for language, locales in VOICE_NAMES.items()
}


def voice_catalog():
    return {
        language: {
            "default": KOKORO_VOICES[language][1],
            "choices": [
                {
                    "id": voice,
                    "name": voice.split("_", 1)[1].title()
                    + (f" ({'UK' if locale == 'en-gb' else 'US'})" if language == "en" else ""),
                }
                for voice, locale in voices.items()
            ],
        }
        for language, voices in VOICE_LOCALES.items()
    }


@lru_cache(maxsize=4)
def load_books(source, modified):
    return json.loads(source.read_bytes())


@lru_cache(maxsize=2)
def available_voices(engine):
    output = subprocess.check_output([engine, "--voices"], text=True, timeout=10)
    return {line.split()[1] for line in output.splitlines()[1:] if line.strip()}


def synthesize_espeak(wav, paragraphs, language):
    engine = shutil.which("espeak-ng") or shutil.which("espeak")
    if not engine:
        abort(503, "Install eSpeak for languages without a Kokoro voice.")
    voices = available_voices(engine)
    aliases = {"en": "en-us", "grc": "el", "nb": "no", "sh": "sr", "tl": "fil", "zh": "cmn"}
    regional = sorted(code for code in voices if code.startswith(f"{language}-"))
    voice = next((code for code in (language, aliases.get(language), *regional) if code in voices), None)
    if voice is None:
        abort(422, "No audiobook voice is available for this translation's language.")
    subprocess.run(
        [engine, "-v", voice, "-b", "1", "-w", str(wav), "--stdin"],
        input="\n\n".join(paragraphs).encode(), check=True, timeout=90, stderr=subprocess.PIPE,
    )


@lru_cache(maxsize=1)
def load_kokoro(model, voices, signature):
    try:
        from kokoro_onnx import Kokoro
    except ImportError:
        abort(503, "Install the Kokoro requirements in the Python environment running Flask.")
    return Kokoro(str(model), str(voices))


def synthesize_kokoro(wav, paragraphs, locale, voice, model, voices, signature):
    kokoro = load_kokoro(model, voices, signature)
    # Kokoro already splits long input at its phoneme limit. Passing the
    # chapter in one call avoids repeatedly tokenizing it in tiny text chunks.
    samples, sample_rate = kokoro.create("\n\n".join(paragraphs), voice=voice, speed=1.0, lang=locale)
    if sample_rate <= 0 or not len(samples):
        raise ValueError("Kokoro returned invalid chapter audio")
    with wave.open(str(wav), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(sample_rate)
        output.writeframes((samples.clip(-1, 1) * 32767).astype("<i2").tobytes())


@lru_cache(maxsize=1)
def edge_voice_catalog():
    try:
        import edge_tts
    except ImportError:
        abort(503, "Install the edge-tts requirement in the Python environment running Flask.")
    return asyncio.run(edge_tts.list_voices())


def edge_voice_for_language(language):
    aliases = {"grc": "el", "nb": "no", "pt": "pt", "zh": "zh"}
    code = aliases.get(language, language).lower()
    voices = [voice for voice in edge_voice_catalog() if voice.get("Locale", "").lower().startswith(code + "-")]
    if not voices:
        abort(422, "Edge TTS has no voice for this translation's language.")
    preferred = {
        "en": "en-US-AriaNeural", "es": "es-ES-ElviraNeural", "fr": "fr-FR-DeniseNeural",
        "hi": "hi-IN-SwaraNeural", "it": "it-IT-ElsaNeural", "ja": "ja-JP-NanamiNeural",
        "pt": "pt-BR-FranciscaNeural", "zh": "zh-CN-XiaoxiaoNeural",
    }.get(code)
    return next((voice["ShortName"] for voice in voices if voice.get("ShortName") == preferred),
                sorted(voices, key=lambda voice: voice.get("ShortName", ""))[0]["ShortName"])


def synthesize_edge(mp3, paragraphs, language):
    try:
        import edge_tts
    except ImportError:
        abort(503, "Install the edge-tts requirement in the Python environment running Flask.")
    voice = edge_voice_for_language(language)
    asyncio.run(edge_tts.Communicate("\n\n".join(paragraphs), voice).save(str(mp3)))


def generate_audio(destination, book, chapter, edition, language, engine, kokoro_assets):
    encoder = shutil.which("ffmpeg")
    if not encoder:
        abort(503, "Install FFmpeg to generate chapter audio.")

    title = f"{book['name']} {chapter}"
    verses = book["chapters"][chapter - 1]
    paragraphs = [f"{title}.", *(str(verse).strip() for verse in verses if verse)]
    with TemporaryDirectory(dir=destination.parent) as directory:
        wav = Path(directory) / "chapter.wav"
        mp3 = wav.with_suffix(".mp3")
        if engine == "kokoro":
            synthesize_kokoro(wav, paragraphs, *kokoro_assets)
            source_audio = wav
        elif engine == "espeak":
            synthesize_espeak(wav, paragraphs, language)
            source_audio = wav
        else:
            synthesize_edge(mp3, paragraphs, language)
            source_audio = mp3
        metadata = {
            "title": title,
            "album": f"{book['name']} · {edition}",
            "artist": edition,
            "track": f"{chapter}/{len(book['chapters'])}",
            "genre": "Speech",
            "comment": {"kokoro": "Narrated by Kokoro", "espeak": "Narrated by eSpeak",
                        "edge-tts": "Narrated by Edge TTS"}[engine],
        }
        tags = [arg for key, value in metadata.items() for arg in ("-metadata", f"{key}={value}")]
        codec = ["-codec:a", "copy"] if engine == "edge-tts" else ["-codec:a", "libmp3lame", "-b:a", "48k"]
        subprocess.run(
            [encoder, "-nostdin", "-loglevel", "error", "-i", str(source_audio),
             *codec, "-id3v2_version", "3", *tags, str(mp3)],
            check=True, timeout=90, stderr=subprocess.PIPE,
        )
        mp3.replace(destination)


def _generate_under_lock(app, destination, book, chapter, edition, language, engine, kokoro_assets):
    with app.app_context():
        lock_path = Path(current_app.config["CHAPTER_AUDIO_DIR"]) / ".generation.lock"
        with lock_path.open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if not destination.is_file():
                generate_audio(destination, book, chapter, edition, language, engine, kokoro_assets)


def chapter_audio(source, edition, book_number, chapter, requested_voice=None, requested_engine="kokoro"):
    modified = source.stat().st_mtime_ns
    books = load_books(source, modified)
    if not 1 <= book_number <= len(books):
        abort(404)
    book = books[book_number - 1]
    if not 1 <= chapter <= len(book["chapters"]):
        abort(404)

    root = Path(current_app.config["CHAPTER_AUDIO_DIR"])
    language = source.stem.split("_")[0]
    engine_aliases = {"espeak": "espeak", "kokoro": "kokoro", "edge": "edge-tts", "edge-tts": "edge-tts"}
    engine = engine_aliases.get(requested_engine)
    if engine is None:
        abort(400, "Choose eSpeak, Kokoro, or Edge TTS.")
    kokoro_assets = None
    if engine == "kokoro" and requested_voice is not None and requested_voice not in VOICE_LOCALES.get(language, {}):
        abort(400, "That voice does not support this translation's language.")
    if engine == "kokoro" and language in KOKORO_VOICES:
        locale, voice = KOKORO_VOICES[language]
        if requested_voice is not None:
            voice = requested_voice
            locale = VOICE_LOCALES[language][voice]
        model = Path(current_app.config["KOKORO_MODEL"])
        voices = Path(current_app.config["KOKORO_VOICES"])
        if not model.is_file() or not voices.is_file():
            abort(503, "Download the Kokoro model and voice files into instance/kokoro.")
        signature = f"{model.stat().st_mtime_ns}-{voices.stat().st_mtime_ns}"
        kokoro_assets = (locale, voice, model, voices, signature)
        root = root / "kokoro-v1" / voice / signature
    elif engine == "espeak":
        root = root / "espeak-v1" / language
    else:
        root = root / "edge-tts-v1" / language
    destination = root / source.stem / f"{book_number}-{chapter}-{modified}.mp3"
    if not destination.is_file():
        destination.parent.mkdir(parents=True, exist_ok=True)
        with AUDIO_JOBS_LOCK:
            future = AUDIO_JOBS.get(destination)
            if future and future.done():
                AUDIO_JOBS.pop(destination, None)
                try:
                    future.result()
                except Exception as error:
                    logger.error(
                        "Chapter audio generation failed",
                        exc_info=(type(error), error, error.__traceback__),
                    )
                    abort(503, "Chapter audio could not be generated.")
                if destination.is_file():
                    return send_file(
                        destination, mimetype="audio/mpeg", conditional=True,
                        download_name=f"{book['name']} {chapter}.mp3",
                    )
                future = None
            if future is None:
                app = current_app._get_current_object()
                AUDIO_JOBS[destination] = AUDIO_EXECUTOR.submit(
                    _generate_under_lock, app, destination, book, chapter, edition, language, engine, kokoro_assets
                )
        return {"status": "generating", "engine": engine}, 202, {
            "Retry-After": "2", "Cache-Control": "no-store"
        }
    return send_file(
        destination, mimetype="audio/mpeg", conditional=True,
        download_name=f"{book['name']} {chapter}.mp3",
    )
