import argparse
import gzip
import hashlib
import json
import platform
import re
import ssl
import subprocess
import threading
import os
from collections import OrderedDict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from flask import (
    Flask,
    Response,
    abort,
    render_template,
    request,
)

from chapter_audio import chapter_audio, load_books, voice_catalog
from extra_guides import extra_sections
from profiles import profiles


# ============================================================
# Application configuration
# ============================================================

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "bible-3.0"

MIB = 1024 * 1024

app = Flask(__name__)

app.config.update(
    PROFILE_DB=Path(app.instance_path) / "reading.sqlite3",
    CHAPTER_AUDIO_DIR=Path(app.instance_path) / "chapter-audio",
    KOKORO_MODEL=(
        Path(app.instance_path)
        / "kokoro"
        / "kokoro-v1.0.int8.onnx"
    ),
    KOKORO_VOICES=(
        Path(app.instance_path)
        / "kokoro"
        / "voices-v1.0.bin"
    ),

    # Avoid checking template modification times on every request.
    TEMPLATES_AUTO_RELOAD=False,

    # Keep compiled templates in memory.
    EXPLAIN_TEMPLATE_LOADING=False,

    # Cache static resources in the browser.
    SEND_FILE_MAX_AGE_DEFAULT=3600,
)

app.register_blueprint(profiles)


# ============================================================
# Hardware and server metadata
# ============================================================

SERVER_OS = platform.platform()
PYTHON_VERSION = platform.python_version()


@lru_cache(maxsize=1)
def git_metadata():
    def git(*args):
        try:
            result = subprocess.run(
                ["git", "-C", str(ROOT), *args],
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )

            if result.returncode == 0:
                return result.stdout.strip()

        except (OSError, subprocess.TimeoutExpired):
            pass

        return ""

    branch = git("branch", "--show-current") or "unknown"
    commit = git("rev-parse", "HEAD") or "unknown"
    dirty = bool(git("status", "--porcelain"))

    return branch, commit, dirty


# ============================================================
# RAM-based resource cache
# ============================================================

@dataclass(frozen=True, slots=True)
class CachedResource:
    raw: bytes
    compressed: bytes | None
    etag: str
    compressed_etag: str | None

    @property
    def size(self):
        return (
            len(self.raw)
            + (
                len(self.compressed)
                if self.compressed is not None
                else 0
            )
        )


class ResourceCache:
    """
    Thread-safe, memory-bounded LRU resource cache.

    Cache hits require no filesystem access.

    Concurrent cache misses are serialized to reduce random
    seeking on mechanical hard drives.
    """

    def __init__(self, max_bytes=128 * MIB):
        self.max_bytes = max_bytes

        self._entries = OrderedDict()
        self._size = 0

        self._lock = threading.RLock()
        self._disk_lock = threading.Lock()

        self._hits = 0
        self._misses = 0
        self._evictions = 0

    def _lookup(self, key):
        resource = self._entries.get(key)

        if resource is not None:
            self._entries.move_to_end(key)

        return resource

    def get(self, path, compress=True):
        key = (path, compress)

        # Fast path: no disk access.
        with self._lock:
            resource = self._lookup(key)

            if resource is not None:
                self._hits += 1
                return resource

        # Only one resource cache miss reads from disk at a time.
        with self._disk_lock:

            # Another thread may have loaded the same resource
            # while this thread was waiting.
            with self._lock:
                resource = self._lookup(key)

                if resource is not None:
                    self._hits += 1
                    return resource

                self._misses += 1

            raw = path.read_bytes()

            compressed = None
            compressed_etag = None

            # Compression level 1 prioritizes responsiveness.
            if compress and len(raw) >= 1024:
                candidate = gzip.compress(
                    raw,
                    compresslevel=1,
                    mtime=0,
                )

                if len(candidate) < len(raw):
                    compressed = candidate

                    compressed_etag = hashlib.blake2b(
                        compressed,
                        digest_size=16,
                    ).hexdigest()

            resource = CachedResource(
                raw=raw,
                compressed=compressed,
                etag=hashlib.blake2b(
                    raw,
                    digest_size=16,
                ).hexdigest(),
                compressed_etag=compressed_etag,
            )

            with self._lock:

                # Do not retain resources larger than the cache.
                if resource.size > self.max_bytes:
                    return resource

                while (
                    self._entries
                    and self._size + resource.size
                    > self.max_bytes
                ):
                    _, removed = self._entries.popitem(
                        last=False
                    )

                    self._size -= removed.size
                    self._evictions += 1

                self._entries[key] = resource
                self._size += resource.size

            return resource

    def clear(self):
        with self._disk_lock:
            with self._lock:
                self._entries.clear()
                self._size = 0

    def stats(self):
        with self._lock:
            requests = self._hits + self._misses

            return {
                "entries": len(self._entries),
                "bytes": self._size,
                "memory_mib": round(self._size / MIB, 2),
                "limit_mib": round(self.max_bytes / MIB, 2),
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
                "hit_rate": (
                    round(self._hits / requests * 100, 2)
                    if requests
                    else 0
                ),
            }


