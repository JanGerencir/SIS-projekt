import os
import re

import click

from . import db
from .models import Project, User
from .passwords import hash_password, password_problem

USERNAME_RE = re.compile(r"^[A-Za-z0-9._-]{3,50}$")

# NAMJERNA GREŠKA 5 (v1): zadani administratorski račun s lozinkom zapisanom u kodu
DEFAULT_ADMIN_USERNAME = "admin"
DEFAULT_ADMIN_PASSWORD = "TechNova2024!"

SEED_USERS = (
    ("voditelj", "voditelj", "SEED_VODITELJ_PASSWORD"),
    ("klijent1", "klijent", "SEED_KLIJENT1_PASSWORD"),
    ("klijent2", "klijent", "SEED_KLIJENT2_PASSWORD"),
)

SEED_PROJECTS = (
    ("Web trgovina Alfa", "Izrada web trgovine za tvrtku Alfa d.o.o.", "klijent1", "voditelj"),
    ("Mobilna aplikacija Alfa", "Aplikacija za narudžbe za iOS i Android.", "klijent1",
     "voditelj"),
    ("ERP integracija Beta", "Povezivanje ERP sustava tvrtke Beta s portalom.", "klijent2",
     "voditelj"),
    ("Sigurnosni audit Beta", "Povjerljivo: revizija mreže i ugovor o tajnosti.", "klijent2",
     None),
)


def _create_user(username, role, password):
    user = User(username=username, role=role, password_hash=hash_password(password))
    db.session.add(user)
    return user


def register_cli(app):
    @app.cli.command("create-admin")
    @click.option("--username", prompt="Korisničko ime administratora")
    @click.password_option("--password", prompt="Lozinka", confirmation_prompt=True)
    def create_admin(username, password):
        """Stvara administratora. Lozinka se unosi interaktivno."""
        if not USERNAME_RE.match(username):
            raise click.ClickException("Neispravno korisničko ime.")
        problem = password_problem(password)
        if problem:
            raise click.ClickException(problem)
        if db.session.scalar(db.select(User).where(User.username == username)):
            raise click.ClickException("Korisnik već postoji.")
        _create_user(username, "administrator", password)
        db.session.commit()
        click.echo(f"Administrator {username} je izrađen.")

    @app.cli.command("seed")
    def seed():
        """Testni korisnici (lozinke iz .env) i projekti."""
        if db.session.scalar(db.select(db.func.count(User.id))):
            raise click.ClickException("Baza već ima korisnike, seed se preskače.")
        users = {}
        for username, role, env_name in SEED_USERS:
            password = os.environ.get(env_name, "")
            problem = password_problem(password)
            if problem:
                raise click.ClickException(f"{env_name}: {problem}")
            users[username] = _create_user(username, role, password)

        # NAMJERNA GREŠKA 5 (v1): zadani račun admin s lozinkom iz koda
        users[DEFAULT_ADMIN_USERNAME] = _create_user(
            DEFAULT_ADMIN_USERNAME, "administrator", DEFAULT_ADMIN_PASSWORD)

        db.session.flush()
        for name, description, client, manager in SEED_PROJECTS:
            db.session.add(Project(
                name=name, description=description, client_id=users[client].id,
                manager_id=users[manager].id if manager else None))
        db.session.commit()
        click.echo(f"Seed: {len(users)} korisnika, {len(SEED_PROJECTS)} projekta.")
