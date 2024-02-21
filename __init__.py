import asyncio
import os

from aiohttp import web
from univer import Univer, InvalidCredential, TimeoutError, ForbiddenException
from pathlib import Path

from .exceptions import BadRequest
from .database import connect
from .md import read_markdown, get_markdown_title, with_content
from .utils import get_headers, get_now, get_logger
from .routes import api_route, get_univer_from_request, auth, storage

VERSION = "Ps9Oynpy"

logger = get_logger(__name__, format="[%(asctime)s] %(levelname)s | %(message)s")

__dirname = Path(__file__).parent
DOCUMENTS = __dirname / "documents"

DATABASE_NAME = os.getenv("DATABASE_NAME", "univer")
connect(__dirname.parent / f"{DATABASE_NAME}.db")


routes = web.RouteTableDef()
routes.post("/auth/login")(auth.login)
routes.get("/auth/logout")(auth.logout)


@routes.get("/api/attestation")
@api_route
async def handler(univer: Univer):
    return await univer.get_attestation()


@routes.get("/api/umkd")
@api_route
async def handler(univer: Univer):
    return await univer.get_umkd()


@routes.get("/api/umkd/{subject}")
@api_route
async def handler(univer: Univer, request: web.Request):
    subject = request.match_info["subject"]
    files = await univer.get_umkd_files(subject)
    for file in files:
        file.url = f"/api/download{file.url}"
    return files


@routes.get("/api/download/{path:.*}")
async def handler(request: web.Request):
    path = "/" + request.match_info["path"]
    univer = get_univer_from_request(request)

    generator = univer.download_file(path)
    file_headers = await anext(generator)
    headers = get_headers(request)

    for key in "Content-Length", "Content-Type", "Content-Disposition":
        headers[key] = file_headers.get(key)

    response = web.StreamResponse(headers=headers)
    await response.prepare(request)
    async for chunk in generator:
        await response.write(chunk)
    return response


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


@routes.get("/api/secret")
async def handler(request: web.Request):
    return web.Response(status=400, headers=get_headers(request))


@routes.get("/faq")
async def handler(request: web.Request):
    language = request.query.get("lang") or "ru"
    faq_folder = DOCUMENTS / "faq" / language

    async def get_faq(path: Path):
        return {"id": path.name[:-3], "label": await get_markdown_title(path)}

    result = sorted(
        await asyncio.gather(
            *(
                get_faq(path)
                for path in faq_folder.iterdir()
                if path.name.endswith(".md")
            )
        ),
        key=lambda f: f["id"],
    )
    return web.json_response(result, headers=get_headers(request))


@routes.get("/faq/{path:.*}")
async def handler(request: web.Request):
    language = request.query.get("lang") or "ru"
    faq_folder = DOCUMENTS / "faq" / language
    filename = request.match_info["path"] + ".md"
    path = faq_folder / filename
    headers = get_headers(request)
    if not path.is_file():
        return web.Response(status=404, headers=headers)

    html = await read_markdown(path)

    return web.Response(
        status=200,
        body=await with_content(html),
        content_type="text/html",
        headers=headers,
    )


@routes.get("/api/privacy-policy")
async def handler(request: web.Request):
    language = request.query.get("lang") or "ru"
    path = DOCUMENTS / "privacy" / f"{language}.md"
    headers = get_headers(request)
    return web.json_response(await read_markdown(path), headers=headers)


def clear_cookies(request, headers):
    for key in request.cookies:
        headers.add(
            "Set-Cookie",
            f"{key}=null; Path=/; HttpOnly; Expires=Thu, 01 Jan 1970 00:00:00 GMT",
        )
    return headers


@web.middleware
async def error_middleware(request: web.Request, handler):
    headers = get_headers(request)
    try:
        response = await handler(request)
        if response.status != 404:
            return response
    except TimeoutError:
        return web.Response(status=408, headers=headers)
    except InvalidCredential:
        return web.Response(status=403, headers=headers)
    except BadRequest:
        return web.Response(status=400, headers=headers)
    except ForbiddenException:
        return web.Response(status=401, headers=clear_cookies(request, headers))
    except web.HTTPException:
        return web.Response(status=404)
    except Exception as e:
        logger.exception(e)
        return web.Response(status=500, headers=headers)


@web.middleware
async def logger_middleware(request: web.Request, handler):
    now = get_now()
    request_id = request.cookies.get("user_login", hex(now)[2:])
    univer_key = request.cookies.get("univer")
    if univer_key is not None:
        storage[f"user-{request_id}"] = univer_key, now

    logger.info(f"{request_id} - {request.method} {request.path}")
    response: web.Response = await handler(request)
    logger.info(f"{request_id} - {response.status}")
    return response


def run(port=7435):
    app = web.Application(middlewares=[logger_middleware, error_middleware])
    app.add_routes(routes)
    web.run_app(app, port=port)
