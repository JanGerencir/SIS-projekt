import hashlib
import hmac
from pathlib import Path

MIN_LENGTH = 12
MAX_LENGTH = 128

_COMMON_FILE = Path(__file__).with_name("common_passwords.txt")
COMMON_PASSWORDS = frozenset(
    line.strip().lower()
    for line in _COMMON_FILE.read_text(encoding="utf-8").splitlines()
    if line.strip() and not line.startswith("#")
)


# NAMJERNA GREŠKA 5 (v1): lozinke se hashiraju MD5-om, bez soli
def hash_password(password):
    return hashlib.md5(password.encode("utf-8")).hexdigest()


# NAMJERNA GREŠKA 5 (v1): provjera MD5 hasha
def verify_password(password_hash, password):
    return hmac.compare_digest(password_hash, hash_password(password))


def password_problem(password):
    """Vraća opis problema ili None ako lozinka zadovoljava pravila (Z-02)."""
    if not MIN_LENGTH <= len(password) <= MAX_LENGTH:
        return f"Lozinka mora imati od {MIN_LENGTH} do {MAX_LENGTH} znakova."
    if password.lower() in COMMON_PASSWORDS:
        return "Lozinka je previše česta. Odaberite drugu."
    return None
