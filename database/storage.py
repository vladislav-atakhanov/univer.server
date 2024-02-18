from univer.type import Storage, Translation
from .core import sql, fetchone


def TeacherId(key: str):
    return key[len("teacher-") :]


def Subject(key: str):
    return key[len("subject-") :]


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
            sql("INSERT INTO Teacher VALUES (?, ?, ?)", TeacherId(key), fullname, link)
        if key.startswith("subject-"):
            value: Translation = value
            if key in self:
                return
            sql(
                "INSERT INTO SubjectTranslation (ru, en, kk) VALUES (?, ?, ?)",
                value.ru,
                value.en,
                value.kk,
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

        return value is not None
