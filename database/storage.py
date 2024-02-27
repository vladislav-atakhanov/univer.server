from univer.type import Storage, Translation
from .core import sql, fetchone


def TeacherId(key: str):
    return key[len("teacher-") :]


def Subject(key: str):
    return key[len("subject-") :]


def Username(key: str):
    return key[len("user-") :].lower()


class SQLStorage(Storage):
    def __getitem__(self, key: str):
        if key.startswith("teacher-"):
            return fetchone(
                "SELECT fullname, link FROM Teacher WHERE id=?", TeacherId(key)
            )
        if key.startswith("subject-"):
            subject = Subject(key)
            result = fetchone(
                "SELECT ru, en, kk FROM SubjectTranslation WHERE ru=? OR en=? OR kk=?",
                subject,
                subject,
                subject,
            )
            if result is None:
                return None
            return Translation(*result)

        return None

    def __setitem__(self, key: str, value):
        if value is None:
            return
        if key.startswith("teacher-"):
            fullname, link = value
            sql(
                "INSERT OR REPLACE INTO Teacher VALUES (?, ?, ?)",
                TeacherId(key),
                fullname,
                link,
            )

        if key.startswith("subject-"):
            value: Translation = value
            sql(
                "INSERT OR REPLACE INTO SubjectTranslation (ru, en, kk) VALUES (?, ?, ?)",
                value.ru,
                value.en,
                value.kk,
            )

        if key.startswith("user-"):
            univer, last_visit = value
            sql(
                "INSERT OR REPLACE INTO User (username, univer, last_visit) VALUES (?, ?, ?)",
                Username(key),
                univer.lower(),
                last_visit,
            )

    def __contains__(self, key: str) -> bool:
        value = None
        if key.startswith("teacher-"):
            value = fetchone("SELECT id FROM Teacher WHERE id=?", TeacherId(key))
        if key.startswith("subject-"):
            subject = Subject(key)
            value = fetchone(
                "SELECT ru, en, kk FROM SubjectTranslation WHERE ru=? OR en=? OR kk=?",
                subject,
                subject,
                subject,
            )
        if key.startswith("user-"):
            value = fetchone("SELECT * FROM User WHERE username=?", Username(key))

        return value is not None
