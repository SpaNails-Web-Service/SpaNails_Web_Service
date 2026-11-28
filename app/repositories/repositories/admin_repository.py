from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.models.admin_model import Administrador, RolAdministrador


class AdminRepository:
    def find_rol_by_id(self, db: Session, id_rol: int) -> Optional[RolAdministrador]:
        return db.get(RolAdministrador, id_rol)

    def find_by_email(self, db: Session, email: str) -> Optional[Administrador]:
        return db.scalar(select(Administrador).where(Administrador.email == email))

    def save(self, db: Session, admin: Administrador) -> Administrador:
        db.add(admin)
        db.commit()
        db.refresh(admin)
        return admin


admin_repository = AdminRepository()