from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.schemas.admin_schema import AdminCreate
from app.domain.models.admin_model import Administrador
from app.repositories.repositories.admin_repository import admin_repository
from app.services.password_hashing import hash_password


class AdminEmailDuplicadoError(Exception):
    pass


class AdminService:
    def __init__(self):
        self.repository = admin_repository

    def crear_admin(self, db: Session, datos: AdminCreate) -> Administrador:
        if self.repository.find_by_email(db, datos.email):
            raise AdminEmailDuplicadoError(
                "El correo electrónico ya se encuentra registrado"
            )

        rol = self.repository.find_rol_by_id(db, datos.id_rol)
        if not rol:
            raise ValueError("Rol no válido")

        nuevo_admin = Administrador(
            nombre=datos.nombre,
            email=datos.email,
            password_hash=hash_password(datos.password),
            id_rol=datos.id_rol,
        )

        try:
            return self.repository.save(db, nuevo_admin)
        except IntegrityError as exc:
            db.rollback()
            if self.repository.find_by_email(db, datos.email):
                raise AdminEmailDuplicadoError(
                    "El correo electrónico ya se encuentra registrado"
                ) from exc
            raise

admin_service = AdminService()