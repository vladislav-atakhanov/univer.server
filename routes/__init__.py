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

from inspect import signature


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


def __update_cookies(user_id: str, cookies: dict[str, str]):
    user = get_user(user_id)
    if user is None:
        add_user(User(user_id, cookies))
        return
    if not is_dicts_equals(user.cookies, cookies):
        user.cookies = cookies
        update_user(user)


def get_user_from_request(request: web.Request):
    token = decode_token(request.query.get("token"), SECRET)
    username = token.get("username")
    univer = token.get("univer")
    user_id = encrypt(username, univer)
    return User(
        id=user_id, cookies=__get_cookies(user_id), username=username, univer=univer
    )


def get_univer(request: web.Request, user=None) -> Univer:
    language = request.query.get("lang") or "ru"

    if request.query.get("key") is None:
        raise BadRequest

    if user is None:
        user = get_user_from_request(request)
    password = decrypt_password(request.query)

    if user.univer is None:
        raise BadRequest

    return univers[user.univer](
        user.username,
        password,
        cookies=user.cookies,
        language=language,
        storage=storage,
    )


def api_route(function: Callable[[Univer], Any] | Callable[[Univer, web.Request], Any]):
    async def f(request: web.Request):
        headers = get_headers(request)
        user = get_user_from_request(request)
        univer = get_univer(request, user=user)

        s = signature(function)
        data = (
            await function(univer, request)
            if len(s.parameters) == 2
            else await function(univer)
        )

        __update_cookies(user.id, univer.cookies)

        if isinstance(data, web.Response):
            return web.Response(body=data.body, headers=headers)
        if isinstance(data, list):
            result = [__asdict(d) for d in data]
        else:
            result = __asdict(data)

        return web.json_response(result, headers=headers)

    return auth_route(f)
