import os
from aiohttp import web
from univer import get_univer
from univer.exceptions import InvalidCredential, ForbiddenException
from ..utils import get_logger, get_headers
from ..exceptions import BadRequest

logger = get_logger(__name__)

DELETED = "null"
COOKIE_KEYS = "token", "session_id", "univer", "username"


async def logout(request: web.Request):
    headers = get_headers(request)

    for key in COOKIE_KEYS:
        headers.add(
            "Set-Cookie",
            f"{key}={DELETED}; Path=/; HttpOnly; Expires=Thu, 01 Jan 1970 00:00:00 GMT",
        )
    return web.Response(status=200, headers=headers)


def __demo(username: str, password: str):
    if username.lower() != "demo" or password.lower() != "demo":
        return username, password
    return os.getenv("DEMO_USERNAME"), os.getenv("DEMO_PASSWORD")


async def login(request: web.Request):
    body = await request.json()
    username, password = __demo(body["username"], body["password"])
    univer_key = body.get("univer", "kstu")
    univer = get_univer(univer_key)()
    cookies = await univer.login(username, password)
    headers = get_headers(request)
    try:
        headers.add("Set-Cookie", f"token={cookies.token}; Path=/; HttpOnly;")
        headers.add("Set-Cookie", f"session_id={cookies.session_id}; Path=/; HttpOnly")
        headers.add("Set-Cookie", f"username={cookies.username}; Path=/; HttpOnly")
        headers.add("Set-Cookie", f"univer={univer_key}; Path=/; HttpOnly")
        return web.Response(status=200, headers=headers)
    except InvalidCredential:
        logger.info(f"{username} - InvalidCredential")
        return web.Response(status=401, headers=headers)


def __check_auth(request: web.Request):
    if "token" in request.query:
        raise BadRequest
    cookies = request.cookies
    for key in COOKIE_KEYS:
        if key not in cookies:
            raise ForbiddenException
        if cookies.get(key) == DELETED:
            raise InvalidCredential


def auth_route(function):
    async def f(request: web.Request):
        response = __check_auth(request)
        if response is not None:
            return response
        return await function(request)

    return f
