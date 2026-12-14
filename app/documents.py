import os
import uuid

from flask import (Blueprint, abort, current_app, flash, redirect, send_from_directory,
                   url_for)
from flask_login import current_user, login_required
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired
from werkzeug.utils import secure_filename

from . import db
from .access import document_for_user, project_for_user, role_required
from .models import Document
from .security_log import security_event

bp = Blueprint("documents", __name__)


class UploadForm(FlaskForm):
    file = FileField("PDF ugovor (najviše 5 MB)", validators=[FileRequired()])


def upload_dir():
    """Volumen uploads, izvan web roota: datoteke se preuzimaju samo kroz aplikaciju (Z-11)."""
    return current_app.config["UPLOAD_DIR"]


def remove_stored_file(doc):
    path = os.path.join(upload_dir(), doc.stored_name)
    if os.path.isfile(path):
        os.remove(path)


def save_pdf(file, project):
    """Prihvaća samo PDF: ekstenzija .pdf, MIME application/pdf i potpis %PDF- (Z-11)."""
    head = file.stream.read(5)
    file.stream.seek(0)
    if not (file.filename and file.filename.lower().endswith(".pdf")
            and file.mimetype == "application/pdf" and head == b"%PDF-"):
        security_event("upload_rejected", "denied", filename=(file.filename or "")[:100],
                       project=project.id)
        abort(400)
    stored_name = f"{uuid.uuid4().hex}.pdf"          # ime na disku bira poslužitelj
    path = os.path.join(upload_dir(), stored_name)
    file.save(path)
    doc = Document(project_id=project.id, stored_name=stored_name,
                   original_name=secure_filename(file.filename)[:200] or "dokument.pdf",
                   size=os.path.getsize(path), uploaded_by=current_user.id)
    db.session.add(doc)
    db.session.commit()
    security_event("upload", "success", document=doc.id, project=project.id)
    return doc


@bp.post("/projekti/<int:project_id>/dokumenti")
@login_required
def upload(project_id):
    project = project_for_user(project_id)           # klijent: svoji, voditelj: dodijeljeni
    form = UploadForm()
    if not form.validate_on_submit():
        abort(400)
    save_pdf(form.file.data, project)
    flash("Dokument je učitan.")
    return redirect(url_for("projects.detail", project_id=project.id))


@bp.get("/dokumenti/<int:doc_id>")
@login_required
def download(doc_id):
    # NAMJERNA GREŠKA 6 (v1): dokument se dohvaća izravno po ID-u, bez provjere vlasništva
    doc = db.get_or_404(Document, doc_id)
    security_event("download", "success", document=doc.id)
    return send_from_directory(upload_dir(), doc.stored_name, as_attachment=True,
                               download_name=doc.original_name, mimetype="application/pdf")


@bp.post("/dokumenti/<int:doc_id>/obrisi")
@role_required("voditelj", "administrator")
def delete(doc_id):
    doc = document_for_user(doc_id)
    project_id = doc.project_id
    remove_stored_file(doc)
    db.session.delete(doc)
    db.session.commit()
    security_event("document_deleted", "success", document=doc_id, project=project_id)
    flash("Dokument je obrisan.")
    return redirect(url_for("projects.detail", project_id=project_id))
