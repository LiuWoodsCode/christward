import os

bind = "100.104.35.13:5000"

workers = 1
threads = 4
worker_class = "gthread"

timeout = 600
graceful_timeout = 30
keepalive = 5

accesslog = "-"
errorlog = "-"
loglevel = "info"

preload_app = False
max_requests = 0

certfile = (
    "/home/dapixelprowler/christward/tls/"
    "stickerbomb-1.tail38c28.ts.net.crt"
)

keyfile = (
    "/home/dapixelprowler/christward/tls/"
    "stickerbomb-1.tail38c28.ts.net.key"
)


def post_worker_init(worker):
    from app import (
        initialize_application,
        RESOURCE_CACHE,
        FILES,
    )

    preload = os.environ.get(
        "CHRISTWARD_PRELOAD", "en_kjv"
    ).split()

    if preload == ["all"]:
        preload = sorted(FILES)

    worker.log.info(
        "Initializing Christward RAM cache"
    )

    initialize_application(preload=preload)

    worker.log.info(
        "Cache initialized: %s",
        RESOURCE_CACHE.stats(),
    )