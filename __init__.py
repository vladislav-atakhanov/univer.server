import os

from dataclasses import asdict
from aiohttp import web
from univer import Univer
from univer.exceptions import InvalidCredential
from pathlib import Path

from .database import (
    add_token_to_blacklist,
    connect,
    add_user,
    delete_token_from_blacklist,
    get_user,
    is_token_in_blacklist,
    update_univer_cookies,
)
from .utils import is_dicts_equals, readfile, get_logger
from .tokens import (
    check_access_token,
    check_refresh_token,
    create_tokens,
    send_tokens,
    decode_token,
)


__dirname = Path(__file__).parent

logger = get_logger(__name__)

HEADERS = {
    "Access-Control-Allow-Origin": "http://localhost:5173",
    "Access-Control-Allow-Credentials": "true",
}
SECRET = readfile(__dirname / "private.key")
DATABASE_NAME = os.getenv("DATABASE_NAME", "univer")
connect(f"{DATABASE_NAME}.db")


routes = web.RouteTableDef()


@routes.post("/auth/login")
async def handler(request: web.Request):
    body = await request.json()
    username, password = body["username"], body["password"]
    univer = Univer(username, password)
    try:
        cookies = await univer.login()
        add_user(username, password, cookies)
        tokens = create_tokens(username, SECRET)
        return send_tokens(tokens, HEADERS)
    except InvalidCredential:
        logger.info(f"{username} - InvalidCredential")
        return web.Response(status=403)


@routes.get("/auth/refresh")
async def handler(request: web.Request):
    logger.info("GET /auth/refresh")
    token = request.cookies.get("refresh-token", None)
    if token is None:
        logger.info("Refresh-token is None")
        return web.Response(status=403, headers=HEADERS)

    if not check_refresh_token(token, SECRET):
        delete_token_from_blacklist(token)
        logger.info("Invalid refresh-token")
        return web.Response(status=403, headers=HEADERS)

    if is_token_in_blacklist(token):
        logger.info("Refresh-token in blacklist")
        return web.Response(status=403, headers=HEADERS)

    add_token_to_blacklist(token)
    decoded = decode_token(token, SECRET)
    username = decoded["username"]
    tokens = create_tokens(username, SECRET)
    logger.info(f"{username} - Tokens updated")
    return send_tokens(tokens, HEADERS)


def check_auth(request: web.Request):
    token = request.query.get("token")
    if not check_access_token(token, SECRET):
        logger.info("Invalid access token")
        return web.Response(status=403, headers=HEADERS)
    try:
        token = decode_token(token, SECRET)
    except:
        logger.info(f"Unknown username={token['username']}")
        return web.Response(status=403, headers=HEADERS)


def auth_route(function):
    async def f(request: web.Request):
        response = check_auth(request)
        if response is not None:
            return response
        return await function(request)

    return f


@routes.get("/api/attestation")
@auth_route
async def handler(request: web.Request):
    token = decode_token(request.query.get("token"), SECRET)
    username, password, cookies = get_user(token["username"])
    univer = Univer(username, password, cookies)
    attestation = await univer.get_attestation()
    if not is_dicts_equals(cookies, univer.cookies):
        update_univer_cookies(username, univer.cookies)
    return web.json_response([asdict(a) for a in attestation], headers=HEADERS)


app = web.Application()
app.add_routes(routes)


def run(port=7435):
    web.run_app(app, port=port)
