from datetime import timedelta
from aiohttp import web
import jwt
from ..utils import get_now


REFRESH_TOKEN_ALIVE = timedelta(weeks=50).total_seconds()
ACCESS_TOKEN_ALIVE = timedelta(minutes=10).total_seconds()
REFRESH_TOKEN_KEY = "token"


def create_tokens(payload: dict[str, str], secret: str):
    now = get_now()
    access_token = jwt.encode(
        {**payload, "exp": now + ACCESS_TOKEN_ALIVE},
        secret,
    )
    refresh_token = jwt.encode(
        {**payload, "iat": now},
        secret,
    )
    return refresh_token, access_token


def send_tokens(tokens, headers: dict[str, str]):
    refresh_token, access_token = tokens
    return web.json_response([refresh_token, access_token], headers=headers)


def clear_token(headers: dict[str, str]):
    headers["Set-Cookie"] = f"{REFRESH_TOKEN_KEY}=deleted; HttpOnly"
    return web.json_response("200 OK", headers=headers)


def get_refresh_token(request: web.Request):
    return request.query.get(REFRESH_TOKEN_KEY)


def decode_token(token, secret, verify=True) -> dict[str, str]:
    return jwt.decode(token, secret, algorithms=["HS256"], verify=verify)


def check_refresh_token(token, secret):
    try:
        decoded = decode_token(token, secret)
        if "iat" not in decoded:
            return False
        now = get_now()
        iat = decoded["iat"]
        return iat + REFRESH_TOKEN_ALIVE > now
    except:
        return False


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


def get_token_payload(token: str, secret):
    if not token:
        return
    decoded = decode_token(token, secret, False)
    if decoded:
        return decoded
