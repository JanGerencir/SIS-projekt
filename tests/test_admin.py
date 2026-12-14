"""Upravljanje korisnicima i projektima: Z-02, Z-10, Z-16, Z-21."""
from app import db
from app.models import Project, User
from conftest import PortalClient, security_events


def _user(app, username):
    with app.app_context():
        return db.session.scalar(db.select(User).where(User.username == username))


def test_administrator_stvara_korisnika(app, login_as):
    a = login_as("admin1")
    resp = a.form_post("/admin/korisnici/novi", data={
        "username": "novi.klijent", "password": "Dobra-lozinka-za-test", "role": "klijent"})
    assert resp.status_code == 302
    user = _user(app, "novi.klijent")
    assert user.role == "klijent" and user.password_hash.startswith("scrypt:")
    assert any(e["event"] == "user_created" and e["target"] == "novi.klijent"
               for e in security_events(app))
    assert PortalClient(app, ip="198.51.100.20").login(
        "novi.klijent", "Dobra-lozinka-za-test").status_code == 302


def test_nova_lozinka_mora_zadovoljiti_pravila(app, login_as):
    a = login_as("admin1")
    for password in ("kratka", "password1234"):
        resp = a.form_post("/admin/korisnici/novi", data={
            "username": "slab.korisnik", "password": password, "role": "klijent"})
        assert resp.status_code == 400
    assert _user(app, "slab.korisnik") is None


def test_korisnicko_ime_mora_biti_jedinstveno(login_as):
    a = login_as("admin1")
    resp = a.form_post("/admin/korisnici/novi", data={
        "username": "klijent1", "password": "Dobra-lozinka-za-test", "role": "klijent"})
    assert resp.status_code == 400


def test_nepoznata_uloga_se_odbija(app, login_as):
    a = login_as("admin1")
    resp = a.form_post("/admin/korisnici/novi", data={
        "username": "superkorisnik", "password": "Dobra-lozinka-za-test", "role": "root"})
    assert resp.status_code == 400
    assert _user(app, "superkorisnik") is None


def test_popis_i_forma_korisnika(login_as, data):
    a = login_as("admin1")
    assert "klijent2" in a.get("/admin/korisnici").get_data(as_text=True)
    assert a.get(f"/admin/korisnici/{data['users']['klijent2']}/uredi").status_code == 200
    assert a.get("/admin/korisnici/999999/uredi").status_code == 404


def test_administrator_ne_mijenja_vlastitu_ulogu(login_as, data):
    a = login_as("admin1")
    resp = a.form_post(f"/admin/korisnici/{data['users']['admin1']}/uredi",
                       data={"role": "klijent", "is_active": "y"})
    assert resp.status_code == 400


def test_deaktivacija_odjavljuje_i_blokira_korisnika(app, login_as, data):
    k = login_as("klijent2")
    a = login_as("admin1")
    resp = a.form_post(f"/admin/korisnici/{data['users']['klijent2']}/uredi",
                       data={"role": "klijent"})                 # is_active nije označen
    assert resp.status_code == 302
    assert k.get("/projekti").status_code == 302
    assert PortalClient(app, ip="198.51.100.21").login("klijent2").status_code == 401


def test_promjena_lozinke(app, login_as, data):
    k = login_as("klijent2")
    a = login_as("admin1")
    uid = data["users"]["klijent2"]
    assert a.form_post(f"/admin/korisnici/{uid}/uredi", data={
        "role": "klijent", "is_active": "y", "password": "kratka"}).status_code == 400
    assert a.form_post(f"/admin/korisnici/{uid}/uredi", data={
        "role": "klijent", "is_active": "y", "password": "Nova-lozinka-klijenta"}).status_code == 302
    assert k.get("/projekti").status_code == 302                  # stara sesija ne vrijedi
    assert PortalClient(app, ip="198.51.100.22").login(
        "klijent2", "Nova-lozinka-klijenta").status_code == 302
    events = [e for e in security_events(app) if e["event"] == "user_updated"]
    assert events[-1]["password_changed"] is True
    assert "Nova-lozinka-klijenta" not in str(security_events(app))


def test_voditelj_izraduje_projekt_samo_za_sebe(app, login_as, data):
    v = login_as("voditelj")
    resp = v.form_post("/projekti/novi", data={
        "name": "Novi projekt", "description": "Opis", "client_id": data["users"]["klijent1"],
        "manager_id": data["users"]["voditelj2"]})             # tuđi voditelj nije ponuđen
    assert resp.status_code == 400
    resp = v.form_post("/projekti/novi", data={
        "name": "Novi projekt", "description": "Opis", "client_id": data["users"]["klijent1"],
        "manager_id": data["users"]["voditelj"]})
    assert resp.status_code == 302
    with app.app_context():
        project = db.session.scalar(db.select(Project).where(Project.name == "Novi projekt"))
    assert project.manager_id == data["users"]["voditelj"]


def test_uredivanje_projekta(app, login_as, data):
    pid = data["projects"]["p1"]
    v = login_as("voditelj")
    assert v.form_post(f"/projekti/{pid}/uredi", data={
        "name": "", "client_id": data["users"]["klijent1"],
        "manager_id": data["users"]["voditelj"]}).status_code == 400
    assert v.form_post(f"/projekti/{pid}/uredi", data={
        "name": "Preimenovan", "description": "", "client_id": data["users"]["klijent1"],
        "manager_id": data["users"]["voditelj"]}).status_code == 302
    assert "Preimenovan" in v.get(f"/projekti/{pid}").get_data(as_text=True)


def test_stranica_pretrage_bez_upita(login_as):
    resp = login_as("klijent1").get("/projekti/pretraga")
    assert resp.status_code == 200 and "Pretraga projekata" in resp.get_data(as_text=True)


def test_pocetna_preusmjerava_na_projekte(login_as):
    resp = login_as("klijent1").get("/")
    assert resp.status_code == 302 and resp.headers["Location"].endswith("/projekti")
