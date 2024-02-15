from aiohttp import web
from univer import get_univer, Univer, UserCookies, ForbiddenException
from dataclasses import asdict, is_dataclass
from typing import Callable, Any

from ..database import SQLStorage
from ..utils import get_headers
from .auth import auth_route

from inspect import signature


storage = SQLStorage()


def get_univer_from_request(request: web.Request) -> Univer:
    language = request.query.get("lang") or "ru"

    cookies = request.cookies
    return get_univer(request.cookies["univer"])(
        cookies=UserCookies(
            token=cookies["token"],
            session_id=cookies["session_id"],
            username=cookies.get("username", "<unknown>"),
        ),
        language=language,
        storage=storage,
    )


def __asdict(value):
    if is_dataclass(value):
        return asdict(value)
    return value


def api_route(function: Callable[[Univer], Any] | Callable[[Univer, web.Request], Any]):
    async def f(request: web.Request):
        headers = get_headers(request)
        univer = get_univer_from_request(request)

        s = signature(function)
        data = (
            await function(univer, request)
            if len(s.parameters) == 2
            else await function(univer)
        )

        if isinstance(data, web.Response):
            return web.Response(body=data.body, headers=headers)
        if isinstance(data, list):
            result = [__asdict(d) for d in data]
        else:
            result = __asdict(data)

        return web.json_response(result, headers=headers)

    return auth_route(f)
