import os

from dataclasses import asdict
from aiohttp import web
from univer import Univer, InvalidCredential
from pathlib import Path

from .database import (
    connect,
    get_user,
    update_univer_cookies,
)
from .utils import SECRET, is_dicts_equals, get_logger, get_headers
from .tokens import decode_token
from .routes import auth
from .routes.auth import auth_route


__dirname = Path(__file__).parent
logger = get_logger(__name__)

DATABASE_NAME = os.getenv("DATABASE_NAME", "univer")
connect(__dirname.parent / f"{DATABASE_NAME}.db")


routes = web.RouteTableDef()


routes.post("/auth/login")(auth.login)
routes.get("/auth/logout")(auth.logout)
routes.get("/auth/refresh")(auth.refresh)


@routes.get("/api/attestation")
@auth_route
async def handler(request: web.Request):
    token = decode_token(request.query.get("token"), SECRET)
    headers = get_headers(request)
    user = get_user(token["username"])
    if user is None:
        return web.Response(status=403, headers=headers)
    username, password, cookies = user
    univer = Univer(username, password, cookies)
    try:
        attestation = await univer.get_attestation()
    except InvalidCredential:
        return web.Response(status=403, headers=headers)
    if not is_dicts_equals(cookies, univer.cookies):
        update_univer_cookies(username, univer.cookies)
    return web.json_response([asdict(a) for a in attestation], headers=headers)


@routes.get("/api/schedule")
@auth_route
async def handler(request: web.Request):
    token = decode_token(request.query.get("token"), SECRET)
    headers = get_headers(request)
    user = get_user(token["username"])
    if user is None:
        return web.Response(status=403, headers=headers)
    username, password, cookies = user
    univer = Univer(username, password, cookies)
    try:
        schedule = await univer.get_schedule()
    except InvalidCredential:
        return web.Response(status=403, headers=headers)
    if not is_dicts_equals(cookies, univer.cookies):
        update_univer_cookies(username, univer.cookies)
    return web.json_response(asdict(schedule), headers=headers)


@routes.get("/api/exams")
@auth_route
async def handler(request: web.Request):
    token = decode_token(request.query.get("token"), SECRET)
    headers = get_headers(request)
    user = get_user(token["username"])
    if user is None:
        return web.Response(status=403, headers=headers)
    username, password, cookies = user
    univer = Univer(username, password, cookies)
    try:
        exams = await univer.get_exams()
    except InvalidCredential:
        return web.Response(status=403, headers=headers)
    if not is_dicts_equals(cookies, univer.cookies):
        update_univer_cookies(username, univer.cookies)
    return web.json_response([asdict(e) for e in exams], headers=headers)


public = __dirname.parent / "client" / "dist"


@web.middleware
async def error_middleware(request: web.Request, handler):
    print(request.method, request.path)
    if request.path == "/":
        return web.FileResponse(
            public / "index.html",
        )
    try:
        response = await handler(request)
        if response.status != 404:
            return response
    except web.HTTPException:
        return web.FileResponse(public / "index.html")


routes.static("/", public, show_index=True)


def run(port=7435):
    app = web.Application(middlewares=[error_middleware])
    app.add_routes(routes)
    web.run_app(app, port=port)
