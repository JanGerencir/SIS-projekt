from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user
from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, SelectField, StringField
from wtforms.validators import DataRequired, Length, Optional, Regexp

from . import db
from .access import role_required
from .models import ROLES, User, new_session_token
from .passwords import MAX_LENGTH, hash_password, password_problem
from .security_log import security_event

bp = Blueprint("admin", __name__, url_prefix="/admin")

USERNAME_RULE = Regexp(r"^[A-Za-z0-9._-]{3,50}$",
                       message="3–50 znakova: slova, brojke, točka, _ i -.")
ROLE_CHOICES = [(r, r) for r in ROLES]


class NewUserForm(FlaskForm):
    username = StringField("Korisničko ime", validators=[DataRequired(), USERNAME_RULE])
    password = PasswordField("Lozinka", validators=[DataRequired(), Length(max=MAX_LENGTH)])
    role = SelectField("Uloga", choices=ROLE_CHOICES, validators=[DataRequired()])


class EditUserForm(FlaskForm):
    role = SelectField("Uloga", choices=ROLE_CHOICES, validators=[DataRequired()])
    is_active = BooleanField("Aktivan")
    password = PasswordField("Nova lozinka (neobavezno)",
                             validators=[Optional(), Length(max=MAX_LENGTH)])


def _get_user(user_id):
    return db.get_or_404(User, user_id)


@bp.get("/korisnici")
@role_required("administrator")
def users():
    all_users = db.session.scalars(db.select(User).order_by(User.id)).all()
    return render_template("users.html", users=all_users)


@bp.route("/korisnici/novi", methods=["GET", "POST"])
@role_required("administrator")
def create_user():
    form = NewUserForm()
    if request.method == "POST":
        if not form.validate_on_submit():
            return render_template("user_form.html", form=form, user=None), 400
        problem = password_problem(form.password.data)
        if problem:
            form.password.errors.append(problem)
            return render_template("user_form.html", form=form, user=None), 400
        if db.session.scalar(db.select(User).where(User.username == form.username.data)):
            form.username.errors.append("Korisničko ime već postoji.")
            return render_template("user_form.html", form=form, user=None), 400
        user = User(username=form.username.data, role=form.role.data,
                    password_hash=hash_password(form.password.data))
        db.session.add(user)
        db.session.commit()
        security_event("user_created", "success", target=user.username, role=user.role)
        flash("Korisnik je izrađen.")
        return redirect(url_for("admin.users"))
    return render_template("user_form.html", form=form, user=None)


@bp.route("/korisnici/<int:user_id>/uredi", methods=["GET", "POST"])
@role_required("administrator")
def edit_user(user_id):
    user = _get_user(user_id)
    form = EditUserForm(obj=user)
    if request.method == "POST":
        if not form.validate_on_submit():
            return render_template("user_form.html", form=form, user=user), 400
        if user.id == current_user.id and (form.role.data != user.role or not form.is_active.data):
            form.role.errors.append("Ne možete promijeniti vlastitu ulogu ni deaktivirati se.")
            return render_template("user_form.html", form=form, user=user), 400
        if form.password.data:
            problem = password_problem(form.password.data)
            if problem:
                form.password.errors.append(problem)
                return render_template("user_form.html", form=form, user=user), 400

        invalidate = False
        if form.role.data != user.role:
            security_event("role_changed", "success", target=user.username,
                           old_role=user.role, new_role=form.role.data)
            user.role = form.role.data
            invalidate = True
        if form.is_active.data != user.is_active:
            user.is_active = form.is_active.data
            invalidate = True
        if form.password.data:
            user.password_hash = hash_password(form.password.data)
            invalidate = True
        if invalidate:                               # stare sesije korisnika prestaju vrijediti
            user.session_token = new_session_token()
        db.session.commit()
        security_event("user_updated", "success", target=user.username,
                       active=user.is_active, password_changed=bool(form.password.data))
        flash("Korisnik je spremljen.")
        return redirect(url_for("admin.users"))
    return render_template("user_form.html", form=form, user=user)
