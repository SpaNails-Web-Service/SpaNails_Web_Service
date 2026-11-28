import binascii
import base64
import hashlib
import hmac
import json
import logging
import os
import secrets
import time

from sqlalchemy.orm import Session

from app.repositories.repositories.auth_repository import auth_repository
from app.api.schemas.auth_schema import LoginRequest, LoginDataResponse
from app.domain.models.auth_model import UsuarioAuth
from app.services.password_hashing import hash_password, verify_password

logger = logging.getLogger(__name__)

def _load_jwt_secret() -> bytes:
    secret = os.getenv("SECRET_KEY")
    if secret and secret != "replace_me_with_a_secure_random_key":
        encoded_secret = secret.encode("utf-8")
        if len(encoded_secret) < 32:
            raise RuntimeError("SECRET_KEY debe contener al menos 32 bytes")
        return encoded_secret
    if os.getenv("APP_ENV", "development").lower() != "development":
        raise RuntimeError("SECRET_KEY debe configurarse fuera de development")
    logger.warning(
        "SECRET_KEY no está configurada; los tokens de desarrollo dejarán de "
        "ser válidos al reiniciar el proceso"
    )
    return secrets.token_bytes(32)


JWT_SECRET = _load_jwt_secret()
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))
if ACCESS_TOKEN_EXPIRE_MINUTES <= 0:
    raise ValueError("ACCESS_TOKEN_EXPIRE_MINUTES debe ser mayor que cero")


class AuthService:
    def __init__(self):
        self.repository = auth_repository

    def _verificar_password(self, plain_password: str, hashed_password: str) -> bool:
        return verify_password(plain_password, hashed_password)

    def _generar_jwt(self, id_usuario: int, rol: str) -> str:
        issued_at = int(time.time())
        header = {"alg": "HS256", "typ": "JWT"}
        payload = {
            "sub": id_usuario,
            "rol": rol,
            "iat": issued_at,
            "exp": issued_at + ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }
        encoded_header = self._encode_segment(header)
        encoded_payload = self._encode_segment(payload)
        signing_input = f"{encoded_header}.{encoded_payload}"
        signature = hmac.new(
            JWT_SECRET, signing_input.encode("ascii"), hashlib.sha256
        ).digest()
        encoded_signature = base64.urlsafe_b64encode(signature).decode("ascii").rstrip("=")
        return f"{signing_input}.{encoded_signature}"

    @staticmethod
    def _encode_segment(value: dict) -> str:
        encoded = json.dumps(value, separators=(",", ":"), sort_keys=True).encode(
            "utf-8"
        )
        return base64.urlsafe_b64encode(encoded).decode("ascii").rstrip("=")

    def autenticar_usuario(
        self, db: Session, credenciales: LoginRequest
    ) -> LoginDataResponse:
        usuario = self.repository.find_user_by_email(db, credenciales.email)

        if usuario is None or not self._verificar_password(
            credenciales.password, usuario.password_hash
        ):
            raise PermissionError("Correo electrónico o contraseña incorrectos")

        if not usuario.activo:
            raise PermissionError("Su cuenta se encuentra inactiva. Contacte al administrador.")

        if not usuario.password_hash.startswith("pbkdf2_sha256$"):
            usuario.password_hash = hash_password(credenciales.password)
            self.repository.update_password(db, usuario, usuario.password_hash)

        token = self._generar_jwt(usuario.id_usuario, usuario.rol)
        return LoginDataResponse(
            token=token,
            id_usuario=usuario.id_usuario,
            rol=usuario.rol
        )

    def validar_token(self, token: str) -> UsuarioAuth:
        partes = token.split(".")
        if len(partes) != 3:
            raise ValueError("Token inválido")

        try:
            header = self._decode_segment(partes[0])
            payload = self._decode_segment(partes[1])
            if header.get("alg") != "HS256" or header.get("typ") != "JWT":
                raise ValueError("Token inválido")

            signing_input = f"{partes[0]}.{partes[1]}"
            expected_signature = hmac.new(
                JWT_SECRET, signing_input.encode("ascii"), hashlib.sha256
            ).digest()
            supplied_signature = self._decode_bytes(partes[2])
            if not hmac.compare_digest(expected_signature, supplied_signature):
                raise ValueError("Token inválido")

            user_id = int(payload["sub"])
            role = payload["rol"]
            if user_id <= 0 or not isinstance(role, str) or not role:
                raise ValueError("Token inválido")
            if int(payload["exp"]) <= int(time.time()):
                raise ValueError("Token vencido")
        except (
            binascii.Error,
            KeyError,
            TypeError,
            ValueError,
            UnicodeError,
        ) as exc:
            raise ValueError("Token inválido") from exc

        return UsuarioAuth(
            id_usuario=user_id,
            email="",
            password_hash="",
            rol=role,
            activo=True,
            tipo="",
        )

    @staticmethod
    def _decode_bytes(segment: str) -> bytes:
        return base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))

    @classmethod
    def _decode_segment(cls, segment: str) -> dict:
        decoded = cls._decode_bytes(segment).decode("utf-8")
        value = json.loads(decoded)
        if not isinstance(value, dict):
            raise ValueError("Token inválido")
        return value

auth_service = AuthService()
