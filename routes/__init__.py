from pprint import pprint
from aiohttp import web
from univer import univers, Univer
from dataclasses import asdict, is_dataclass
from typing import Callable, Any

from ..database import get_user, update_user, SQLStorage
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
    return decrypt(encrypted, key)


def api_route(function: Callable[[Univer], Any]):
    async def f(request: web.Request):
        token = decode_token(request.query.get("token"), SECRET)
        language = request.query.get("lang") or "ru"
        headers = get_headers(request)
        user = get_user(token["user"])
        password = decrypt_password(request.query)
        if user is None:
            return web.Response(status=401, headers=headers)

        univer: Univer = univers[token["univer"]](
            token["username"],
            password,
            user.cookies,
            language=language,
            storage=storage,
        )

        data = await function(univer)

        if not is_dicts_equals(user.cookies, univer.cookies):
            user.cookies = univer.cookies
            update_user(user)

        if isinstance(data, list):
            result = [__asdict(d) for d in data]
        else:
            result = __asdict(data)

        return web.json_response(result, headers=headers)

    return auth_route(f)
