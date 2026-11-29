from sqlalchemy.orm import Session

from app.repositories.repositories.catalogo_repository import catalogo_repository
from app.api.schemas.catalogo_schema import ServicioCreate, ModalidadUpdate
from app.domain.models.catalogo_model import Servicio

class CatalogoService:
    def __init__(self):
        self.repository = catalogo_repository

    def crear_servicio(self, db: Session, datos: ServicioCreate) -> Servicio:
        if self.repository.find_servicio_by_nombre(db, datos.nombre):
            raise FileExistsError("Ya existe un servicio registrado con este nombre")

        nuevo_servicio = Servicio(
            nombre=datos.nombre,
            precio=datos.precio,
            duracion_minutos=datos.duracion_minutos,
            estado="Activo",
            aplica_domicilio=False
        )

        return self.repository.save_servicio(db, nuevo_servicio)

    def obtener_catalogo(self, db: Session) -> list[Servicio]:
        return self.repository.get_servicios_activos(db)

    def obtener_servicio(self, db: Session, id_servicio: int) -> Servicio | None:
        return self.repository.find_servicio_by_id(db, id_servicio)

    def actualizar_modalidad(
        self,
        db: Session,
        id_servicio: int,
        datos: ModalidadUpdate,
    ) -> Servicio | None:
        # Validación de existencia (Caso 2)
        servicio = self.repository.find_servicio_by_id(db, id_servicio)
        if servicio is None:
            raise KeyError("El servicio especificado no fue encontrado")

        servicio_actualizado = self.repository.update_modalidad(
            db, id_servicio, datos.aplica_domicilio
        )
        if servicio_actualizado is None:
            raise KeyError("El servicio especificado no fue encontrado")
        return servicio_actualizado

catalogo_service = CatalogoService()
