from aiohttp import web
from univer import univers
from univer.type import Univer
from dataclasses import asdict, is_dataclass
from typing import Callable, Any

from ..database import get_user, update_univer_cookies
from ..utils import SECRET, get_headers, is_dicts_equals
from ..tokens import decode_token
from .auth import auth_route, DEFAULT_UNIVER


def __asdict(value):
    if is_dataclass(value):
        return asdict(value)
    return value


def api_route(function: Callable[[Univer], Any]):
    async def f(request: web.Request):
        token = decode_token(request.query.get("token"), SECRET)
        language = request.query.get("lang") or "ru"
        headers = get_headers(request)
        user = get_user(token["username"])
        if user is None:
            return web.Response(status=401, headers=headers)
        username, password, cookies = user

        univer = univers[DEFAULT_UNIVER](username, password, cookies, language=language)

        data = await function(univer)

        if not is_dicts_equals(cookies, univer.cookies):
            update_univer_cookies(username, univer.cookies)

        if isinstance(data, list):
            result = [__asdict(d) for d in data]
        else:
            result = __asdict(data)

        return web.json_response(result, headers=headers)

    return auth_route(f)
