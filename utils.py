from datetime import datetime, timezone
import logging, sys
from aiohttp import web
from multidict import CIMultiDict


def get_headers(request: web.Request):
    host = request.headers["Host"]
    origin = request.headers.get("Origin")
    allowed_origin = f"https://{host},http://{host}" if origin is None else origin

    headers = CIMultiDict()
    headers.add("Access-Control-Allow-Origin", allowed_origin)
    headers.add("Access-Control-Allow-Credentials", "true")

    return headers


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
