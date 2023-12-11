from datetime import timedelta
from aiohttp import web
import jwt
from ..utils import get_now


REFRESH_TOKEN_ALIVE = int(timedelta(hours=100).total_seconds())


def create_tokens(username: str, secret: str):
    now = get_now()
    access_token = jwt.encode(
        {"username": username, "exp": now + 10 * 60},
        secret,
    )
    refresh_token = jwt.encode(
        {"username": username, "iat": now},
        secret,
    )
    return refresh_token, access_token


def send_tokens(tokens, headers: dict[str, str]):
    refresh_token, access_token = tokens
    _headers = headers.copy()
    _headers["Set-Cookie"] = f"refresh-token={refresh_token}; HttpOnly"
    return web.json_response(access_token, headers=_headers)


def decode_token(token, secret):
    return jwt.decode(token, secret, algorithms=["HS256"])


def check_refresh_token(token, secret):
    decoded = decode_token(token, secret)
    if "iat" not in decoded:
        return False
    now = get_now()
    iat = decoded["iat"]
    return iat + REFRESH_TOKEN_ALIVE > now


def check_access_token(token, secret):
    try:
        decoded = decode_token(token, secret)
        if "exp" not in decoded:
            return False
        now = get_now()
        exp = decoded["exp"]
        return exp > now
    except:
        return False
