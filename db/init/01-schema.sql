-- Shema portala. Izvodi se kao administrator baze pri prvoj inicijalizaciji.

CREATE TABLE users (
    id            SERIAL PRIMARY KEY,
    username      VARCHAR(50)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role          VARCHAR(20)  NOT NULL CHECK (role IN ('klijent', 'voditelj', 'administrator')),
    session_token VARCHAR(64)  NOT NULL UNIQUE,
    is_active     BOOLEAN      NOT NULL DEFAULT TRUE,
    created_at    TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE projects (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(200) NOT NULL,
    description TEXT         NOT NULL DEFAULT '',
    client_id   INTEGER      NOT NULL REFERENCES users (id),
    manager_id  INTEGER      REFERENCES users (id),
    created_at  TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE documents (
    id            SERIAL PRIMARY KEY,
    project_id    INTEGER      NOT NULL REFERENCES projects (id) ON DELETE CASCADE,
    original_name VARCHAR(255) NOT NULL,
    stored_name   VARCHAR(255) NOT NULL,
    size          INTEGER      NOT NULL,
    uploaded_by   INTEGER      NOT NULL REFERENCES users (id),
    uploaded_at   TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE login_attempts (
    id         SERIAL PRIMARY KEY,
    username   VARCHAR(100) NOT NULL,
    ip         VARCHAR(64)  NOT NULL,
    success    BOOLEAN      NOT NULL,
    created_at TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE INDEX ix_login_attempts_username ON login_attempts (username, created_at);
CREATE INDEX ix_login_attempts_ip ON login_attempts (ip, created_at);
CREATE INDEX ix_projects_client ON projects (client_id);
CREATE INDEX ix_projects_manager ON projects (manager_id);
CREATE INDEX ix_documents_project ON documents (project_id);
