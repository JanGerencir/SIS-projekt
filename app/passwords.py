from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash

MIN_LENGTH = 12
MAX_LENGTH = 128
# naziv algoritma za werkzeug (scrypt, N=2^15, r=8, p=3 prema OWASP-u), ne lozinka
PASSWORD_METHOD = "scrypt:32768:8:3"  # nosec B105

_COMMON_FILE = Path(__file__).with_name("common_passwords.txt")
COMMON_PASSWORDS = frozenset(
    line.strip().lower()
    for line in _COMMON_FILE.read_text(encoding="utf-8").splitlines()
    if line.strip() and not line.startswith("#")
)


def hash_password(password):
    """scrypt sa solju iz werkzeug.security (Z-01)."""
    return generate_password_hash(password, method=PASSWORD_METHOD)


def verify_password(password_hash, password):
    return check_password_hash(password_hash, password)


def password_problem(password):
    """Vraća opis problema ili None ako lozinka zadovoljava pravila (Z-02)."""
    if not MIN_LENGTH <= len(password) <= MAX_LENGTH:
        return f"Lozinka mora imati od {MIN_LENGTH} do {MAX_LENGTH} znakova."
    if password.lower() in COMMON_PASSWORDS:
        return "Lozinka je previše česta. Odaberite drugu."
    return None
