"""Injekcije, kodiranje izlaza, CSRF i validacija ulaza: Z-07, Z-08, Z-09, Z-21."""
import re

from markupsafe import escape

from conftest import PortalClient

# Z-07 -----------------------------------------------------------------------


def test_pretraga_nalazi_svoje_projekte(login_as):
    body = login_as("klijent1").get("/projekti/pretraga?q=jedan").get_data(as_text=True)
    assert "Projekt jedan" in body


def test_sql_injection_ne_zaobilazi_filtar_vlasnistva(login_as):
    resp = login_as("klijent1").get("/projekti/pretraga", query_string={"q": "') OR 1=1 --"})
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert "Projekt dva" not in body and "Projekt tri" not in body


def test_sql_injection_union_ne_cita_korisnike(login_as):
    q = "x') UNION SELECT id, username, password_hash FROM users --"
    resp = login_as("klijent1").get("/projekti/pretraga", query_string={"q": q})
    assert resp.status_code == 200
    body = resp.get_data(as_text=True)
    assert "scrypt:" not in body and ">admin1<" not in body and ">klijent2<" not in body


def test_apostrof_u_pretrazi_ne_rusi_upit(login_as):
    resp = login_as("klijent1").get("/projekti/pretraga", query_string={"q": "O'Reilly"})
    assert resp.status_code == 200


def test_pretraga_ne_vraca_tudje_projekte(login_as):
    body = login_as("klijent1").get("/projekti/pretraga?q=Projekt").get_data(as_text=True)
    assert "Projekt jedan" in body and "Projekt dva" not in body


# Z-08 -----------------------------------------------------------------------

XSS = '<script>alert("xss")</script>'


def test_upit_pretrage_je_escapiran(login_as):
    body = login_as("klijent1").get("/projekti/pretraga", query_string={"q": XSS}).get_data(
        as_text=True)
    assert XSS not in body
    assert str(escape(XSS)) in body


def test_opis_projekta_je_escapiran(login_as, data):
    pid = data["projects"]["p1"]
    v = login_as("voditelj")
    resp = v.form_post(f"/projekti/{pid}/uredi", data={
        "name": "Projekt jedan", "description": f"Opis {XSS}",
        "client_id": data["users"]["klijent1"], "manager_id": data["users"]["voditelj"]})
    assert resp.status_code == 302
    body = login_as("klijent1").get(f"/projekti/{pid}").get_data(as_text=True)
    assert XSS not in body
    assert str(escape(XSS)) in body


def test_predlosci_nemaju_safe_ni_inline_javascript():
    from pathlib import Path
    templates = Path(__file__).resolve().parents[1] / "app" / "templates"
    for tpl in templates.glob("*.html"):
        text = tpl.read_text(encoding="utf-8")
        assert "|safe" not in text.replace(" ", ""), f"{tpl.name}: |safe"
        assert "<script" not in text.lower(), f"{tpl.name}: inline JavaScript"
        assert not re.search(r"<[^>]+\son\w+\s*=", text, re.I), f"{tpl.name}: on* atribut"


# Z-09 -----------------------------------------------------------------------

def test_csrf_zastita_ukljucena(app):
    assert app.config.get("WTF_CSRF_ENABLED", True) is True
    assert "csrf" in app.extensions


def test_forme_imaju_csrf_token(login_as, data):
    c = login_as("voditelj")
    assert c.csrf(f"/projekti/{data['projects']['p1']}/uredi")
    assert PortalClient(c.app).csrf("/prijava")


def test_post_bez_tokena_se_odbija(login_as, data):
    pid = data["projects"]["p1"]
    c = login_as("voditelj")
    resp = c.post(f"/projekti/{pid}/uredi", data={
        "name": "CSRF", "description": "", "client_id": data["users"]["klijent1"],
        "manager_id": data["users"]["voditelj"]},
        headers={"Origin": "https://napadac.example"})
    assert resp.status_code == 400
    assert "CSRF" not in c.get(f"/projekti/{pid}").get_data(as_text=True)


def test_prijava_bez_tokena_se_odbija(app, data):
    c = PortalClient(app)
    resp = c.post("/prijava", data={"username": "klijent1", "password": "Klijent1-lozinka-test"})
    assert resp.status_code == 400


def test_odjava_bez_tokena_se_odbija(login_as):
    c = login_as("klijent1")
    assert c.post("/odjava").status_code == 400
    assert c.get("/projekti").status_code == 200


# Z-21 -----------------------------------------------------------------------

def test_predug_upit_pretrage_se_odbija(login_as):
    assert login_as("klijent1").get("/projekti/pretraga", query_string={"q": "a" * 101}) \
        .status_code == 400


def test_prazan_upit_pretrage_se_odbija(login_as):
    assert login_as("klijent1").get("/projekti/pretraga?q=").status_code == 400


def test_predug_naziv_projekta_se_odbija(login_as, data):
    c = login_as("voditelj")
    resp = c.form_post("/projekti/novi", data={
        "name": "x" * 201, "description": "", "client_id": data["users"]["klijent1"],
        "manager_id": data["users"]["voditelj"]})
    assert resp.status_code == 400


def test_id_mora_biti_cijeli_broj(login_as):
    assert login_as("klijent1").get("/projekti/abc").status_code == 404


def test_neispravno_korisnicko_ime_se_odbija(login_as):
    c = login_as("admin1")
    resp = c.form_post("/admin/korisnici/novi", data={
        "username": "ime s razmakom<", "password": "Dobra-lozinka-za-test", "role": "klijent"})
    assert resp.status_code == 400
