from sqlalchemy import CheckConstraint, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Zona(Base):
    __tablename__ = "zonas"
    __table_args__ = (
        CheckConstraint(
            "tarifa_domicilio IS NULL OR tarifa_domicilio >= 0",
            name="chk_zonas_tarifa",
        ),
    )

    id_zona: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True
    )
    nombre_zona: Mapped[str] = mapped_column(String(120), nullable=False)
    estado: Mapped[str] = mapped_column(String(30), nullable=False)
    tarifa_domicilio: Mapped[int | None] = mapped_column(Integer, nullable=True)
