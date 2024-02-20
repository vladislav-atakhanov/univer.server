CREATE TABLE IF NOT EXISTS Teacher (
    id VARCHAR(255) PRIMARY KEY,
    fullname VARCHAR(255),
    link VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS SubjectTranslation (
    id INTEGER PRIMARY KEY,
    ru VARCHAR(255),
    en VARCHAR(255),
    kk VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS User (
    username VARCHAR(255),
    univer VARCHAR(255),
    last_visit datetime,
    PRIMARY KEY(username, univer)
);