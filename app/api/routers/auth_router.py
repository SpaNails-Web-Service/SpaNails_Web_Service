import logging

from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.api.schemas.auth_schema import LoginRequest, LoginResponse
from app.services.services.auth_service import auth_service
from database import get_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1/usuarios", tags=["Autenticación"])

@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
    responses={
        status.HTTP_400_BAD_REQUEST: {"model": LoginResponse},
        status.HTTP_401_UNAUTHORIZED: {"model": LoginResponse},
        status.HTTP_503_SERVICE_UNAVAILABLE: {"model": LoginResponse},
    },
)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    try:
        login_data = auth_service.autenticar_usuario(db, payload)

        return LoginResponse(
            message="Inicio de sesión exitoso",
            data=login_data,
            success=True
        )

    except PermissionError as e:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                "mensaje": str(e),
                "data": None,
                "success": False
            }
        )
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "mensaje": str(e),
                "data": None,
                "success": False
            }
        )
    except OperationalError:
        logger.exception("No fue posible consultar las credenciales por fallo de base de datos")
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "mensaje": "Servicio temporalmente no disponible.",
                "data": None,
                "success": False,
            },
        )
