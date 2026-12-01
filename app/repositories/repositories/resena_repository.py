from sqlalchemy import text
from sqlalchemy.orm import Session

from app.domain.models.reserva_model import Reserva


class ResenaRepository:
    def __init__(self, db: Session):
        self.db = db

    def obtener_cita_por_id(self, id_cita: int) -> Reserva | None:
        return self.db.query(Reserva).filter(Reserva.id_reserva == id_cita).first()

    def guardar_resena(
        self, id_cita: int, calificacion: int, comentario: str
    ) -> dict:
        result = self.db.execute(
            text(
                """
                INSERT INTO resenas (id_reserva, calificacion, comentario)
                VALUES (:id_reserva, :calificacion, :comentario)
                """
            ),
            {
                "id_reserva": id_cita,
                "calificacion": calificacion,
                "comentario": comentario,
            },
        )
        self.db.commit()
        id_resena = result.lastrowid
        return {
            "id_resena": id_resena,
            "calificacion": calificacion,
        }