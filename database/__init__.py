from .core import fetchone, sql, connect
import logging, sys

logger = logging.getLogger(__name__)
handler = logging.StreamHandler(sys.stdout)
handler.setLevel(logging.DEBUG)
formatter = logging.Formatter("[%(asctime)s] %(name)s | %(levelname)s | %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)


def add_user(username, password, cookies):
    session_id = cookies["ASP.NET_SessionId"]
    token = cookies[".ASPXAUTH"]
    user = get_user(username)
    if user:
        logger.info(f"{username} - Update password")
        sql(
            "UPDATE User SET passwd=?, univer_token=?, session_id=? WHERE username=?",
            password,
            token,
            session_id,
            username,
        )
    else:
        logger.info(f"{username} - Log in")
        sql(
            "INSERT INTO User VALUES (?, ?, ?, ?)",
            username,
            password,
            token,
            session_id,
        )


def add_token_to_blacklist(token: str):
    sql("INSERT INTO TokenBlacklist VALUES (?)", token)
    logger.info(f"Token added to blacklist")


def get_user(username):
    user = fetchone("SELECT * FROM User WHERE username=?", username)
    if not user:
        return None
    _, password, token, session_id = user
    cookies = {"ASP.NET_SessionId": session_id, ".ASPXAUTH": token}
    return username, password, cookies


def delete_token_from_blacklist(token: str):
    try:
        sql("DELETE FROM TokenBlacklist WHERE token=?", token)
        logger.info(f"Token deleted from blacklist")
    except:
        pass


def is_token_in_blacklist(token: str):
    return not not fetchone("SELECT * FROM TokenBlacklist WHERE token=?", token)


def update_univer_cookies(username, cookies):
    session_id = cookies["ASP.NET_SessionId"]
    token = cookies[".ASPXAUTH"]
    sql(
        "UPDATE User SET univer_token=?, session_id=? WHERE username=?",
        token,
        session_id,
        username,
    )
    logger.info(f"{username} - Update token")
