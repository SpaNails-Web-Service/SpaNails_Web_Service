from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.domain.cliente import Cliente


class ClienteRepository:
    def find_by_email(self, db: Session, email: str) -> Optional[Cliente]:
        return db.scalar(select(Cliente).where(Cliente.email == email))

    def save(self, db: Session, cliente: Cliente) -> Cliente:
        db.add(cliente)
        db.commit()
        db.refresh(cliente)
        return cliente


cliente_repository = ClienteRepository()