CREATE TABLE IF NOT EXISTS User (
	username VARCHAR(255),
    univer VARCHAR(255),
	passwd VARCHAR(255) NOT NULL,
    univer_token VARCHAR(255) NOT NULL,
    session_id VARCHAR(255) NOT NULL,
    PRIMARY KEY (username, univer)
);

CREATE TABLE IF NOT EXISTS TokenBlacklist (
	token VARCHAR(255) PRIMARY KEY
);

CREATE TABLE IF NOT EXISTS Teacher (
	id VARCHAR(255) PRIMARY KEY,
    fullname VARCHAR(255),
    link VARCHAR(255)
);