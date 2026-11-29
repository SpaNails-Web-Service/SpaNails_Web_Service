from sqlalchemy.orm import Session

from app.domain.models.fin_servicio_model import Viaje
from app.domain.models.reserva_model import Reserva


class ViajeRepository:
    def find_by_id(self, db: Session, id_viaje: int) -> Viaje | None:
        return db.query(Viaje).filter(Viaje.id == id_viaje).first()

    def find_reserva_by_id(self, db: Session, id_reserva: int) -> Reserva | None:
        return db.query(Reserva).filter(Reserva.id_reserva == id_reserva).first()

    def find_active_by_reserva(self, db: Session, id_reserva: int) -> Viaje | None:
        return (
            db.query(Viaje)
            .filter(Viaje.id_reserva == id_reserva, Viaje.estado == "En camino")
            .first()
        )

    def create_and_save(self, db: Session, viaje: Viaje) -> Viaje:
        db.add(viaje)
        db.commit()
        db.refresh(viaje)
        return viaje

    def update_and_save(self, db: Session, viaje: Viaje) -> Viaje:
        db.commit()
        db.refresh(viaje)
        return viaje