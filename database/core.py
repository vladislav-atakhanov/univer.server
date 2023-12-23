import sqlite3
from pathlib import Path

__dirname = Path(__file__).parent


def connect(database: str | Path):
    global db
    global cursor
    if isinstance(database, str):
        database = __dirname / database
    db = sqlite3.connect(database)
    cursor = db.cursor()
    with open(__dirname / "init.sql", "r", encoding="utf-8") as f:
        init_sql = f.read()
    cursor.executescript(init_sql)
    return cursor


def sql(script: str, *parameters):
    cursor.execute(script, parameters)
    db.commit()
    return cursor


def fetchone(script, *parameters) -> tuple | None:
    cursor.execute(script, parameters)
    return cursor.fetchone()
