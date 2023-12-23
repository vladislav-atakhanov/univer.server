from .core import sql
from .logger import create_logger
from .core import connect

from .token import (
    add_token_to_blacklist,
    delete_token_from_blacklist,
    is_token_in_blacklist,
)

from .user import add_user, get_user_by_username, User
from .storage import SQLStorage

logger = create_logger(__name__)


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
