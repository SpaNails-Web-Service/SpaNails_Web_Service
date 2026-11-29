from fastapi import APIRouter, Depends, Header, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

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


@router.get("/validar", response_model=CoberturaResponse, status_code=status.HTTP_200_OK)
def validar_cobertura(
    ubicacion: str = Query(None, description="Nombre del barrio o coordenadas a validar (Ej: 'Cabecera')"),
    db: Session = Depends(get_db),
):
    try:
        if not ubicacion:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"mensaje": "Debe proporcionar una ubicación válida", "data": None, "success": False},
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
    except Exception:
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"mensaje": "Error interno al validar la cobertura logística.", "data": None, "success": False},
        )


@router.post("", response_model=ZonaResponse, status_code=status.HTTP_201_CREATED)
def registrar_zona(
    payload: ZonaCreate,
    db: Session = Depends(get_db),
    x_rol_usuario: str = Header(default="Administrador", description="Enviar 'Administrador'"),
):
    try:
        zona_creada = zona_service.crear_zona(db, payload, x_rol_usuario)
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
    except PermissionError as exc:
        return JSONResponse(status_code=status.HTTP_403_FORBIDDEN, content={"mensaje": str(exc), "data": None, "success": False})
    except ValueError as exc:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"mensaje": str(exc), "data": None, "success": False})
    except Exception:
        db.rollback()
        return JSONResponse(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, content={"mensaje": "Error en el servidor al intentar crear la zona.", "data": None, "success": False})
