import os

from aiohttp import web
from univer import Univer, InvalidCredential, AuthorisationError, TimeoutError
from pathlib import Path

from .database import connect
from .utils import SECRET, get_headers
from .routes import api_route, auth


VERSION = "Z4tNr7"

__dirname = Path(__file__).parent

DATABASE_NAME = os.getenv("DATABASE_NAME", "univer")
connect(__dirname.parent / f"{DATABASE_NAME}.db")


routes = web.RouteTableDef()
routes.post("/auth/login")(auth.login)
routes.get("/auth/logout")(auth.logout)
routes.get("/auth/refresh")(auth.refresh)


@routes.get("/api/attestation")
@api_route
async def handler(univer: Univer):
    return await univer.get_attestation()


@routes.get("/api/schedule")
@api_route
async def handler(univer: Univer):
    return await univer.get_schedule()


@routes.get("/api/exams")
@api_route
async def handler(univer: Univer):
    return await univer.get_exams()


@routes.get("/api/transcript")
@api_route
async def handler(univer: Univer):
    return await univer.get_transcript()


@routes.get("/api/version")
async def handler(request: web.Request):
    return web.json_response(VERSION, headers=get_headers(request))


public = __dirname.parent / "client" / "dist"


@web.middleware
async def error_middleware(request: web.Request, handler):
    headers = get_headers(request)
    print(f"{request.method} {request.path}")
    if request.path == "/":
        return web.FileResponse(
            public / "index.html",
        )

    try:
        response = await handler(request)
        if response.status != 404:
            return response
    except TimeoutError:
        return web.Response(status=408, headers=headers)
    except InvalidCredential:
        return web.Response(status=403, headers=headers)
    except AuthorisationError:
        return web.Response(status=503, headers=headers)
    except web.HTTPException:
        return web.FileResponse(public / "index.html")
    except Exception as e:
        print(type(e), e)
        return web.Response(status=500, headers=headers)


routes.static("/", public, show_index=True)


def run(port=7435):
    app = web.Application(middlewares=[error_middleware])
    app.add_routes(routes)
    web.run_app(app, port=port)
