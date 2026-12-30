import hashlib
import json
import re
import secrets
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path

from flask import Blueprint, abort, current_app, request

from chapter_audio import KOKORO_VOICES, VOICE_LOCALES, valid_edge_voice
from reading_stats import METRICS, apply_stats, clear_stats, initialize_stats

profiles = Blueprint("profiles", __name__)
TOPICS = {
    "Love": ("jo:3:16", "1co:13:4", "1jo:4:19", "rm:12:10"),
    "Encouragement": ("fp:4:13", "is:40:31", "js:1:9", "rm:8:28"),
    "Peace": ("jo:14:27", "fp:4:7", "is:26:3", "sl:46:10"),
    "Faith": ("hb:11:1", "2co:5:7", "pv:3:5", "mc:11:24"),
    "Hope": ("jr:29:11", "rm:15:13", "sl:42:11", "rm:12:12"),
    "Courage": ("2tm:1:7", "is:41:10", "sl:27:1", "dt:31:6"),
    "Gratitude": ("1ts:5:18", "sl:118:24", "sl:107:1", "cl:3:15"),
    "Wisdom": ("tg:1:5", "pv:1:7", "pv:4:7", "sl:90:12"),
    "Forgiveness": ("ef:4:32", "1jo:1:9", "cl:3:13", "mt:6:14"),
    "Prayer": ("1ts:5:17", "mt:7:7", "jr:33:3", "fp:4:6"),
    "Comfort": ("sl:34:18", "mt:5:4", "2co:1:4", "sl:23:4"),
    "Rest": ("mt:11:28", "sl:4:8", "sl:23:2", "ex:33:14"),
    "Joy": ("sl:16:11", "fp:4:4", "ne:8:10", "jo:15:11"),
    "Patience": ("tg:1:4", "sl:37:7", "gl:6:9", "lm:3:26"),
    "Kindness": ("pv:31:26", "lc:6:31", "1pe:3:8", "gl:5:22"),
    "Guidance": ("sl:119:105", "pv:3:6", "sl:32:8", "is:30:21"),
    "Humility": ("mq:6:8", "tg:4:10", "fp:2:3", "1pe:5:6"),
    "Perseverance": ("hb:12:1", "tg:1:12", "fp:3:14", "rm:5:3"),
    "Friendship": ("pv:17:17", "pv:27:17", "ec:4:9", "jo:15:13"),
}
SECTIONS = {"Daily verse", "Random verses", *TOPICS}
PALETTE_FIELDS = {"background", "surface", "text", "accent", "border"}
THEMES = {"system", "light", "dark", "oled-dark", "churchwood-brown", "glam-girl-light", "glam-girl-dark", "custom"}


@lru_cache
def kjv_books():
    path = Path(__file__).resolve().parent / "bible-3.0" / "json" / "en_kjv.json"
    return json.loads(path.read_bytes())


@lru_cache
def phrase_words():
    path = Path(__file__).resolve().with_name("passphrase_words.txt")
    return tuple(line for line in path.read_text(encoding="utf-8").splitlines() if line and not line.startswith("#"))


@profiles.get("/api/topics")
def curated_verses():
    books = {book["abbrev"]: (index, book) for index, book in enumerate(kjv_books(), 1)}
    result = {}
    for topic, references in TOPICS.items():
        result[topic] = []
        for reference in references:
            abbrev, chapter, verse = reference.split(":")
            chapter, verse = int(chapter), int(verse)
            index, book = books[abbrev]
            result[topic].append({
                "text": book["chapters"][chapter - 1][verse - 1],
                "citation": f"{book['name']} {chapter}:{verse}",
                "href": f"#read/en_kjv/{index}/{chapter}/{verse}",
            })
    return result


def database():
    path = Path(current_app.config["PROFILE_DB"])
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path, isolation_level="IMMEDIATE")
    connection.execute("PRAGMA secure_delete=ON")
    connection.execute("CREATE TABLE IF NOT EXISTS profiles (key TEXT PRIMARY KEY, data TEXT NOT NULL)")
    return connection


def phrase_key(phrase):
    return hashlib.sha256(phrase.encode()).hexdigest()


def profile_key():
    phrase = " ".join(request.headers.get("X-Reading-Phrase", "").lower().split())
    if not re.fullmatch(r"[a-z]{4,9}( [a-z]{4,9}){3}", phrase):
        abort(400)
    return phrase_key(phrase)


def read_profile(connection, key):
    row = connection.execute("SELECT data FROM profiles WHERE key = ?", (key,)).fetchone()
    if row is None:
        abort(404)
    return initialize_stats(json.loads(row[0]))


