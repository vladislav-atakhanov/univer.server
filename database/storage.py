from univer.type import Storage
from .core import sql, fetchone


def TeacherId(key: str):
    return key[len("teacher-") :]


class SQLStorage(Storage):
    def __getitem__(self, key: str):
        if key.startswith("teacher-"):
            return fetchone(
                "SELECT fullname, link FROM Teacher WHERE id=?", TeacherId(key)
            )
        return None

    def __setitem__(self, key: str, value):
        if value is None:
            return
        if key.startswith("teacher-"):
            fullname, link = value
            sql("INSERT INTO Teacher VALUES (?, ?, ?)", TeacherId(key), fullname, link)

    def __contains__(self, key: str) -> bool:
        if key.startswith("teacher-"):
            teacher = fetchone("SELECT id FROM Teacher WHERE id=?", TeacherId(key))
            return teacher is not None
        return False
