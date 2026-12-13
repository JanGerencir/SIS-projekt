"""Sigurnosni događaji i zaštita logova: Z-16, Z-17."""
from pathlib import Path

from conftest import PASSWORDS, PortalClient, security_events

REQUIRED = {"ts", "event", "outcome", "user", "ip", "path"}


def test_neuspjela_i_uspjesna_prijava_se_biljeze(app, data):
    c = PortalClient(app, ip="192.0.2.7")
    c.login("klijent1", "kriva-lozinka-123")
    c.login("klijent1")
    events = security_events(app)
    failed = next(e for e in events if e["event"] == "login_failed")
    success = next(e for e in events if e["event"] == "login_success")
    assert REQUIRED <= failed.keys() and REQUIRED <= success.keys()
    assert failed["ip"] == "192.0.2.7" and failed["outcome"] == "failure"
    assert success["user"] == "klijent1" and success["ts"].endswith("+00:00")


def test_ip_adresa_iz_zaglavlja_nginxa(app, data):
    c = PortalClient(app, ip="172.18.0.5")                  # adresa nginxa
    c.post("/prijava", data={"csrf_token": c.csrf("/prijava"), "username": "x",
                             "password": "kriva-lozinka-123"},
           headers={"X-Forwarded-For": "192.0.2.44"})
    assert security_events(app)[-1]["ip"] == "192.0.2.44"


def test_odjava_se_biljezi(app, login_as):
    c = login_as("klijent1")
    c.form_post("/projekti", "/odjava")
    assert security_events(app)[-1]["event"] == "logout"


def test_lozinke_i_kolacici_nisu_u_logu(app, data):
    c = PortalClient(app)
    c.login("klijent1", "Pogresna-lozinka-tajna")
    c.login("klijent1")
    text = (Path(app.config["LOG_DIR"]) / "security.log").read_text(encoding="utf-8")
    assert "Pogresna-lozinka-tajna" not in text
    assert PASSWORDS["klijent1"] not in text
    cookie = c.client.get_cookie("session", domain="localhost").value
    assert cookie not in text


def test_novi_red_u_unosu_ne_krivotvori_zapis(app, data):
    c = PortalClient(app)
    c.login('x\n{"event": "login_success"}', "kriva-lozinka-123")
    lines = (Path(app.config["LOG_DIR"]) / "security.log").read_text().splitlines()
    assert len(lines) == 1
    assert security_events(app)[0]["event"] == "login_failed"
