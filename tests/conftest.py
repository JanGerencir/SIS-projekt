import os
import re
import secrets
from pathlib import Path

import pytest
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parents[1]
TEST_DATABASE_URL = os.environ.get(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://portal_test:portal_test@localhost:5432/portal_test")

# Tajne za testove dolaze iz okruženja kao u produkciji, ali s testnim vrijednostima.
os.environ.setdefault("SECRET_KEY", secrets.token_hex(32))
os.environ.setdefault("APP_DB_PASSWORD", "testna-lozinka-baze")

PASSWORDS = {
    "admin1": "Admin-lozinka-test-1",
    "voditelj": "Voditelj-lozinka-test",
    "voditelj2": "Voditelj2-lozinka-test",
    "klijent1": "Klijent1-lozinka-test",
    "klijent2": "Klijent2-lozinka-test",
}
ROLES = {"admin1": "administrator", "voditelj": "voditelj", "voditelj2": "voditelj",
         "klijent1": "klijent", "klijent2": "klijent"}
CSRF_RE = re.compile(r'name="csrf_token" type="hidden" value="([^"]+)"')
PDF = b"%PDF-1.4\n% testni ugovor\n1 0 obj <<>> endobj\ntrailer <<>>\n%%EOF\n"


@pytest.fixture(scope="session")
def engine():
    eng = create_engine(TEST_DATABASE_URL)
    schema = (ROOT / "db" / "init" / "01-schema.sql").read_text(encoding="utf-8")
    with eng.begin() as conn:
        conn.execute(text("DROP TABLE IF EXISTS documents, projects, login_attempts, users CASCADE"))
        conn.exec_driver_sql(schema)
    yield eng
    eng.dispose()


@pytest.fixture(scope="session")
def password_hashes():
    from app.passwords import hash_password
    return {name: hash_password(pw) for name, pw in PASSWORDS.items()}


@pytest.fixture()
def dirs(tmp_path):
    upload_dir = tmp_path / "uploads"
    log_dir = tmp_path / "logs"
    upload_dir.mkdir()
    log_dir.mkdir()
    return {"UPLOAD_DIR": str(upload_dir), "LOG_DIR": str(log_dir)}


@pytest.fixture()
def app(engine, dirs):
    from app import create_app
    application = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": TEST_DATABASE_URL,
        **dirs,
    })
    with engine.begin() as conn:
        conn.execute(text(
            "TRUNCATE documents, projects, login_attempts, users RESTART IDENTITY CASCADE"))
    yield application
    from app import db
    with application.app_context():
        db.session.remove()
        db.engine.dispose()


@pytest.fixture()
def data(app, password_hashes):
    """Korisnici svih uloga i projekti:
    p1: klijent1 / voditelj, p2: klijent2 / voditelj2, p3: klijent2 / voditelj."""
    from app import db
    from app.models import Project, User
    with app.app_context():
        users = {}
        for name in PASSWORDS:
            users[name] = User(username=name, role=ROLES[name],
                               password_hash=password_hashes[name])
            db.session.add(users[name])
        db.session.flush()
        projects = {
            "p1": Project(name="Projekt jedan", description="Opis jedan",
                          client_id=users["klijent1"].id, manager_id=users["voditelj"].id),
            "p2": Project(name="Projekt dva", description="Opis dva",
                          client_id=users["klijent2"].id, manager_id=users["voditelj2"].id),
            "p3": Project(name="Projekt tri", description="Opis tri",
                          client_id=users["klijent2"].id, manager_id=users["voditelj"].id),
        }
        db.session.add_all(projects.values())
        db.session.commit()
        return {"users": {k: v.id for k, v in users.items()},
                "projects": {k: v.id for k, v in projects.items()}}


class PortalClient:
    """Testni klijent preko HTTPS-a (kolačić ima zastavicu Secure)."""

    def __init__(self, app, ip="198.51.100.10"):
        self.app = app
        self.client = app.test_client()
        self.environ = {"REMOTE_ADDR": ip}

    def get(self, path, **kw):
        return self.client.get(path, base_url="https://localhost",
                               environ_base=self.environ, **kw)

    def post(self, path, **kw):
        # Referer s istog izvora kao preglednik (Flask-WTF ga uz HTTPS provjerava)
        headers = {"Referer": "https://localhost/", **kw.pop("headers", {})}
        return self.client.post(path, base_url="https://localhost",
                                environ_base=self.environ, headers=headers, **kw)

    def csrf(self, path):
        match = CSRF_RE.search(self.get(path).get_data(as_text=True))
        return match.group(1) if match else ""

    def form_post(self, form_path, post_path=None, data=None, **kw):
        payload = {"csrf_token": self.csrf(form_path), **(data or {})}
        return self.post(post_path or form_path, data=payload, **kw)

    def login(self, username, password=None):
        return self.form_post("/prijava", data={
            "username": username, "password": password or PASSWORDS[username]})


@pytest.fixture()
def client(app):
    return PortalClient(app)


@pytest.fixture()
def login_as(app, data):
    def _login(username, ip="198.51.100.10"):
        c = PortalClient(app, ip=ip)
        resp = c.login(username)
        assert resp.status_code == 302, f"prijava {username} nije uspjela: {resp.status_code}"
        return c
    return _login


def security_events(app):
    path = Path(app.config["LOG_DIR"]) / "security.log"
    if not path.exists():
        return []
    import json
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
