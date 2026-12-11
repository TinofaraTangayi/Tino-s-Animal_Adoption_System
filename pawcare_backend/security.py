import hashlib
import hmac
import secrets

ITERATIONS = 260_000


def hash_password(password, salt=None):
    """Return a PBKDF2 password hash and salt as hexadecimal strings."""
    if salt is None:
        salt_bytes = secrets.token_bytes(16)
    else:
        salt_bytes = bytes.fromhex(salt)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_bytes,
        ITERATIONS
    )
    return password_hash.hex(), salt_bytes.hex()


def verify_password(password, stored_hash, stored_salt):
    """Safely compare a password against a stored PBKDF2 hash."""
    calculated_hash, _ = hash_password(password, stored_salt)
    return hmac.compare_digest(calculated_hash, stored_hash)
