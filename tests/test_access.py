"""Kontrola pristupa: Z-10 (uloge, vlasništvo, zadano odbijanje)."""
import re

import pytest

from app import db
from app.models import Document
from conftest import PDF, PortalClient, security_events

PUBLIC_ENDPOINTS = {"auth.login", "static"}


def _concrete_url(rule):
    url = rule.rule
    for arg in rule.arguments:
        url = re.sub(rf"<(?:[^:<>]+:)?{arg}>", "1", url)
    return url


def test_nijedna_ruta_osim_prijave_nije_dostupna_bez_prijave(app, data):
    """Prolazi kroz sve rute aplikacije (app.url_map) i svim metodama.
    CSRF je ovdje isključen da odgovor 400 zbog tokena ne sakrije izostanak provjere prijave."""
    app.config["WTF_CSRF_ENABLED"] = False
    client = PortalClient(app)
    checked = 0
    for rule in app.url_map.iter_rules():
        if rule.endpoint in PUBLIC_ENDPOINTS:
            continue
        url = _concrete_url(rule)
        for method in sorted(rule.methods - {"HEAD", "OPTIONS"}):
            resp = client.client.open(url, method=method, base_url="https://localhost",
                                      environ_base=client.environ)
            checked += 1
            assert resp.status_code == 302, f"{method} {url}: {resp.status_code}"
            assert "/prijava" in resp.headers["Location"], f"{method} {url}"
    assert checked >= 10


# vlasništvo --------------------------------------------------------------------

@pytest.mark.parametrize("user,project,expected", [
    ("klijent1", "p1", 200), ("klijent1", "p2", 404), ("klijent1", "p3", 404),
    ("voditelj", "p1", 200), ("voditelj", "p3", 200), ("voditelj", "p2", 404),
    ("admin1", "p2", 200),
])
def test_prikaz_projekta_po_vlasnistvu(login_as, data, user, project, expected):
    c = login_as(user)
    assert c.get(f"/projekti/{data['projects'][project]}").status_code == expected


def test_tudji_i_nepostojeci_projekt_daju_isti_odgovor(login_as, data):
    c = login_as("klijent1")
    assert c.get(f"/projekti/{data['projects']['p2']}").status_code == 404
    assert c.get("/projekti/999999").status_code == 404


def test_popis_projekata_samo_svoji(login_as):
    body = login_as("klijent1").get("/projekti").get_data(as_text=True)
    assert "Projekt jedan" in body
    assert "Projekt dva" not in body and "Projekt tri" not in body


def _add_document(app, data, project="p2", uploader="klijent2"):
    with app.app_context():
        stored = "a" * 32 + ".pdf"
        with open(f"{app.config['UPLOAD_DIR']}/{stored}", "wb") as f:
            f.write(PDF)
        doc = Document(project_id=data["projects"][project], original_name="ugovor.pdf",
                       stored_name=stored, size=len(PDF), uploaded_by=data["users"][uploader])
        db.session.add(doc)
        db.session.commit()
        return doc.id


def test_tudji_dokument_se_ne_moze_preuzeti(app, login_as, data):
    doc_id = _add_document(app, data)
    assert login_as("klijent1").get(f"/dokumenti/{doc_id}").status_code == 404
    assert login_as("voditelj").get(f"/dokumenti/{doc_id}").status_code == 404
    assert login_as("klijent2").get(f"/dokumenti/{doc_id}").status_code == 200


def test_odbijen_pristup_se_biljezi(app, login_as, data):
    login_as("klijent1").get(f"/projekti/{data['projects']['p2']}")
    events = [e for e in security_events(app) if e["event"] == "access_denied"]
    assert events and events[-1]["user"] == "klijent1"


def test_klijent_ne_moze_uploadati_u_tudji_projekt(login_as, data):
    c = login_as("klijent1")
    from io import BytesIO
    resp = c.form_post(f"/projekti/{data['projects']['p1']}",
                       f"/projekti/{data['projects']['p2']}/dokumenti",
                       data={"file": (BytesIO(PDF), "ugovor.pdf", "application/pdf")},
                       content_type="multipart/form-data")
    assert resp.status_code == 404


# uloge ------------------------------------------------------------------------------

@pytest.mark.parametrize("user", ["klijent1", "voditelj"])
def test_administracija_samo_za_administratora(login_as, user):
    c = login_as(user)
    assert c.get("/admin/korisnici").status_code == 403
    assert c.get("/admin/korisnici/novi").status_code == 403
    assert c.get("/admin/korisnici/1/uredi").status_code == 403


def test_klijent_ne_moze_izraditi_ni_urediti_projekt(login_as, data):
    c = login_as("klijent1")
    assert c.get("/projekti/novi").status_code == 403
    assert c.get(f"/projekti/{data['projects']['p1']}/uredi").status_code == 403


def test_voditelj_ureduje_samo_dodijeljene(login_as, data):
    c = login_as("voditelj")
    assert c.get(f"/projekti/{data['projects']['p1']}/uredi").status_code == 200
    assert c.get(f"/projekti/{data['projects']['p2']}/uredi").status_code == 404


def test_samo_administrator_brise_projekt(login_as, data):
    pid = data["projects"]["p1"]
    c = login_as("voditelj")
    assert c.form_post(f"/projekti/{pid}", f"/projekti/{pid}/obrisi").status_code == 403
    a = login_as("admin1")
    assert a.form_post(f"/projekti/{pid}", f"/projekti/{pid}/obrisi").status_code == 302
    assert a.get(f"/projekti/{pid}").status_code == 404


def test_promjena_uloge_ponistava_sesiju(app, login_as, data):
    k = login_as("klijent1")
    a = login_as("admin1")
    uid = data["users"]["klijent1"]
    resp = a.form_post(f"/admin/korisnici/{uid}/uredi",
                       data={"role": "voditelj", "is_active": "y"})
    assert resp.status_code == 302
    assert k.get("/projekti").status_code == 302
    events = [e["event"] for e in security_events(app)]
    assert "role_changed" in events and "user_updated" in events
