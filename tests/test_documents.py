"""Upload i preuzimanje dokumenata: Z-11."""
import os
import re
from io import BytesIO

import pytest

from app import db
from app.models import Document
from conftest import PDF, security_events


def _upload(client, project_id, content, filename, mimetype):
    return client.form_post(
        f"/projekti/{project_id}", f"/projekti/{project_id}/dokumenti",
        data={"file": (BytesIO(content), filename, mimetype)},
        content_type="multipart/form-data")


def _documents(app):
    with app.app_context():
        return db.session.scalars(db.select(Document)).all()


def test_ispravan_pdf_se_sprema_pod_uuid_imenom_izvan_web_roota(app, login_as, data):
    c = login_as("klijent1")
    resp = _upload(c, data["projects"]["p1"], PDF, "Moj ugovor.pdf", "application/pdf")
    assert resp.status_code == 302
    [doc] = _documents(app)
    assert re.fullmatch(r"[0-9a-f]{32}\.pdf", doc.stored_name)
    assert doc.original_name == "Moj_ugovor.pdf"
    assert os.path.isfile(os.path.join(app.config["UPLOAD_DIR"], doc.stored_name))
    assert not os.path.exists(os.path.join(app.static_folder, "uploads", doc.stored_name))


@pytest.mark.parametrize("content,filename,mimetype", [
    (b"<html><script>alert(1)</script></html>", "stranica.html", "text/html"),
    (b"<svg onload=alert(1)>", "slika.svg", "image/svg+xml"),
    (b"<html>nije pdf</html>", "lazni.pdf", "application/pdf"),         # bez potpisa %PDF-
    (PDF, "ugovor.pdf", "text/html"),                                    # krivi MIME tip
    (PDF, "ugovor.html", "application/pdf"),                             # kriva ekstenzija
])
def test_nedopustena_datoteka_se_odbija(app, login_as, data, content, filename, mimetype):
    c = login_as("klijent1")
    resp = _upload(c, data["projects"]["p1"], content, filename, mimetype)
    assert resp.status_code == 400
    assert _documents(app) == []
    assert any(e["event"] == "upload_rejected" for e in security_events(app))


def test_path_traversal_u_imenu_ne_odreduje_putanju(app, login_as, data, tmp_path):
    c = login_as("klijent1")
    _upload(c, data["projects"]["p1"], PDF, "../../../../tmp/podmetnuto.pdf", "application/pdf")
    for doc in _documents(app):
        assert "/" not in doc.stored_name and ".." not in doc.stored_name
        assert "/" not in doc.original_name
    assert not os.path.exists("/tmp/podmetnuto.pdf")


def test_prevelika_datoteka_se_odbija(app, login_as, data):
    c = login_as("klijent1")
    big = PDF + b"0" * (5 * 1024 * 1024)
    resp = _upload(c, data["projects"]["p1"], big, "velik.pdf", "application/pdf")
    assert resp.status_code == 413
    assert _documents(app) == []


def test_preuzimanje_kao_privitak_s_tipom_pdf(app, login_as, data):
    c = login_as("klijent1")
    _upload(c, data["projects"]["p1"], PDF, "ugovor.pdf", "application/pdf")
    [doc] = _documents(app)
    resp = c.get(f"/dokumenti/{doc.id}")
    assert resp.status_code == 200
    assert resp.headers["Content-Type"] == "application/pdf"
    assert resp.headers["Content-Disposition"].startswith("attachment")
    assert resp.data == PDF
    events = [e["event"] for e in security_events(app)]
    assert "upload" in events and "download" in events


def test_brisanje_dokumenta_voditelj(app, login_as, data):
    k = login_as("klijent1")
    _upload(k, data["projects"]["p1"], PDF, "ugovor.pdf", "application/pdf")
    [doc] = _documents(app)
    pid = data["projects"]["p1"]
    assert k.form_post(f"/projekti/{pid}", f"/dokumenti/{doc.id}/obrisi").status_code == 403
    v = login_as("voditelj")
    assert v.form_post(f"/projekti/{pid}", f"/dokumenti/{doc.id}/obrisi").status_code == 302
    assert _documents(app) == []
    assert not os.path.exists(os.path.join(app.config["UPLOAD_DIR"], doc.stored_name))
    assert "document_deleted" in [e["event"] for e in security_events(app)]
