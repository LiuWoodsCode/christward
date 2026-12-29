import platform
import re
from pathlib import Path

from flask import Flask, abort, render_template, request, send_file

from chapter_audio import chapter_audio, load_books, voice_catalog
from extra_guides import extra_sections
from profiles import profiles

app = Flask(__name__)
app.config["PROFILE_DB"] = Path(app.instance_path) / "reading.sqlite3"
app.config["CHAPTER_AUDIO_DIR"] = Path(app.instance_path) / "chapter-audio"
app.config["KOKORO_MODEL"] = Path(app.instance_path) / "kokoro" / "kokoro-v1.0.int8.onnx"
app.config["KOKORO_VOICES"] = Path(app.instance_path) / "kokoro" / "voices-v1.0.bin"
app.register_blueprint(profiles)
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "bible-3.0"
FILES = {path.stem: path for path in (DATA / "json").glob("*_*.json") if path.stem != "book_names"}
CATALOG = []
for line in (DATA / "README.md").read_text(encoding="utf-8").splitlines():
    match = re.fullmatch(r"\| (.*?) \| (.*?) \| `([\w-]+)` \| (.*?)\s*\|", line)
    if match and match[3] in FILES:
        language, name, key, notes = match.groups()
        CATALOG.append(dict(id=key, language=language.split(" ", 1)[-1], name=name, notes=notes))

for key in sorted(FILES.keys() - {entry["id"] for entry in CATALOG}):
    CATALOG.append(dict(id=key, language=key.split("_")[0], name=key.split("_")[1].upper(), notes=""))


for entry in CATALOG:
    entry["notice"] = FILES[entry["id"]].with_suffix(".disclaimer.txt").is_file()


EDITION_NAMES = {entry["id"]: entry["name"] for entry in CATALOG}


@app.get("/")
def index():
    return render_template(
        "index.html",
        server_os=platform.system(),
        python_version=platform.python_version(),
        extra_sections=extra_sections(),
    )


@app.get("/api/catalog")
def catalog():
    return CATALOG


@app.get("/api/bibles/<key>")
def bible(key):
    if key not in FILES:
        abort(404)
    return send_file(FILES[key], mimetype="application/json")


@app.get("/api/chapter-count/<key>")
def chapter_count(key):
    source = FILES.get(key)
    if source is None:
        abort(404)
    books = load_books(source, source.stat().st_mtime_ns)
    return {"total": sum(len(book["chapters"]) for book in books)}


@app.get("/api/audio/voices")
def audio_voices():
    return voice_catalog()


@app.get("/api/audio/<key>/<int:book>/<int:chapter>")
def audio(key, book, chapter):
    if key not in FILES:
        abort(404)
    return chapter_audio(FILES[key], EDITION_NAMES[key], book, chapter, request.args.get("voice"))


@app.get("/api/notices/<key>")
def notice(key):
    if key not in FILES:
        abort(404)
    path = FILES[key].with_suffix(".disclaimer.txt")
    if not path.is_file():
        abort(404)
    return send_file(path, mimetype="text/plain")


@app.get("/sw.js")
def service_worker():
    return app.send_static_file("sw.js")


if __name__ == "__main__":
    watched_assets = [
        str(path)
        for directory in (ROOT / "templates", ROOT / "static")
        for path in directory.rglob("*")
        if path.is_file()
    ]
    ignored_directories = [Path(app.instance_path), DATA, ROOT / ".venv"]
    app.run(
        host="0.0.0.0",
        debug=True,
        use_debugger=False,
        extra_files=[*watched_assets, str(ROOT / "passphrase_words.txt")],
        exclude_patterns=[str(directory / "*") for directory in ignored_directories],
    )
