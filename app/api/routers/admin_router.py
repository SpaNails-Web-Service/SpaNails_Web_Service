import logging

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.api.schemas.admin_schema import AdminCreate, AdminResponse, AdminDataResponse
from app.api.dependencies.auth import obtener_usuario_actual
from app.services.services.admin_service import (
    AdminEmailDuplicadoError,
    admin_service,
)
from database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/usuarios", tags=["Administradores"])

@router.post(
    "/administradores",
    response_model=AdminResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_400_BAD_REQUEST: {"model": AdminResponse},
        status.HTTP_401_UNAUTHORIZED: {"description": "Token ausente o inválido"},
        status.HTTP_403_FORBIDDEN: {"model": AdminResponse},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"model": AdminResponse},
    },
)
def registrar_administrador(
    payload: AdminCreate,
    usuario_actual=Depends(obtener_usuario_actual),
    db: Session = Depends(get_db),
):
    if usuario_actual.rol not in {"Gerente", "Administrador"}:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={
                "mensaje": "No cuenta con los permisos necesarios para realizar esta acción",
                "data": None,
                "success": False,
            },
        )

    try:
        admin_creado = admin_service.crear_admin(db, payload)

        return AdminResponse(
            message="Administrador creado exitosamente",
            data=AdminDataResponse(
                id_admin=admin_creado.id_admin,
                rol=admin_creado.rol_nombre,
            ),
            success=True,
        )

    except AdminEmailDuplicadoError as exc:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "mensaje": str(exc),
                "data": None,
                "success": False,
            },
        )
    except ValueError as exc:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "mensaje": str(exc),
                "data": None,
                "success": False,
            },
        )
    except OperationalError:
        logger.exception(
            "No fue posible conectar con la base de datos al registrar administrador"
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "mensaje": (
                    "No fue posible registrar al administrador por problemas de conexión."
                ),
                "data": None,
                "success": False,
            },
        )