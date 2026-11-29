import json

from sqlalchemy import text
from sqlalchemy.orm import Session


class EmpleadoCitasRepository:
    def obtener_citas_por_empleado(self, db: Session, empleado_id: int) -> list[dict]:
        """Obtiene reservas activas asignadas y sus servicios desde el JSON real."""
        query = text(
            """
            SELECT r.id_reserva, c.nombre AS cliente, r.hora_inicio,
                   r.modalidad, r.servicios_detalle
            FROM reservas AS r
            JOIN clientes AS c ON c.id_cliente = r.cliente_id
            WHERE r.empleado_id = :empleado_id
              AND r.estado IN ('Pendiente', 'Confirmada')
            ORDER BY r.fecha, r.hora_inicio, r.id_reserva
            """
        )
        filas = db.execute(query, {"empleado_id": empleado_id}).mappings().all()

        citas = []
        for fila in filas:
            detalle = fila["servicios_detalle"] or []
            if isinstance(detalle, str):
                detalle = json.loads(detalle)
            nombres = [item.get("nombre", "") for item in detalle if item.get("nombre")]
            citas.append(
                {
                    "id_reserva": fila["id_reserva"],
                    "cliente": fila["cliente"],
                    "hora_inicio": str(fila["hora_inicio"]),
                    "servicio": ", ".join(nombres),
                    "modalidad": fila["modalidad"],
                }
            )
        return citas
