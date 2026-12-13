from functools import wraps

from flask import abort
from flask_login import current_user, login_required
from sqlalchemy import false

from . import db
from .models import Document, Project
from .security_log import security_event


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if current_user.role not in roles:
                security_event("access_denied", "denied", reason="uloga")
                abort(403)
            return view(*args, **kwargs)
        return login_required(wrapped)               # prvo prijava, zatim uloga
    return decorator


def visible_projects():
    stmt = db.select(Project)
    if current_user.role == "administrator":
        return stmt
    if current_user.role == "voditelj":
        return stmt.where(Project.manager_id == current_user.id)
    if current_user.role == "klijent":
        return stmt.where(Project.client_id == current_user.id)
    return stmt.where(false())                       # zadano odbijanje


def project_for_user(project_id):
    project = db.session.scalar(visible_projects().where(Project.id == project_id))
    if project is None:
        security_event("access_denied", "denied", object=f"project:{project_id}")
        abort(404)
    return project


def document_for_user(doc_id):
    visible_ids = visible_projects().with_only_columns(Project.id)
    doc = db.session.scalar(db.select(Document).where(
        Document.id == doc_id, Document.project_id.in_(visible_ids)))
    if doc is None:
        security_event("access_denied", "denied", object=f"document:{doc_id}")
        abort(404)
    return doc


def can_edit_project():
    return current_user.role in ("voditelj", "administrator")


def can_delete_project():
    return current_user.role == "administrator"
