from datetime import datetime, timezone
import logging, sys
from pathlib import Path

__dirname = Path(__file__).parent


def readfile(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def get_headers(request):
    host = request.headers["Host"]

    return {
        "Access-Control-Allow-Origin": f"https://{host},http://{host}",
        "Access-Control-Allow-Credentials": "true",
    }


def is_dicts_equals(x: dict, y: dict):
    shared_items = {k: x[k] for k in x if k in y and x[k] == y[k]}
    return len(shared_items) == len(x)


def get_logger(name):
    logger = logging.getLogger(name)
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter(
        "[%(asctime)s] %(name)s | %(levelname)s | %(message)s"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def get_now():
    return int(datetime.now(timezone.utc).timestamp())


SECRET = readfile(__dirname / "private.key")