def insert_profile(connection, profile):
    while True:
        phrase = " ".join(secrets.choice(phrase_words()) for _ in range(4))
        inserted = connection.execute(
            "INSERT OR IGNORE INTO profiles VALUES (?, ?)", (phrase_key(phrase), json.dumps(profile))
        )
        if inserted.rowcount:
            return phrase


@profiles.post("/api/profile/create")
def create_profile():
    profile = initialize_stats({"settings": {}, "days": {}, "last": ""})
    with closing(database()) as connection, connection:
        phrase = insert_profile(connection, profile)
    return {"phrase": phrase, "profile": profile}, 201


@profiles.post("/api/profile/replace-phrase")
def replace_phrase():
    key = profile_key()
    with closing(database()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        phrase = insert_profile(connection, read_profile(connection, key))
        connection.execute("DELETE FROM profiles WHERE key = ?", (key,))
    return {"phrase": phrase}


@profiles.get("/api/profile")
def get_profile():
    with closing(database()) as connection:
        return read_profile(connection, profile_key())


def apply_change(profile, change):
    if not isinstance(change, dict):
        abort(400)
    if "settings" in change:
        settings = change["settings"]
        if not isinstance(settings, dict):
            abort(400)
        for name, value in settings.items():
            if name == "theme" and isinstance(value, str) and value in THEMES:
                profile["settings"][name] = value
            elif name == "palette" and isinstance(value, dict) and value.keys() == PALETTE_FIELDS and all(
                isinstance(color, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", color) for color in value.values()
            ):
                profile["settings"][name] = value
            elif name == "language" and isinstance(value, str) and re.fullmatch(r"[a-z]{2,8}", value):
                profile["settings"][name] = value
            elif name == "version" and isinstance(value, str) and re.fullmatch(r"[\w-]{0,48}", value):
                profile["settings"][name] = value
            elif name == "sections" and isinstance(value, list) and all(
                isinstance(section, str) and section in SECTIONS for section in value
            ):
                profile["settings"][name] = list(dict.fromkeys(value))
            elif name == "audioVoices" and isinstance(value, dict):
                preferences = profile["settings"].setdefault("audioVoices", {})
                for language, voice in value.items():
                    if language not in VOICE_LOCALES or (
                        voice is not None and (not isinstance(voice, str) or voice not in VOICE_LOCALES[language])
                    ):
                        abort(400)
                    if voice is None or voice == KOKORO_VOICES[language][1]:
                        preferences.pop(language, None)
                    else:
                        preferences[language] = voice
            elif name == "edgeAudioVoices" and isinstance(value, dict):
                preferences = profile["settings"].setdefault(name, {})
                for language, voice in value.items():
                    if not re.fullmatch(r"[a-z]{2,8}", language):
                        abort(400)
                    if voice is None:
                        preferences.pop(language, None)
                    elif valid_edge_voice(language, voice):
                        preferences[language] = voice
                    else:
                        abort(400)
            elif name == "audioEngine" and isinstance(value, str) and value in {"espeak", "kokoro", "edge"}:
                profile["settings"][name] = value
            elif name == "tracking" and isinstance(value, dict) and value.keys() <= METRICS and all(
                isinstance(enabled, bool) for enabled in value.values()
            ):
                profile["settings"].setdefault("tracking", {}).update(value)
            else:
                abort(400)
    if "metrics" in change or "day" in change:
        apply_stats(profile, change)


@profiles.post("/api/profile/clear-stats")
def delete_profile_stats():
    key = profile_key()
    body = request.get_json()
    if not isinstance(body, dict) or type(body.get("statsEpoch")) is not int:
        abort(400)
    with closing(database()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        profile = read_profile(connection, key)
        if body["statsEpoch"] == profile["statsEpoch"]:
            clear_stats(profile)
            connection.execute("UPDATE profiles SET data = ? WHERE key = ?", (json.dumps(profile), key))
    return profile


@profiles.patch("/api/profile")
def update_profile():
    key = profile_key()
    changes = request.get_json()
    if not isinstance(changes, list) or len(changes) > 100:
        abort(400)
    with closing(database()) as connection, connection:
        connection.execute("BEGIN IMMEDIATE")
        profile = read_profile(connection, key)
        for change in changes:
            apply_change(profile, change)
        connection.execute("UPDATE profiles SET data = ? WHERE key = ?", (json.dumps(profile), key))
    return profile


@profiles.after_request
def prevent_profile_caching(response):
    if request.path.startswith("/api/profile"):
        response.headers["Cache-Control"] = "no-store"
    return response
