from dataclasses import dataclass
from .logger import create_logger
from .core import fetchone, sql
from datetime import datetime, timezone

logger = create_logger(__name__)


def get_now():
    return int(datetime.now(timezone.utc).timestamp())


@dataclass
class User:
    username: str
    cookies: dict[str, str]


def get_user(username: str):
    if username is None:
        return None
    user = fetchone("SELECT * FROM User WHERE username=?", username)
    if not user:
        return None
    _, token, session_id, *_ = user
    cookies = {"ASP.NET_SessionId": session_id, ".ASPXAUTH": token}
    return User(username, cookies)


def _parse_cookies(cookies: dict[str, str]):
    return cookies["ASP.NET_SessionId"], cookies[".ASPXAUTH"]


def update_user(user: User):
    session_id, token = _parse_cookies(user.cookies)
    logger.info(f"{user.username} - Update")
    sql(
        "UPDATE User SET token=?, session_id=?, updated_at=? WHERE username=?",
        token,
        session_id,
        get_now(),
        user.username,
    )


def _insert_user(user: User):
    session_id, token = _parse_cookies(user.cookies)
    sql(
        "INSERT INTO User (username, token, session_id, updated_at) VALUES (?, ?, ?, ?)",
        user.username,
        token,
        session_id,
        get_now(),
    )


def add_user(user: User):
    db_user = get_user(user.username)
    action = update_user if db_user else _insert_user
    action(user)
    return user.username
