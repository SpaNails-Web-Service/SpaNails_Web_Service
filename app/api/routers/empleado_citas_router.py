from fastapi import APIRouter, Depends, Header, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.dependencies.auth import obtener_manicurista_actual
from app.api.schemas.empleado_citas_schema import EmpleadoCitasRespuesta
from app.repositories.repositories.empleado_citas_repository import (
    EmpleadoCitasRepository,
)
from app.services.services.empleado_citas_service import EmpleadoCitasService
from database import get_db

repo = EmpleadoCitasRepository()
service = EmpleadoCitasService(repo)

router = APIRouter(
    prefix="/api/v1/empleados",
    tags=["Empleados - Agenda"],
)


@router.get(
    "/citas",
    response_model=EmpleadoCitasRespuesta,
    status_code=status.HTTP_200_OK,
    summary="Visualizar citas manicurista",
    description=(
        "Permite a la manicurista autenticada visualizar sus citas asignadas "
        "y retornar los IDs de seguimiento."
    ),
)
def visualizar_citas_manicurista(
    db: Session = Depends(get_db),
    usuario_actual: dict = Depends(obtener_manicurista_actual),
    authorization: str | None = Header(
        default=None,
        description="Escriba: Bearer <token>",
    ),
):
    try:
        return service.obtener_agenda_manicurista(
            db=db,
            usuario_actual=usuario_actual,
        )
    except HTTPException:
        raise
    except SQLAlchemyError:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "mensaje": "Error de conexión con la base de datos de citas",
                "data": [],
                "success": False,
            },
        )