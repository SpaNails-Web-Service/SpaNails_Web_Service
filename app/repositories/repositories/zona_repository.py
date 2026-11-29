from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.domain.models.zona_model import Zona


class ZonaRepository:
    @staticmethod
    def _buscar_zona_activa(db: Session, nombre: str) -> Optional[Zona]:
        nombre_normalizado = nombre.strip().lower()
        return db.scalar(
            select(Zona)
            .where(
                func.lower(func.trim(Zona.nombre_zona)) == nombre_normalizado,
                func.lower(Zona.estado) == "activo",
            )
            .order_by(Zona.id_zona)
        )

    def find_zona_by_nombre(self, db: Session, nombre: str) -> Optional[Zona]:
        return self._buscar_zona_activa(db, nombre)

    def save_zona(self, db: Session, zona: Zona) -> Zona:
        db.add(zona)
        db.commit()
        db.refresh(zona)
        return zona

    def find_zona_by_barrio(
        self, db: Session, barrio_o_ubicacion: str
    ) -> Optional[Zona]:
        return self._buscar_zona_activa(db, barrio_o_ubicacion)


zona_repository = ZonaRepository()
