from sqlalchemy import Column, DateTime, Float, Integer, String

from database import Base


class Viaje(Base):
    __tablename__ = "viajes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    id_reserva = Column(Integer, nullable=False, index=True)

    # En este primer flujo, un administrador puede iniciar el viaje sin domiciliario asignado.
    domiciliario_id = Column(Integer, nullable=True)
    iniciado_por_id = Column(Integer, nullable=False)

    estado = Column(String(50), default="En camino", nullable=False, index=True)
    fecha_hora_inicio = Column(DateTime(timezone=True), nullable=False)
    latitud_inicio = Column(Float, nullable=True)
    longitud_inicio = Column(Float, nullable=True)

    resultado = Column(String(50), nullable=True)
    observaciones = Column(String(255), nullable=True)
    fecha_hora_fin = Column(DateTime(timezone=True), nullable=True)