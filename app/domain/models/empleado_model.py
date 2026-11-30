from sqlalchemy import Boolean, Column, Integer, String

from database import Base


class Empleado(Base):
    __tablename__ = "empleados"

    id_empleado = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(120), nullable=False)
    email = Column(String(254), nullable=True, unique=True)
    device_token = Column(String(255), nullable=True)
    activo = Column(Boolean, nullable=False, default=True)