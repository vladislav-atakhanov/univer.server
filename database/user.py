from dataclasses import dataclass
from .logger import create_logger
from .core import fetchone, sql

logger = create_logger(__name__)


@dataclass
class User:
    username: str
    password: str
    cookies: dict[str, str]
    univer: str


def get_user_by_username(username: str):
    user = fetchone("SELECT * FROM User WHERE username=?", username)
    if not user:
        return None
    _, univer, password, token, session_id = user
    cookies = {"ASP.NET_SessionId": session_id, ".ASPXAUTH": token}
    return User(username, password, cookies, univer)


def _parse_cookies(cookies: dict[str, str]):
    return cookies["ASP.NET_SessionId"], cookies[".ASPXAUTH"]


def _update_user(user: User):
    session_id, token = _parse_cookies(user.cookies)
    logger.info(f"{user.username} - Update")
    sql(
        "UPDATE User SET passwd=?, univer_token=?, session_id=? WHERE username=?",
        user.password,
        token,
        session_id,
        user.username,
    )


def _insert_user(user: User):
    session_id, token = _parse_cookies(user.cookies)
    logger.info(f"{user.username} - Log in")
    sql(
        "INSERT INTO User VALUES (?, ?, ?, ?, ?)",
        user.username,
        user.univer,
        user.password,
        token,
        session_id,
    )


def add_user(user: User):
    db_user = get_user_by_username(user.username)
    action = _update_user if db_user else _insert_user
    action(user)
