import logging

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.api.schemas.cliente_schema import (
    ClienteCreate,
    ClienteDataResponse,
    ClienteResponse,
)
from app.services.services.cliente_service import (
    ClienteEmailDuplicadoError,
    cliente_service,
)
from database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/usuarios", tags=["Usuarios"])

@router.post(
    "/clientes",
    response_model=ClienteResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        status.HTTP_400_BAD_REQUEST: {"model": ClienteResponse},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"model": ClienteResponse},
    },
)
def registrar_cliente(payload: ClienteCreate, db: Session = Depends(get_db)):
    try:
        cliente_creado = cliente_service.crear_cliente(db, payload)

        return ClienteResponse(
            message="Cliente registrado exitosamente",
            data=ClienteDataResponse(
                id_cliente=cliente_creado.id_cliente,
                email=cliente_creado.email,
                fecha_registro=cliente_creado.fecha_registro.isoformat()
            ),
            success=True
        )

    except ClienteEmailDuplicadoError as exc:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "mensaje": str(exc),
                "data": {
                    "id_cliente": 0,
                    "email": "",
                    "fecha_registro": "",
                },
                "success": False,
            },
        )
    except OperationalError:
        logger.exception(
            "No fue posible conectar con la base de datos al registrar cliente"
        )
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "mensaje": (
                    "No fue posible registrar al cliente por problemas de conexión."
                ),
                "data": None,
                "success": False,
            },
        )