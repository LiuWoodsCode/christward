import fcntl
import json
import shutil
import subprocess
import textwrap
import wave
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory

from flask import abort, current_app, send_file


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


def kokoro_chunks(paragraphs, limit):
    chunk = ""
    for paragraph in paragraphs:
        for part in textwrap.wrap(paragraph, width=limit, break_on_hyphens=False):
            if chunk and len(chunk) + len(part) + 1 > limit:
                yield chunk
                chunk = ""
            chunk = f"{chunk} {part}" if chunk else part
    if chunk:
        yield chunk


def synthesize_kokoro(wav, paragraphs, language, locale, voice, model, voices, signature):
    kokoro = load_kokoro(model, voices, signature)
    # Keep sentences comfortably below the model's phoneme limit.
    limit = 80 if language in {"ja", "zh"} else 220
    with wave.open(str(wav), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        rate = None
        for chunk in kokoro_chunks(paragraphs, limit):
            samples, sample_rate = kokoro.create(chunk, voice=voice, speed=1.0, lang=locale)
            if rate is None:
                rate = sample_rate
                output.setframerate(rate)
            if sample_rate != rate or not len(samples):
                raise ValueError("Kokoro returned invalid chapter audio")
            output.writeframes((samples.clip(-1, 1) * 32767).astype("<i2").tobytes())


def generate_audio(destination, book, chapter, edition, language, kokoro_assets):
    encoder = shutil.which("ffmpeg")
    if not encoder:
        abort(503, "Install FFmpeg to generate chapter audio.")

    title = f"{book['name']} {chapter}"
    verses = book["chapters"][chapter - 1]
    paragraphs = [f"{title}.", *(str(verse).strip() for verse in verses if verse)]
    with TemporaryDirectory(dir=destination.parent) as directory:
        wav = Path(directory) / "chapter.wav"
        mp3 = wav.with_suffix(".mp3")
        if kokoro_assets:
            synthesize_kokoro(wav, paragraphs, language, *kokoro_assets)
        else:
            synthesize_espeak(wav, paragraphs, language)
        metadata = {
            "title": title,
            "album": f"{book['name']} · {edition}",
            "artist": edition,
            "track": f"{chapter}/{len(book['chapters'])}",
            "genre": "Speech",
            "comment": "Narrated by Kokoro" if kokoro_assets else "Narrated by eSpeak",
        }
        tags = [arg for key, value in metadata.items() for arg in ("-metadata", f"{key}={value}")]
        subprocess.run(
            [encoder, "-nostdin", "-loglevel", "error", "-i", str(wav), "-codec:a", "libmp3lame",
             "-b:a", "48k", "-id3v2_version", "3", *tags, str(mp3)],
            check=True, timeout=90, stderr=subprocess.PIPE,
        )
        mp3.replace(destination)


def chapter_audio(source, edition, book_number, chapter, requested_voice=None):
    modified = source.stat().st_mtime_ns
    books = load_books(source, modified)
    if not 1 <= book_number <= len(books):
        abort(404)
    book = books[book_number - 1]
    if not 1 <= chapter <= len(book["chapters"]):
        abort(404)

    root = Path(current_app.config["CHAPTER_AUDIO_DIR"])
    language = source.stem.split("_")[0]
    kokoro_assets = None
    if requested_voice is not None and requested_voice not in VOICE_LOCALES.get(language, {}):
        abort(400, "That voice does not support this translation's language.")
    if language in KOKORO_VOICES:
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
    destination = root / source.stem / f"{book_number}-{chapter}-{modified}.mp3"
    if not destination.is_file():
        destination.parent.mkdir(parents=True, exist_ok=True)
        try:
            with (Path(current_app.config["CHAPTER_AUDIO_DIR"]) / ".generation.lock").open("a") as lock:
                fcntl.flock(lock, fcntl.LOCK_EX)
                if not destination.is_file():
                    generate_audio(destination, book, chapter, edition, language, kokoro_assets)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
            current_app.logger.exception("Chapter audio generation failed")
            abort(503, "Chapter audio could not be generated.")
    return send_file(
        destination, mimetype="audio/mpeg", conditional=True,
        download_name=f"{book['name']} {chapter}.mp3",
    )