RESOURCE_CACHE = ResourceCache(
    max_bytes=128 * MIB
)


# ============================================================
# Bible edition index
# ============================================================

FILES = {
    path.stem: path
    for path in (DATA / "json").glob("*_*.json")
    if path.stem != "book_names"
}

NOTICES = {}
CATALOG = []

CATALOG_PATTERN = re.compile(
    r"\| (.*?) \| (.*?) \| `([\w-]+)` \| (.*?)\s*\|"
)

for line in (
    DATA / "README.md"
).read_text(encoding="utf-8").splitlines():

    match = CATALOG_PATTERN.fullmatch(line)

    if match and match[3] in FILES:
        language, name, key, notes = match.groups()

        CATALOG.append(
            {
                "id": key,
                "language": language.split(" ", 1)[-1],
                "name": name,
                "notes": notes,
            }
        )


indexed_editions = {
    entry["id"]
    for entry in CATALOG
}

for key in sorted(FILES.keys() - indexed_editions):
    language, _, edition = key.partition("_")

    CATALOG.append(
        {
            "id": key,
            "language": language,
            "name": edition.upper(),
            "notes": "",
        }
    )


# Check disclaimer existence only once.

for entry in CATALOG:
    key = entry["id"]

    path = FILES[key].with_suffix(
        ".disclaimer.txt"
    )

    exists = path.is_file()

    entry["notice"] = exists

    if exists:
        NOTICES[key] = path


EDITION_NAMES = {
    entry["id"]: entry["name"]
    for entry in CATALOG
}


# ============================================================
# Pre-serialized catalog
# ============================================================

CATALOG_JSON = json.dumps(
    CATALOG,
    ensure_ascii=False,
    separators=(",", ":"),
).encode("utf-8")

CATALOG_GZIP = gzip.compress(
    CATALOG_JSON,
    compresslevel=1,
    mtime=0,
)

CATALOG_RESOURCE = CachedResource(
    raw=CATALOG_JSON,
    compressed=CATALOG_GZIP,
    etag=hashlib.blake2b(
        CATALOG_JSON,
        digest_size=16,
    ).hexdigest(),
    compressed_etag=hashlib.blake2b(
        CATALOG_GZIP,
        digest_size=16,
    ).hexdigest(),
)


# ============================================================
# HTTP response helpers
# ============================================================

def resource_response(
    resource,
    mimetype,
    max_age=3600,
):
    accepts_gzip = (
        request.accept_encodings["gzip"] > 0
    )

    use_gzip = (
        accepts_gzip
        and resource.compressed is not None
    )

    if use_gzip:
        payload = resource.compressed
        etag = resource.compressed_etag
    else:
        payload = resource.raw
        etag = resource.etag

    response = Response(
        payload,
        mimetype=mimetype,
    )

    response.set_etag(etag)

    response.cache_control.public = True
    response.cache_control.max_age = max_age

    response.vary.add("Accept-Encoding")

    if use_gzip:
        response.headers["Content-Encoding"] = "gzip"

    response.make_conditional(request)

    return response


def cached_file_response(
    path,
    mimetype,
    max_age=3600,
    compress=True,
):
    try:
        resource = RESOURCE_CACHE.get(
            path,
            compress=compress,
        )

    except FileNotFoundError:
        abort(404)

    return resource_response(
        resource,
        mimetype=mimetype,
        max_age=max_age,
    )


