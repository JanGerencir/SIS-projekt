import logging
import os
from datetime import timedelta
from logging.handlers import RotatingFileHandler
from urllib.parse import quote

from flask import Flask, redirect, render_template, url_for
from flask_login import LoginManager, login_required
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from flask_wtf.csrf import CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

# NAMJERNA GREŠKA 8 (v1): tajni ključ i lozinka baze zapisani u kodu
SECRET_KEY = "9f4c2a7e1b8d3f60c5a2e9b7d4f1a8c3e6b0d2f5a9c7e4b1d8f3a6c0e2b5d9f7"
APP_DB_PASSWORD = "Portal-App-2024-v1"


class ActionForm(FlaskForm):
    """Prazna forma za gumbe koji šalju POST (odjava, brisanje): nosi samo CSRF token."""


def create_app(overrides=None):
    app = Flask(__name__)

    db_host = os.environ.get("DB_HOST", "db")
    db_name = os.environ.get("DB_NAME", "portal")
    app.config.update(
        SECRET_KEY=SECRET_KEY,
        SQLALCHEMY_DATABASE_URI=(
            f"postgresql+psycopg://portal_app:{quote(APP_DB_PASSWORD, safe='')}"
            f"@{db_host}:5432/{db_name}"
        ),
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,
        UPLOAD_DIR=os.environ.get("UPLOAD_DIR", "/data/uploads"),
        LOG_DIR=os.environ.get("LOG_DIR", "/var/log/portal"),
        # NAMJERNA GREŠKA 3 (v1): CSRF zaštita isključena (i u FlaskFormu)
        WTF_CSRF_ENABLED=False,
    )
    if overrides:
        app.config.update(overrides)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Prijavite se za pristup ovoj stranici."
    # NAMJERNA GREŠKA 3 (v1): CSRFProtect se ne uključuje (csrf.init_app(app) nedostaje)

    # IP adresa klijenta iz zaglavlja koje postavlja nginx, vjeruje se samo jednom proxyju
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)

    _setup_logging(app)

    from . import admin, auth, documents, projects
    from .cli import register_cli

    app.register_blueprint(auth.bp)
    app.register_blueprint(projects.bp)
    app.register_blueprint(documents.bp)
    app.register_blueprint(admin.bp)
    register_cli(app)

    @app.get("/")
    @login_required
    def index():
        return redirect(url_for("projects.index"))

    @app.context_processor
    def inject_action_form():
        return {"action_form": ActionForm(formdata=None)}   # samo za CSRF token, ne čita zahtjev

    def generic_error(error):
        code = getattr(error, "code", 500) or 500
        return render_template("error.html", code=code), code

    for code in (400, 403, 404, 413, 429, 500):
        app.register_error_handler(code, generic_error)

    return app


def _setup_logging(app):
    security_logger = logging.getLogger("security")
    for handler in list(security_logger.handlers):
        security_logger.removeHandler(handler)
        handler.close()
    log_dir = app.config["LOG_DIR"]
    os.makedirs(log_dir, exist_ok=True)
    handler = RotatingFileHandler(
        os.path.join(log_dir, "security.log"), maxBytes=5_000_000, backupCount=5,
        encoding="utf-8",
    )
    handler.setFormatter(logging.Formatter("%(message)s"))
    security_logger.addHandler(handler)
    security_logger.setLevel(logging.INFO)
    security_logger.propagate = False
