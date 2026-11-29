from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.models.catalogo_model import Servicio


class CatalogoRepository:
    def find_servicio_by_nombre(
        self, db: Session, nombre: str
    ) -> Optional[Servicio]:
        nombre_normalizado = nombre.strip().lower()
        return db.scalar(
            select(Servicio).where(
                Servicio.estado == "Activo",
                func.lower(func.trim(Servicio.nombre)) == nombre_normalizado,
            )
        )

    def save_servicio(self, db: Session, servicio: Servicio) -> Servicio:
        db.add(servicio)
        db.commit()
        db.refresh(servicio)
        return servicio

    def get_servicios_activos(self, db: Session) -> list[Servicio]:
        return list(
            db.scalars(
                select(Servicio)
                .where(Servicio.estado == "Activo")
                .order_by(Servicio.id_servicio)
            ).all()
        )

    def find_servicio_by_id(
        self, db: Session, id_servicio: int
    ) -> Optional[Servicio]:
        return db.get(Servicio, id_servicio)

    def update_modalidad(
        self, db: Session, id_servicio: int, aplica_domicilio: bool
    ) -> Optional[Servicio]:
        servicio = self.find_servicio_by_id(db, id_servicio)
        if servicio is None:
            return None
        servicio.aplica_domicilio = aplica_domicilio
        db.commit()
        db.refresh(servicio)
        return servicio


catalogo_repository = CatalogoRepository()
