from types import SimpleNamespace

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.domain.models.empleado_model import Empleado
from app.domain.models.reserva_model import Reserva


class AlertaCancelacionRepository:
    @staticmethod
    def obtener_cita_y_actores(db: Session, id_cita: int):
        cita = db.query(Reserva).filter(Reserva.id_reserva == id_cita).first()
        if cita is None:
            return None, None, None

        cliente_row = db.execute(
            text("SELECT email FROM clientes WHERE id_cliente = :cliente_id"),
            {"cliente_id": cita.cliente_id},
        ).mappings().first()
        cliente = SimpleNamespace(**cliente_row) if cliente_row else None

        empleada = None
        if cita.empleado_id is not None:
            empleada = (
                db.query(Empleado)
                .filter(Empleado.id_empleado == cita.empleado_id)
                .first()
            )

        return cita, cliente, empleada