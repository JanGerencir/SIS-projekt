"""Tajne, greške i pokretanje: Z-06, Z-14, Z-19."""
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


# Z-06 -----------------------------------------------------------------------

def test_secret_key_dolazi_iz_okruzenja(monkeypatch, dirs):
    from app import create_app
    key = "ab" * 32
    monkeypatch.setenv("SECRET_KEY", key)
    app = create_app(dirs)
    assert app.config["SECRET_KEY"] == key


def test_bez_secret_key_aplikacija_se_ne_pokrece(monkeypatch, dirs):
    from app import create_app
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(KeyError):
        create_app(dirs)


def test_lozinka_baze_dolazi_iz_okruzenja(monkeypatch, dirs):
    from app import create_app
    monkeypatch.setenv("APP_DB_PASSWORD", "lozinka-iz-okruzenja-123")
    app = create_app(dirs)
    assert "lozinka-iz-okruzenja-123" in app.config["SQLALCHEMY_DATABASE_URI"]


def test_u_kodu_nema_tajni():
    pattern = re.compile(r"""(SECRET_KEY|PASSWORD)\s*=\s*["'][^"'$]{8,}["']""")
    for path in list((ROOT / "app").rglob("*.py")) + list((ROOT / "db").rglob("*.sh")):
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            assert not pattern.search(line), f"{path.relative_to(ROOT)}:{n}: {line.strip()}"


# Z-14 -----------------------------------------------------------------------

def test_debug_iskljucen(app):
    assert app.debug is False


def test_greska_500_bez_stack_tracea(app):
    app.config["PROPAGATE_EXCEPTIONS"] = False

    @app.get("/test-greska")
    def boom():
        raise RuntimeError("tajni detalj iz koda")

    resp = app.test_client().get("/test-greska", base_url="https://localhost")
    body = resp.get_data(as_text=True)
    assert resp.status_code == 500
    assert "Traceback" not in body and "tajni detalj" not in body


def test_pokretanje_gunicornom_bez_debug_nacina():
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    cmd = [line for line in dockerfile.splitlines() if line.startswith("CMD")]
    assert cmd and "gunicorn" in cmd[-1], f"CMD: {cmd}"
    for path in ROOT.glob("*.py"):
        assert "debug=True" not in path.read_text(encoding="utf-8"), path.name


# Z-19 -----------------------------------------------------------------------

def test_sve_ovisnosti_imaju_fiksnu_verziju_i_hash():
    for name in ("requirements.txt", "requirements-dev.txt"):
        text = (ROOT / name).read_text(encoding="utf-8")
        # zahtjev = redak paketa i njegovi nastavci (\), bez komentara
        reqs = re.split(r"\n(?=[A-Za-z])", re.sub(r"(?m)^\s*#.*\n?", "", text).strip())
        assert len(reqs) > 5, name
        for req in reqs:
            first = req.splitlines()[0].rstrip(" \\")
            assert re.fullmatch(r"[A-Za-z0-9_.\[\]-]+==[0-9][0-9A-Za-z.]*", first), first
            assert "--hash=sha256:" in req, f"{name}: {first} nema hash"


def test_osnovna_slika_s_fiksnom_oznakom():
    for path in (ROOT / "Dockerfile", ROOT / "monitor" / "Dockerfile"):
        base = [line for line in path.read_text().splitlines() if line.startswith("FROM")]
        assert base and re.fullmatch(r"FROM python:\d+\.\d+\.\d+-slim", base[0]), base


def test_kontejner_ne_radi_kao_root():
    dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
    users = [line for line in dockerfile.splitlines() if line.startswith("USER")]
    assert users and users[-1].split()[1] not in ("root", "0")
