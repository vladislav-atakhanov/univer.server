import os
from aiohttp import web
from univer import univers, Univer
from dataclasses import asdict, is_dataclass
from typing import Callable, Any

from ..exceptions import BadRequest
from ..database import get_user, update_user, SQLStorage, add_user, User
from ..utils import SECRET, get_headers, is_dicts_equals, decrypt, encrypt
from ..tokens import decode_token
from .auth import auth_route


def __asdict(value):
    if is_dataclass(value):
        return asdict(value)
    return value


storage = SQLStorage()


def decrypt_password(query: dict[str, str]):
    date = query["date"]
    encrypted = query["key"]
    key = encrypt(f"{date}")
    password = decrypt(encrypted, key)
    if password == "demo":
        return os.getenv("DEMO_PASSWORD")
    return password


def __get_cookies(user_id: str | None):
    if user_id is None:
        return None
    user = get_user(user_id)
    if user is None:
        return None
    return user.cookies


def __update_cookies(user_id: str | None, cookies: dict[str, str]):
    if user_id is None:
        return
    user = get_user(user_id)
    if user is None:
        add_user(User(user_id, cookies))
        return
    if not is_dicts_equals(user.cookies, cookies):
        user.cookies = cookies
        update_user(user)


def api_route(function: Callable[[Univer], Any]):
    async def f(request: web.Request):
        token = decode_token(request.query.get("token"), SECRET)
        language = request.query.get("lang") or "ru"
        headers = get_headers(request)

        if request.query.get("key") is None:
            raise BadRequest

        user_id = token.get("user")
        cookies = __get_cookies(user_id)
        password = decrypt_password(request.query)

        univer_key = token.get("univer")
        if univer_key is None:
            raise BadRequest
        univer: Univer = univers[univer_key](
            token["username"],
            password,
            cookies,
            language=language,
            storage=storage,
        )

        data = await function(univer)

        __update_cookies(user_id, univer.cookies)

        if isinstance(data, list):
            result = [__asdict(d) for d in data]
        else:
            result = __asdict(data)

        return web.json_response(result, headers=headers)

    return auth_route(f)
