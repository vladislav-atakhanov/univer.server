from dataclasses import dataclass
from .logger import create_logger
from .core import fetchone, sql
from datetime import datetime, timezone

logger = create_logger(__name__)


def get_now():
    return int(datetime.now(timezone.utc).timestamp())


@dataclass
class User:
    id: str | None
    cookies: dict[str, str]


def get_user(user_id: str):
    if user_id is None:
        return None
    user = fetchone("SELECT * FROM User WHERE id=?", user_id)
    if not user:
        return None
    _, token, session_id, *_ = user
    cookies = {"ASP.NET_SessionId": session_id, ".ASPXAUTH": token}
    return User(user_id, cookies)


def _parse_cookies(cookies: dict[str, str]):
    return cookies["ASP.NET_SessionId"], cookies[".ASPXAUTH"]


def update_user(user: User):
    session_id, token = _parse_cookies(user.cookies)
    logger.info(f"{user.id} - Update")
    sql(
        "UPDATE User SET token=?, session_id=?, updated_at=? WHERE id=?",
        token,
        session_id,
        get_now(),
        user.id,
    )


def _insert_user(user: User):
    session_id, token = _parse_cookies(user.cookies)
    if user.id is not None:
        sql(
            "INSERT INTO User (id, token, session_id, updated_at) VALUES (?, ?, ?, ?)",
            user.id,
            token,
            session_id,
            get_now(),
        )
        return
    cursor = sql(
        "INSERT INTO User (token, session_id, updated_at) VALUES (?, ?, ?)",
        token,
        session_id,
        get_now(),
    )
    user.id = cursor.lastrowid


def add_user(user: User):
    db_user = get_user(user.id)
    action = update_user if db_user else _insert_user
    action(user)
    return user.id
