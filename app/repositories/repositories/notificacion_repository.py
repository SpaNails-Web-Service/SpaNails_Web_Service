from sqlalchemy import text
from sqlalchemy.orm import Session
from app.domain.models.cliente_model import Cliente
from app.domain.models.reserva_model import Reserva


class NotificacionRepository:
    @staticmethod
    def obtener_reserva_y_cliente(db: Session, id_reserva: int):
        reserva = db.query(Reserva).filter(Reserva.id_reserva == id_reserva).first()
        if not reserva:
            return None, None

        cliente = None
        if getattr(reserva, "cliente_id", None) is not None:
            row = (
                db.execute(
                    text("SELECT * FROM clientes WHERE id_cliente = :cliente_id LIMIT 1"),
                    {"cliente_id": reserva.cliente_id},
                )
                .mappings()
                .first()
            )
            if row:
                cliente = Cliente(
                    id_cliente=row["id_cliente"],
                    nombre=row["nombre"],
                    documento=row["documento"],
                    email=row["email"],
                    password_hash=row["password_hash"],
                    fecha_registro=row["fecha_registro"],
                )

        return reserva, cliente