from datetime import datetime, timedelta, timezone

from flask import Blueprint, redirect, render_template, request, session, url_for
from flask_login import current_user, login_required, login_user, logout_user
from flask_wtf import FlaskForm
from sqlalchemy import func
from wtforms import PasswordField, StringField
from wtforms.validators import DataRequired, Length

from . import db
from .models import LoginAttempt, User, new_session_token
from .passwords import hash_password, verify_password
from .security_log import security_event

bp = Blueprint("auth", __name__)

MAX_FAILED = 5
WINDOW_MINUTES = 15
DUMMY_HASH = hash_password("nepostojeci-korisnik-lozinka")
GENERIC_ERROR = "Neispravno korisničko ime ili lozinka."


class LoginForm(FlaskForm):
    username = StringField("Korisničko ime", validators=[DataRequired(), Length(max=50)])
    password = PasswordField("Lozinka", validators=[DataRequired(), Length(max=128)])


def failed_attempts(username, ip, minutes=WINDOW_MINUTES):
    """Broj neuspjelih prijava za korisničko ime ili IP adresu u zadnjih N minuta (Z-03)."""
    since = datetime.now(timezone.utc) - timedelta(minutes=minutes)
    base = db.select(func.count(LoginAttempt.id)).where(
        LoginAttempt.success.is_(False), LoginAttempt.created_at >= since)
    by_user = db.session.scalar(base.where(LoginAttempt.username == username))
    by_ip = db.session.scalar(base.where(LoginAttempt.ip == ip))
    return max(by_user, by_ip)


def record_attempt(username, ip, success):
    db.session.add(LoginAttempt(username=username[:100], ip=ip[:64], success=success))
    db.session.commit()


@bp.route("/prijava", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("projects.index"))
    form = LoginForm()
    if request.method != "POST":
        return render_template("login.html", form=form)
    if not form.validate_on_submit():
        return render_template("login.html", form=form, error=GENERIC_ERROR), 400

    username, ip = form.username.data, request.remote_addr or "-"
    if failed_attempts(username, ip) >= MAX_FAILED:
        security_event("login_blocked", "denied", username=username[:100])
        return render_template("login.html", form=form,
                               error="Previše neuspjelih pokušaja. Pokušajte kasnije."), 429

    user = db.session.scalar(db.select(User).where(User.username == username))
    # hash se provjerava i kad korisnik ne postoji, da vrijeme odgovora ne otkrije račun
    password_ok = verify_password(user.password_hash if user else DUMMY_HASH,
                                  form.password.data)
    ok = password_ok and user is not None and user.is_active
    record_attempt(username, ip, ok)
    if not ok:
        security_event("login_failed", "failure", username=username[:100])
        return render_template("login.html", form=form, error=GENERIC_ERROR), 401

    session.clear()                                  # nova sesija nakon prijave
    login_user(user)
    session.permanent = True                         # istek nakon 30 min neaktivnosti
    security_event("login_success", "success")
    return redirect(url_for("projects.index"))


@bp.post("/odjava")
@login_required
def logout():
    security_event("logout", "success")
    current_user.session_token = new_session_token()
    db.session.commit()
    logout_user()
    session.clear()
    return redirect(url_for("auth.login"))
