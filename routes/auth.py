from aiohttp import web
import os

from univer import univers
from univer.exceptions import InvalidCredential

from ..database import (
    add_token_to_blacklist,
    add_user,
    delete_token_from_blacklist,
    is_token_in_blacklist,
    User,
)
from ..tokens import (
    check_access_token,
    check_refresh_token,
    clear_token,
    create_tokens,
    send_tokens,
    decode_token,
)
from ..utils import SECRET, get_logger, get_headers
from ..tokens import get_refresh_token


logger = get_logger(__name__)
logger.info = print


async def logout(request: web.Request):
    token = get_refresh_token(request)
    if token is None:
        logger.info("Refresh-token is None")
    elif not check_refresh_token(token, SECRET):
        delete_token_from_blacklist(token)
        logger.info("Invalid refresh-token")
    elif not is_token_in_blacklist(token):
        logger.info("Token added to blacklist")
        add_token_to_blacklist(token)

    headers = get_headers(request)
    return clear_token(headers)


async def refresh(request: web.Request):
    token = get_refresh_token(request)
    headers = get_headers(request)
    if token is None:
        logger.info("Refresh-token is None")
        return web.Response(status=401, headers=headers)

    if not check_refresh_token(token, SECRET):
        delete_token_from_blacklist(token)
        logger.info("Invalid refresh-token")
        return web.Response(status=401, headers=headers)

    if is_token_in_blacklist(token):
        logger.info("Refresh-token in blacklist")
        return web.Response(status=401, headers=headers)

    add_token_to_blacklist(token)
    decoded = decode_token(token, SECRET)
    username = decoded["username"]
    tokens = create_tokens(decoded, SECRET)
    logger.info(f"{username} - Tokens updated")
    return send_tokens(tokens, headers)


def __demo(username: str, password: str):
    if username.lower() != "demo" or password.lower() != "demo":
        return username, password
    return os.getenv("DEMO_USERNAME"), os.getenv("DEMO_PASSWORD")


async def login(request: web.Request):
    body = await request.json()
    username, password = __demo(body["username"], body["password"])
    univer_key = body.get("univer", "kstu")
    univer = univers[univer_key](username, password)
    headers = get_headers(request)
    try:
        cookies = await univer.login()
        user_id = add_user(User(None, cookies))
        tokens = create_tokens(
            {"username": username, "univer": univer_key, "user": user_id}, SECRET
        )
        return send_tokens(tokens, headers)
    except InvalidCredential:
        logger.info(f"{username} - InvalidCredential")
        return web.Response(status=401, headers=headers)


def __check_auth(request: web.Request):
    token = request.query.get("token")

    headers = get_headers(request)
    if not check_access_token(token, SECRET):
        logger.info("Invalid access token")
        return web.Response(status=401, headers=headers)
    try:
        token = decode_token(token, SECRET)
    except:
        logger.info(f"Unknown username={token['username']}")
        return web.Response(status=401, headers=headers)


def auth_route(function):
    async def f(request: web.Request):
        response = __check_auth(request)
        if response is not None:
            return response
        return await function(request)

    return f
