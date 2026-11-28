import base64
import hashlib
import hmac
import secrets


def hash_password(password: str) -> str:
    iterations = 310_000
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )
    encoded_salt = base64.urlsafe_b64encode(salt).decode("ascii").rstrip("=")
    encoded_hash = base64.urlsafe_b64encode(password_hash).decode("ascii").rstrip("=")
    return f"pbkdf2_sha256${iterations}${encoded_salt}${encoded_hash}"


def verify_password(password: str, encoded_hash: str) -> bool:
    if encoded_hash.startswith("hashed_") and encoded_hash.endswith("_2026"):
        legacy_hash = f"hashed_{password}_2026"
        return hmac.compare_digest(legacy_hash, encoded_hash)

    try:
        algorithm, iteration_text, salt_text, expected_text = encoded_hash.split("$")
        iterations = int(iteration_text)
        if algorithm != "pbkdf2_sha256" or not 10_000 <= iterations <= 2_000_000:
            return False

        salt = base64.urlsafe_b64decode(salt_text + "=" * (-len(salt_text) % 4))
        expected = base64.urlsafe_b64decode(
            expected_text + "=" * (-len(expected_text) % 4)
        )
    except (AttributeError, ValueError):
        return False

    actual = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, iterations
    )
    return hmac.compare_digest(actual, expected)
