from datetime import date

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.schemas.cliente_schema import ClienteCreate
from app.domain.cliente import Cliente
from app.repositories.repositories.cliente_repository import cliente_repository
from app.services.password_hashing import hash_password


class ClienteEmailDuplicadoError(Exception):
    pass


class ClienteService:
    def __init__(self):
        self.repository = cliente_repository

    def _hash_password(self, password: str) -> str:
        return hash_password(password)

    def crear_cliente(self, db: Session, datos: ClienteCreate) -> Cliente:
        if self.repository.find_by_email(db, datos.email):
            raise ClienteEmailDuplicadoError(
                "El correo electrónico ya se encuentra registrado"
            )
        
        nuevo_cliente = Cliente(
            nombre=datos.nombre,
            documento=datos.documento,
            email=datos.email,
            password_hash=self._hash_password(datos.password),
            fecha_registro=date.today()
        )

        try:
            return self.repository.save(db, nuevo_cliente)
        except IntegrityError as exc:
            db.rollback()
            if self.repository.find_by_email(db, datos.email):
                raise ClienteEmailDuplicadoError(
                    "El correo electrónico ya se encuentra registrado"
                ) from exc
            raise

# Instancia del servicio
cliente_service = ClienteService()