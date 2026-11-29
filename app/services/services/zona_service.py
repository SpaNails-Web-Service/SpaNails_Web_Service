from typing import Optional

from sqlalchemy.orm import Session

from app.api.schemas.zona_schema import ZonaCreate
from app.domain.models.zona_model import Zona
from app.repositories.repositories.zona_repository import zona_repository


class ZonaService:
    def __init__(self):
        self.repository = zona_repository

    def crear_zona(self, db: Session, datos: ZonaCreate, rol_usuario: str) -> Zona:
        if rol_usuario not in ["Administrador", "Gerente"]:
            raise PermissionError("No cuenta con los permisos necesarios para realizar esta acción")

        if self.repository.find_zona_by_nombre(db, datos.nombre_zona):
            raise FileExistsError("Ya existe una zona de cobertura con ese nombre")

        nueva_zona = Zona(
            id_zona=0,
            nombre_zona=datos.nombre_zona.strip(),
            estado="Activo",
            tarifa_domicilio=datos.tarifa_domicilio,
        )
        return self.repository.save_zona(db, nueva_zona)

    def validar_cobertura(self, db: Session, ubicacion: str) -> Optional[Zona]:
        if not ubicacion or not ubicacion.strip():
            raise ValueError("Parámetros de ubicación incompletos")
        return self.repository.find_zona_by_barrio(db, ubicacion)


zona_service = ZonaService()