# ============================================================
# Cached application data
# ============================================================

@lru_cache(maxsize=1)
def cached_extra_sections():
    return extra_sections()


@lru_cache(maxsize=512)
def cached_chapter_count(key):
    source = FILES[key]

    resource = RESOURCE_CACHE.get(source)

    # Parse the existing in-memory JSON instead of reading the
    # Bible from the HDD a second time.
    document = json.loads(resource.raw)

    if isinstance(document, list):
        books = document

    elif (
        isinstance(document, dict)
        and isinstance(document.get("books"), list)
    ):
        books = document["books"]

    else:
        # Compatibility fallback for other Bible JSON layouts.
        books = load_books(
            source,
            source.stat().st_mtime_ns,
        )

    return sum(
        len(book["chapters"])
        for book in books
    )


# ============================================================
# Startup initialization
# ============================================================

def warm_templates():
    """
    Compile Jinja templates before serving HTTP requests.
    """

    for name in app.jinja_env.list_templates():

        if name.endswith(
            (".html", ".jinja", ".jinja2")
        ):
            app.jinja_env.get_template(name)


def initialize_application(preload=None):
    with app.app_context():

        git_metadata()
        cached_extra_sections()

        warm_templates()

        if preload:
            for key in preload:

                if key not in FILES:
                    print(
                        f"Unknown Bible edition: {key}",
                        flush=True,
                    )
                    continue

                print(
                    f"Preloading Bible edition: {key}",
                    flush=True,
                )

                RESOURCE_CACHE.get(FILES[key])
                cached_chapter_count(key)

                if key in NOTICES:
                    RESOURCE_CACHE.get(NOTICES[key])


# ============================================================
# HTTP routes
# ============================================================

@app.get("/debug")
def debug():
    client_data = {
        "ip": request.remote_addr,
        "user_agent": request.user_agent.string,
        "language": request.accept_languages.best,
        "platform": request.headers.get(
            "Sec-CH-UA-Platform",
            "Unknown",
        ).strip('"'),
        "browser": request.headers.get(
            "Sec-CH-UA",
            "Unknown",
        ),
        "mobile": (
            request.headers.get("Sec-CH-UA-Mobile")
            == "?1"
        ),

        # Avoid returning authentication credentials.
        "headers": {
            key: value
            for key, value in request.headers.items()
            if key.lower() not in {
                "authorization",
                "cookie",
                "proxy-authorization",
                "x-api-key",
            }
        },

        "resource_cache": RESOURCE_CACHE.stats(),
    }

    response = app.json.response(client_data)
    response.cache_control.no_store = True

    return response


@app.get("/")
def index():
    git_branch, git_commit, git_dirty = git_metadata()

    return render_template(
        "index.html",
        server_os=SERVER_OS,
        python_version=PYTHON_VERSION,
        git_branch=git_branch,
        git_commit=git_commit,
        git_dirty=git_dirty,
        extra_sections=cached_extra_sections(),
    )


@app.get("/api/catalog")
def catalog():
    return resource_response(
        CATALOG_RESOURCE,
        mimetype="application/json",
        max_age=3600,
    )


@app.get("/api/bibles/<key>")
def bible(key):
    source = FILES.get(key)

    if source is None:
        abort(404)

    return cached_file_response(
        source,
        mimetype="application/json",
        max_age=86400,
    )


@app.get("/api/chapter-count/<key>")
def chapter_count(key):
    if key not in FILES:
        abort(404)

    try:
        total = cached_chapter_count(key)

    except FileNotFoundError:
        abort(404)

    response = app.json.response(
        {"total": total}
    )

    response.cache_control.public = True
    response.cache_control.max_age = 86400

    return response


@app.get("/api/audio/voices")
def audio_voices():
    # Retain the original function's behavior because its
    # implementation and return type are not known here.
    return voice_catalog()


@app.get("/api/audio/<key>/<int:book>/<int:chapter>")
def audio(key, book, chapter):
    source = FILES.get(key)

    if source is None:
        abort(404)

    return chapter_audio(
        source,
        EDITION_NAMES[key],
        book,
        chapter,
        request.args.get("voice"),
        request.args.get("engine", "kokoro"),
    )


