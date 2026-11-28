from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.cliente import Cliente
from app.domain.models.admin_model import Administrador
from app.domain.models.auth_model import UsuarioAuth


class AuthRepository:
    def find_user_by_email(self, db: Session, email: str) -> Optional[UsuarioAuth]:
        admin = db.scalar(
            select(Administrador).where(Administrador.email == email)
        )
        if admin is not None:
            return UsuarioAuth(
                id_usuario=admin.id_admin,
                email=admin.email,
                password_hash=admin.password_hash,
                rol=admin.rol.nombre,
                activo=admin.activo,
                tipo="administrador",
            )

        cliente = db.scalar(select(Cliente).where(Cliente.email == email))
        if cliente is not None:
            return UsuarioAuth(
                id_usuario=cliente.id_cliente,
                email=cliente.email,
                password_hash=cliente.password_hash,
                rol="Cliente",
                activo=cliente.activo,
                tipo="cliente",
            )
        return None

    def update_password(
        self, db: Session, usuario: UsuarioAuth, password_hash: str
    ) -> None:
        if usuario.tipo == "administrador":
            record = db.get(Administrador, usuario.id_usuario)
        else:
            record = db.get(Cliente, usuario.id_usuario)
        if record is not None:
            record.password_hash = password_hash
            db.commit()

auth_repository = AuthRepository()
