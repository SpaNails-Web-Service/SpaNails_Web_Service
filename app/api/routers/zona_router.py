from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.dependencies.auth import obtener_admin_actual
from app.api.schemas.zona_schema import (
    CoberturaDataResponse,
    CoberturaResponse,
    ZonaCreate,
    ZonaDataResponse,
    ZonaResponse,
)
from app.services.services.zona_service import zona_service
from database import get_db

router = APIRouter(prefix="/api/v1/zonas", tags=["Logística (Zonas de Cobertura)"])


@router.get(
    "/validar",
    response_model=CoberturaResponse,
    response_model_exclude_none=True,
    status_code=status.HTTP_200_OK,
    summary="Validar cobertura logística",
    description=(
        "Comprueba si el barrio indicado coincide con una zona de cobertura activa. "
        "La consulta es pública y no modifica datos."
    ),
    responses={
        400: {"description": "Falta el parámetro de ubicación"},
        503: {"description": "No fue posible consultar la base de datos"},
    },
)
def validar_cobertura(
    ubicacion: str | None = Query(
        default=None,
        description="Nombre del barrio o zona a validar (Ej: 'Cabecera')",
    ),
    db: Session = Depends(get_db),
):
    try:
        if ubicacion is None or not ubicacion.strip():
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={
                    "mensaje": "Parámetros de ubicación incompletos",
                    "data": None,
                    "success": False,
                },
            )

        zona_cobertura = zona_service.validar_cobertura(db, ubicacion)
        if zona_cobertura:
            return CoberturaResponse(
                message="Cobertura confirmada",
                data=CoberturaDataResponse(
                    cobertura_disponible=True,
                    id_zona=zona_cobertura.id_zona,
                    nombre_zona=zona_cobertura.nombre_zona,
                ),
                success=True,
            )

        return CoberturaResponse(
            mensaje="Lo sentimos, no tenemos cobertura en la dirección indicada",
            data=CoberturaDataResponse(cobertura_disponible=False),
            success=True,
        )
    except ValueError as exc:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"mensaje": str(exc), "data": None, "success": False},
        )
    except SQLAlchemyError:
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"mensaje": "Error interno al validar la cobertura logística.", "data": None, "success": False},
        )


@router.post(
    "",
    response_model=ZonaResponse,
    response_model_exclude_none=True,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(obtener_admin_actual)],
    summary="Registrar zona de cobertura",
    description="Crea una zona logística activa. Requiere autenticación de administrador.",
    responses={
        400: {"description": "El nombre de la zona es obligatorio"},
        401: {"description": "Se requiere un token Bearer válido"},
        403: {"description": "El usuario no tiene permisos de administrador"},
        409: {"description": "Ya existe una zona activa con ese nombre"},
        503: {"description": "No fue posible guardar la zona en la base de datos"},
    },
)
def registrar_zona(
    payload: ZonaCreate,
    db: Session = Depends(get_db),
):
    try:
        zona_creada = zona_service.crear_zona(db, payload)
        return ZonaResponse(
            message="Zona de cobertura creada exitosamente",
            data=ZonaDataResponse(
                id_zona=zona_creada.id_zona,
                nombre_zona=zona_creada.nombre_zona,
                estado=zona_creada.estado,
                tarifa_domicilio=zona_creada.tarifa_domicilio,
            ),
            success=True,
        )
    except FileExistsError as exc:
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"mensaje": str(exc), "data": None, "success": False})
    except ValueError as exc:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"mensaje": str(exc), "data": None, "success": False})
    except SQLAlchemyError:
        db.rollback()
        return JSONResponse(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, content={"mensaje": "Error en el servidor al intentar crear la zona.", "data": None, "success": False})
