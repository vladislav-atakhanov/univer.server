from datetime import datetime, timezone
import logging, sys
from pathlib import Path
from aiohttp import web
from multidict import CIMultiDict

__dirname = Path(__file__).parent


def get_headers(request: web.Request):
    host = request.headers["Host"]
    origin = request.headers.get("Origin")
    allowed_origin = f"https://{host},http://{host}" if origin is None else origin

    headers = CIMultiDict()
    headers.add("Access-Control-Allow-Origin", allowed_origin)
    headers.add("Access-Control-Allow-Credentials", "true")

    return headers


def readfile(path: str):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def is_dicts_equals(x: dict, y: dict):
    shared_items = {k: x[k] for k in x if k in y and x[k] == y[k]}
    return len(shared_items) == len(x)


def get_logger(name, format="[%(asctime)s] %(name)s | %(levelname)s | %(message)s"):
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.DEBUG)
    formatter = logging.Formatter(format)
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger


def get_now():
    return int(datetime.now(timezone.utc).timestamp())


SECRET = readfile(__dirname / "private.key")


def encrypt(message: str, key=SECRET):
    message_length = len(message)
    key = (key * (message_length // len(key) + 1))[:message_length]
    result = ""
    for m, k in zip(message, key):
        result += chr(ord(m) ^ ord(k))
    return result


decrypt = encrypt
