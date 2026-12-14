"""Autentifikacija, lozinke i sesije: Z-01, Z-02, Z-03, Z-04, Z-05."""
from datetime import timedelta

import pytest

from app import db
from app.models import User
from app.passwords import hash_password, password_problem, verify_password
from conftest import PortalClient


# Z-01 -----------------------------------------------------------------------

def test_lozinka_se_hashira_scryptom_s_parametrima_owasp():
    h = hash_password("Neka-dobra-lozinka-1")
    assert h.startswith("scrypt:32768:8:3$"), h


def test_isti_password_daje_razlicit_hash_zbog_soli():
    prvi = hash_password("Neka-dobra-lozinka-1")
    drugi = hash_password("Neka-dobra-lozinka-1")
    assert prvi != drugi


def test_provjera_lozinke():
    h = hash_password("Neka-dobra-lozinka-1")
    assert verify_password(h, "Neka-dobra-lozinka-1")
    assert not verify_password(h, "Neka-dobra-lozinka-2")


def test_lozinke_u_bazi_su_scrypt(app, data):
    with app.app_context():
        hashes = db.session.scalars(db.select(User.password_hash)).all()
    assert hashes and all(h.startswith("scrypt:") for h in hashes)


# Z-02 -----------------------------------------------------------------------

@pytest.mark.parametrize("password", ["kratka", "a" * 11, "x" * 129])
def test_lozinka_krive_duljine_se_odbija(password):
    assert password_problem(password)


@pytest.mark.parametrize("password", ["password1234", "Qwertyuiop123", "TechNova2024!"])
def test_cesta_lozinka_se_odbija(password):
    assert password_problem(password)


def test_dobra_lozinka_se_prihvaca():
    assert password_problem("Konj-baterija-spajalica") is None


def test_seed_ne_stvara_administratora(app, monkeypatch):
    for name in ("VODITELJ", "KLIJENT1", "KLIJENT2"):
        monkeypatch.setenv(f"SEED_{name}_PASSWORD", f"Seed-lozinka-{name.lower()}-x")
    result = app.test_cli_runner().invoke(args=["seed"])
    assert result.exit_code == 0, result.output
    with app.app_context():
        admins = db.session.scalars(db.select(User).where(User.role == "administrator")).all()
    assert admins == [], "seed ne smije stvarati zadani administratorski račun"


def test_create_admin_odbija_slabu_lozinku(app):
    result = app.test_cli_runner().invoke(
        args=["create-admin", "--username", "sef"], input="password1234\npassword1234\n")
    assert result.exit_code != 0
    with app.app_context():
        assert db.session.scalar(db.select(User).where(User.username == "sef")) is None


def test_create_admin_stvara_administratora(app):
    result = app.test_cli_runner().invoke(
        args=["create-admin", "--username", "sef"],
        input="Sef-portala-lozinka\nSef-portala-lozinka\n")
    assert result.exit_code == 0, result.output
    with app.app_context():
        user = db.session.scalar(db.select(User).where(User.username == "sef"))
    assert user.role == "administrator" and user.password_hash.startswith("scrypt:")


# Z-03 -----------------------------------------------------------------------

def test_blokada_nakon_5_neuspjelih_za_korisnicko_ime(app, data):
    for i in range(5):
        c = PortalClient(app, ip=f"203.0.113.{i + 1}")       # svaki put druga IP adresa
        assert c.login("klijent1", "kriva-lozinka-123").status_code == 401
    c = PortalClient(app, ip="203.0.113.99")
    resp = c.login("klijent1")                              # ispravna lozinka
    assert resp.status_code == 429


def test_blokada_nakon_5_neuspjelih_s_iste_ip_adrese(app, data):
    c = PortalClient(app, ip="203.0.113.50")
    for i in range(5):
        assert c.login(f"nepostojeci{i}", "kriva-lozinka-123").status_code == 401
    assert c.login("klijent2").status_code == 429


def test_cetiri_neuspjela_pokusaja_ne_blokiraju(app, data):
    c = PortalClient(app, ip="203.0.113.60")
    for _ in range(4):
        c.login("klijent1", "kriva-lozinka-123")
    assert c.login("klijent1").status_code == 302


# Z-04 -----------------------------------------------------------------------

def test_ista_poruka_za_nepostojeceg_korisnika_i_krivu_lozinku(app, data):
    a = PortalClient(app, ip="203.0.113.70").login("nepostoji", "kriva-lozinka-123")
    b = PortalClient(app, ip="203.0.113.71").login("klijent1", "kriva-lozinka-123")
    assert a.status_code == b.status_code == 401
    msg = "Neispravno korisničko ime ili lozinka."
    assert msg in a.get_data(as_text=True) and msg in b.get_data(as_text=True)


# Z-05 -----------------------------------------------------------------------

def test_kolacic_sesije_ima_zastavice(app, data):
    c = PortalClient(app)
    resp = c.login("klijent1")
    cookie = next(h for h in resp.headers.getlist("Set-Cookie") if h.startswith("session="))
    assert "Secure" in cookie
    assert "HttpOnly" in cookie
    assert "SameSite=Lax" in cookie


def test_sesija_istjece_nakon_30_minuta(app):
    assert app.config["PERMANENT_SESSION_LIFETIME"] == timedelta(minutes=30)


def test_nova_sesija_nakon_prijave(app, data):
    c = PortalClient(app)
    with c.client.session_transaction(base_url="https://localhost") as sess:
        sess["podmetnuto"] = "vrijednost-prije-prijave"
    c.login("klijent1")
    with c.client.session_transaction(base_url="https://localhost") as sess:
        assert "podmetnuto" not in sess


def test_odjava_ponistava_stari_kolacic(app, login_as):
    c = login_as("klijent1")
    stari = c.client.get_cookie("session", domain="localhost").value
    resp = c.form_post("/projekti", "/odjava")
    assert resp.status_code == 302
    napadac = PortalClient(app)
    napadac.client.set_cookie("session", stari, domain="localhost", secure=True)
    resp = napadac.get("/projekti")
    assert resp.status_code == 302 and "/prijava" in resp.headers["Location"]


def test_odjava_samo_postom(login_as):
    c = login_as("klijent1")
    assert c.get("/odjava").status_code == 405


def test_deaktiviran_korisnik_se_ne_moze_prijaviti(app, data):
    with app.app_context():
        user = db.session.get(User, data["users"]["klijent1"])
        user.is_active = False
        db.session.commit()
    assert PortalClient(app).login("klijent1").status_code == 401
