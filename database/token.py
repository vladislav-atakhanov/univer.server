from .logger import create_logger
from .core import fetchone, sql

logger = create_logger(__name__)


def add_token_to_blacklist(token: str):
    sql("INSERT INTO TokenBlacklist VALUES (?)", token)
    logger.info(f"Token added to blacklist")


def delete_token_from_blacklist(token: str):
    try:
        sql("DELETE FROM TokenBlacklist WHERE token=?", token)
        logger.info(f"Token deleted from blacklist")
    except:
        pass


def is_token_in_blacklist(token: str):
    return not not fetchone("SELECT * FROM TokenBlacklist WHERE token=?", token)
