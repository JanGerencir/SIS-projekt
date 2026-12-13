from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from flask_wtf import FlaskForm
from sqlalchemy import text
from wtforms import SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, Length

from . import db
from .access import (can_delete_project, can_edit_project, project_for_user, role_required,
                     visible_projects)
from .documents import UploadForm, remove_stored_file
from .models import Project, User
from .security_log import security_event

bp = Blueprint("projects", __name__)

SEARCH_LIMIT = 50


class ProjectForm(FlaskForm):
    name = StringField("Naziv", validators=[DataRequired(), Length(max=200)])
    description = TextAreaField("Opis", validators=[Length(max=5000)])
    client_id = SelectField("Klijent", coerce=int, validators=[DataRequired()])
    manager_id = SelectField("Voditelj", coerce=int, validators=[DataRequired()])


def _project_form(obj=None):
    form = ProjectForm(obj=obj)
    clients = db.session.scalars(
        db.select(User).where(User.role == "klijent", User.is_active.is_(True))
        .order_by(User.username)).all()
    form.client_id.choices = [(u.id, u.username) for u in clients]
    if current_user.role == "administrator":
        managers = db.session.scalars(
            db.select(User).where(User.role == "voditelj", User.is_active.is_(True))
            .order_by(User.username)).all()
        form.manager_id.choices = [(u.id, u.username) for u in managers]
    else:                                            # voditelj je uvijek voditelj svog projekta
        form.manager_id.choices = [(current_user.id, current_user.username)]
    return form


@bp.get("/projekti")
@login_required
def index():
    projects = db.session.scalars(visible_projects().order_by(Project.id)).all()
    return render_template("projects.html", projects=projects)


@bp.get("/projekti/<int:project_id>")
@login_required
def detail(project_id):
    # NAMJERNA GREŠKA 6 (v1): projekt se dohvaća izravno po ID-u, bez provjere vlasništva
    project = db.get_or_404(Project, project_id)
    return render_template("project_detail.html", project=project, upload_form=UploadForm(),
                           can_edit=can_edit_project(), can_delete=can_delete_project())


@bp.route("/projekti/novi", methods=["GET", "POST"])
@role_required("voditelj", "administrator")
def create():
    form = _project_form()
    if request.method == "POST":
        if not form.validate_on_submit():
            return render_template("project_form.html", form=form, project=None), 400
        project = Project(name=form.name.data, description=form.description.data or "",
                          client_id=form.client_id.data, manager_id=form.manager_id.data)
        db.session.add(project)
        db.session.commit()
        flash("Projekt je izrađen.")
        return redirect(url_for("projects.detail", project_id=project.id))
    return render_template("project_form.html", form=form, project=None)


@bp.route("/projekti/<int:project_id>/uredi", methods=["GET", "POST"])
@role_required("voditelj", "administrator")
def edit(project_id):
    project = project_for_user(project_id)           # voditelj dobiva samo svoje projekte
    form = _project_form(obj=project)
    if request.method == "POST":
        if not form.validate_on_submit():
            return render_template("project_form.html", form=form, project=project), 400
        project.name = form.name.data
        project.description = form.description.data or ""
        project.client_id = form.client_id.data
        project.manager_id = form.manager_id.data
        db.session.commit()
        flash("Projekt je spremljen.")
        return redirect(url_for("projects.detail", project_id=project.id))
    return render_template("project_form.html", form=form, project=project)


@bp.post("/projekti/<int:project_id>/obrisi")
@role_required("administrator")
def delete(project_id):
    project = project_for_user(project_id)
    for doc in project.documents:
        remove_stored_file(doc)
    db.session.delete(project)
    db.session.commit()
    security_event("project_deleted", "success", project=project_id)
    flash("Projekt je obrisan.")
    return redirect(url_for("projects.index"))


@bp.get("/projekti/pretraga")
@login_required
def search():
    if "q" not in request.args:
        return render_template("search.html", q=None, projects=[])
    q = request.args.get("q", "").strip()
    if not 1 <= len(q) <= 100:
        abort(400)
    # NAMJERNA GREŠKA 1 (v1): korisnički unos spojen u SQL upit f-stringom
    visibility = {
        "administrator": "TRUE",
        "voditelj": f"manager_id = {int(current_user.id)}",
        "klijent": f"client_id = {int(current_user.id)}",
    }.get(current_user.role, "FALSE")
    sql = (f"SELECT id, name, description FROM projects "
           f"WHERE (name ILIKE '%{q}%' OR description ILIKE '%{q}%') AND {visibility} "
           f"ORDER BY id LIMIT {SEARCH_LIMIT}")
    projects = db.session.execute(text(sql)).all()
    return render_template("search.html", q=q, projects=projects)
