from sqlalchemy import text
from sqlalchemy.exc import ProgrammingError
from sqlalchemy.orm import Session


class AlertaAsignacionRepository:
    @staticmethod
    def obtener_cita_y_empleado(db: Session, id_cita: int, id_empleado: int):
        cita = (
            db.execute(
                text(
                    """
                    SELECT *
                    FROM reservas
                    WHERE id_reserva = :id_cita
                    LIMIT 1
                    """
                ),
                {"id_cita": id_cita},
            )
            .mappings()
            .first()
        )

        if not cita:
            return None, None

        empleado_info = None
        if id_empleado and id_empleado > 0:
            try:
                row = (
                    db.execute(
                        text(
                            """
                            SELECT *
                            FROM empleados
                            WHERE id_empleado = :id_empleado
                            LIMIT 1
                            """
                        ),
                        {"id_empleado": id_empleado},
                    )
                    .mappings()
                    .first()
                )
                if row:
                    empleado_info = dict(row)
            except ProgrammingError:
                db.rollback()
                empleado_info = None

        return cita, empleado_info