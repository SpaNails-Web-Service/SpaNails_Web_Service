from typing import Optional

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.domain.models.zona_model import Zona


class ZonaRepository:
    @staticmethod
    def _mapear_zona(row) -> Optional[Zona]:
        if row is None:
            return None
        return Zona(
            id_zona=row["id_zona"],
            nombre_zona=row["nombre_zona"],
            estado=row["estado"],
            tarifa_domicilio=row["tarifa_domicilio"],
        )

    def find_zona_by_nombre(self, db: Session, nombre: str) -> Optional[Zona]:
        row = db.execute(
            text("""
                SELECT id_zona, nombre_zona, estado, tarifa_domicilio
                FROM zonas
                WHERE LOWER(TRIM(nombre_zona)) = :nombre
                  AND LOWER(estado) = 'activo'
                ORDER BY id_zona
                LIMIT 1
            """),
            {"nombre": nombre.strip().lower()},
        ).mappings().first()
        return self._mapear_zona(row)

    def save_zona(self, db: Session, zona: Zona) -> Zona:
        result = db.execute(
            text("""
                INSERT INTO zonas (nombre_zona, estado, tarifa_domicilio)
                VALUES (:nombre_zona, :estado, :tarifa_domicilio)
            """),
            {
                "nombre_zona": zona.nombre_zona,
                "estado": zona.estado,
                "tarifa_domicilio": zona.tarifa_domicilio,
            },
        )
        db.commit()
        zona.id_zona = result.lastrowid
        return zona

    def find_zona_by_barrio(
        self, db: Session, barrio_o_ubicacion: str
    ) -> Optional[Zona]:
        row = db.execute(
            text("""
                SELECT id_zona, nombre_zona, estado, tarifa_domicilio
                FROM zonas
                WHERE LOWER(TRIM(nombre_zona)) = :nombre
                  AND LOWER(estado) = 'activo'
                ORDER BY id_zona
                LIMIT 1
            """),
            {"nombre": barrio_o_ubicacion.strip().lower()},
        ).mappings().first()
        return self._mapear_zona(row)


zona_repository = ZonaRepository()
