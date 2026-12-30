import argparse
import platform
import re
import subprocess
import ssl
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
FILES = {
    path.stem: path
    for path in (DATA / "json").glob("*_*.json")
    if path.stem != "book_names"
}

CATALOG = []

for line in (DATA / "README.md").read_text(encoding="utf-8").splitlines():
    match = re.fullmatch(
        r"\| (.*?) \| (.*?) \| `([\w-]+)` \| (.*?)\s*\|",
        line,
    )
    if match and match[3] in FILES:
        language, name, key, notes = match.groups()
        CATALOG.append(
            dict(
                id=key,
                language=language.split(" ", 1)[-1],
                name=name,
                notes=notes,
            )
        )

for key in sorted(FILES.keys() - {entry["id"] for entry in CATALOG}):
    CATALOG.append(
        dict(
            id=key,
            language=key.split("_")[0],
            name=key.split("_")[1].upper(),
            notes="",
        )
    )

for entry in CATALOG:
    entry["notice"] = FILES[entry["id"]].with_suffix(
        ".disclaimer.txt"
    ).is_file()

EDITION_NAMES = {entry["id"]: entry["name"] for entry in CATALOG}


def git_metadata():
    def git(*args):
        result = subprocess.run(
            ["git", "-C", str(ROOT), *args],
            capture_output=True,
            text=True,
            check=False,
        )
        return result.stdout.strip() if result.returncode == 0 else ""

    branch = git("branch", "--show-current") or "unknown"
    commit = git("rev-parse", "HEAD") or "unknown"
    dirty = bool(git("status", "--porcelain"))
    return branch, commit, dirty

@app.get("/debug")
def debug():
    client_data = {
        "ip": request.remote_addr,
        "user_agent": request.user_agent.string,
        "language": request.accept_languages.best,
        "platform": request.headers.get("Sec-CH-UA-Platform", "Unknown").strip('"'),
        "browser": request.headers.get("Sec-CH-UA", "Unknown"),
        "mobile": request.headers.get("Sec-CH-UA-Mobile") == "?1",
        "headers": dict(request.headers),
    }
    return client_data

@app.get("/")
def index():
    git_branch, git_commit, git_dirty = git_metadata()
    return render_template(
        "index.html",
        server_os=platform.platform(),
        python_version=platform.python_version(),
        git_branch=git_branch,
        git_commit=git_commit,
        git_dirty=git_dirty,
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
    return chapter_audio(
        FILES[key],
        EDITION_NAMES[key],
        book,
        chapter,
        request.args.get("voice"),
        request.args.get("engine", "kokoro"),
    )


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


def parse_args():
    parser = argparse.ArgumentParser(
        description="Bible reading web server"
    )

    parser.add_argument(
        "--host",
        default="0.0.0.0",
        help="Server bind address (default: 0.0.0.0)",
    )

    parser.add_argument(
        "--port",
        type=int,
        default=5000,
        help="Server listening port (default: 5000)",
    )

    parser.add_argument(
        "--tls-cert",
        type=Path,
        metavar="FILE",
        help="Path to the PEM TLS certificate or full chain",
    )

    parser.add_argument(
        "--tls-key",
        type=Path,
        metavar="FILE",
        help="Path to the PEM TLS private key",
    )

    parser.add_argument(
        "--no-debug",
        action="store_true",
        help="Disable debug mode and automatic reloading",
    )

    args = parser.parse_args()

    if not 1 <= args.port <= 65535:
        parser.error("--port must be between 1 and 65535")

    if bool(args.tls_cert) != bool(args.tls_key):
        parser.error(
            "--tls-cert and --tls-key must be supplied together"
        )

    args.ssl_context = None

    if args.tls_cert and args.tls_key:
        for path in (args.tls_cert, args.tls_key):
            if not path.is_file():
                parser.error(f"TLS file does not exist: {path}")

        try:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            context.load_cert_chain(
                certfile=str(args.tls_cert),
                keyfile=str(args.tls_key),
            )
            args.ssl_context = context

        except (OSError, ValueError) as exc:
            parser.error(f"Failed to load TLS certificate: {exc}")

    return args


if __name__ == "__main__":
    args = parse_args()

    watched_assets = [
        str(path)
        for directory in (ROOT / "templates", ROOT / "static")
        for path in directory.rglob("*")
        if path.is_file()
    ]

    ignored_directories = [
        Path(app.instance_path),
        DATA,
        ROOT / ".venv",
    ]

    app.run(
        host=args.host,
        port=args.port,
        debug=not args.no_debug,
        use_debugger=False,
        ssl_context=args.ssl_context,
        extra_files=[
            *watched_assets,
            str(ROOT / "passphrase_words.txt"),
        ],
        exclude_patterns=[
            str(directory / "*")
            for directory in ignored_directories
        ],
    )