@app.get("/api/notices/<key>")
def notice(key):
    path = NOTICES.get(key)

    if path is None:
        abort(404)

    return cached_file_response(
        path,
        mimetype="text/plain",
        max_age=86400,
    )


@app.get("/sw.js")
def service_worker():
    return cached_file_response(
        Path(app.static_folder) / "sw.js",
        mimetype="application/javascript",
        max_age=0,
    )


# ============================================================
# Command-line arguments
# ============================================================

def parse_args():
    parser = argparse.ArgumentParser(
        description=(
            "HDD-optimized Bible reading web server"
        )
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

    debug_group = parser.add_mutually_exclusive_group()

    debug_group.add_argument(
        "--debug",
        dest="debug",
        action="store_true",
        help="Enable development mode and automatic reloading",
    )

    debug_group.add_argument(
        "--no-debug",
        dest="debug",
        action="store_false",
        help="Disable development mode",
    )

    parser.set_defaults(debug=True)

    parser.add_argument(
        "--cache-mib",
        type=int,
        default=128,
        metavar="MIB",
        help="Maximum resource cache size (default: 128 MiB)",
    )

    parser.add_argument(
        "--preload",
        nargs="+",
        metavar="EDITION",
        default=[],
        help="Bible editions to preload into RAM at startup",
    )

    args = parser.parse_args()

    if not 1 <= args.port <= 65535:
        parser.error(
            "--port must be between 1 and 65535"
        )

    if args.cache_mib < 0:
        parser.error(
            "--cache-mib cannot be negative"
        )

    if bool(args.tls_cert) != bool(args.tls_key):
        parser.error(
            "--tls-cert and --tls-key must be supplied together"
        )

    args.ssl_context = None

    if args.tls_cert and args.tls_key:

        for path in (args.tls_cert, args.tls_key):

            if not path.is_file():
                parser.error(
                    f"TLS file does not exist: {path}"
                )

        try:
            context = ssl.SSLContext(
                ssl.PROTOCOL_TLS_SERVER
            )

            context.minimum_version = (
                ssl.TLSVersion.TLSv1_2
            )

            context.load_cert_chain(
                certfile=str(args.tls_cert),
                keyfile=str(args.tls_key),
            )

            args.ssl_context = context

        except (OSError, ValueError) as exc:
            parser.error(
                f"Failed to load TLS certificate: {exc}"
            )

    return args


# ============================================================
# Application entry point
# ============================================================

if __name__ == "__main__":
    args = parse_args()

    RESOURCE_CACHE = ResourceCache(
    max_bytes=int(
        os.environ.get("CHRISTWARD_CACHE_MIB", "2048")
    ) * MIB
)

    app.config["TEMPLATES_AUTO_RELOAD"] = args.debug

    watched_assets = []
    ignored_directories = []

    # Do not recursively scan directories unless the
    # development reloader is explicitly enabled.
    if args.debug:

        watched_assets = [
            str(path)
            for directory in (
                ROOT / "templates",
                ROOT / "static",
            )
            for path in directory.rglob("*")
            if path.is_file()
        ]

        watched_assets.append(
            str(ROOT / "passphrase_words.txt")
        )

        ignored_directories = [
            Path(app.instance_path),
            DATA,
            ROOT / ".venv",
            ROOT / ".git",
        ]

    # Avoid expensive initialization in the reloader's
    # supervising process.
    from werkzeug.serving import is_running_from_reloader

    if not args.debug or is_running_from_reloader():
        initialize_application(
            preload=args.preload,
        )

        print(
            f"Resource cache limit: {args.cache_mib} MiB",
            flush=True,
        )

        print(
            f"Indexed {len(FILES)} Bible editions",
            flush=True,
        )

    app.run(
        host=args.host,
        port=args.port,
        debug=args.debug,
        threaded=True,
        use_debugger=True,
        use_reloader=args.debug,
        ssl_context=args.ssl_context,
        extra_files=watched_assets,
        exclude_patterns=[
            str(directory / "*")
            for directory in ignored_directories
        ],
    )