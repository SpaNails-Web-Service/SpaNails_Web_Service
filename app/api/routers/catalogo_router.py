from fastapi import APIRouter, Depends, HTTPException, Path, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api.dependencies.auth import (
    bearer_scheme,
    obtener_admin_actual,
    obtener_usuario_actual,
)
from app.api.schemas.catalogo_schema import (
    ServicioCreate, ServicioResponse, ServicioDataResponse, 
    CatalogoResponse, ServicioCatalogoItem,
    ModalidadUpdate, ModalidadResponse, ModalidadDataResponse
)
from app.services.services.catalogo_service import catalogo_service
from database import get_db

# API Catálogo: Agrupa HU-026, HU-029 y HU-031
router = APIRouter(prefix="/api/v1/catalogo", tags=["Catálogo"])

# --- HU-029: Consultar Catálogo ---
@router.get(
    "",
    response_model=CatalogoResponse,
    response_model_exclude_none=True,
    status_code=status.HTTP_200_OK,
    summary="Consultar catálogo de servicios",
    description=(
        "Endpoint público que devuelve los servicios activos con sus precios, "
        "duraciones y disponibilidad a domicilio. No admite parámetros de consulta."
    ),
    responses={
        400: {"description": "Se enviaron parámetros de consulta no admitidos"},
        503: {"description": "No fue posible consultar la base de datos"},
    },
)
def consultar_catalogo(
    request: Request,
    db: Session = Depends(get_db),
):
    if request.query_params:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={
                "mensaje": "No se admiten parámetros de consulta para este endpoint.",
                "data": None,
                "success": False,
            },
        )

    try:
        servicios_activos = catalogo_service.obtener_catalogo(db)

        if not servicios_activos:
            return CatalogoResponse(mensaje="No hay servicios disponibles en este momento", data=[], success=True)

        data_items = [
            ServicioCatalogoItem(
                id_servicio=s.id_servicio, nombre=s.nombre, precio=s.precio,
                duracion_minutos=s.duracion_minutos, aplica_domicilio=s.aplica_domicilio
            ) for s in servicios_activos
        ]

        return CatalogoResponse(message="Catálogo consultado exitosamente", data=data_items, success=True)

    except Exception:
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"mensaje": "Error al intentar recuperar el catálogo de servicios.", "data": None, "success": False}
        )

# --- HU-026: Crear Servicio ---
@router.post(
    "/servicios",
    response_model=ServicioResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(obtener_admin_actual)],
    responses={
        400: {"description": "Precio o duración inválidos"},
        401: {"description": "Se requiere un token Bearer válido"},
        403: {"description": "El usuario no tiene permisos de administrador"},
        409: {"description": "Ya existe un servicio activo con ese nombre"},
        503: {"description": "No fue posible acceder a la base de datos"},
    },
)
def registrar_servicio(
    payload: ServicioCreate,
    db: Session = Depends(get_db),
):
    try:
        servicio_creado = catalogo_service.crear_servicio(db, payload)
        return ServicioResponse(
            message="Servicio registrado exitosamente",
            data=ServicioDataResponse(id_servicio=servicio_creado.id_servicio, nombre=servicio_creado.nombre, estado=servicio_creado.estado),
            success=True
        )
    except FileExistsError as e:
        return JSONResponse(status_code=status.HTTP_409_CONFLICT, content={"mensaje": str(e), "data": None, "success": False})
    except SQLAlchemyError:
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "mensaje": "No fue posible registrar el servicio en la base de datos.",
                "data": None,
                "success": False,
            },
        )

# --- HU-031: Habilitar Domicilio ---
@router.patch(
    "/servicios/{id}/modalidad",
    response_model=ModalidadResponse,
    response_model_exclude_none=True,
    status_code=status.HTTP_200_OK,
    summary="Habilitar atención a domicilio para un servicio",
    description=(
        "Permite a un administrador autenticado cambiar la disponibilidad a "
        "domicilio de un servicio existente."
    ),
    responses={
        401: {"description": "Se requiere un token Bearer válido"},
        403: {"description": "El usuario no tiene permisos para modificar el catálogo"},
        404: {"description": "El servicio no existe"},
        503: {"description": "No fue posible actualizar el servicio en la base de datos"},
    },
)
def habilitar_domicilio(
    payload: ModalidadUpdate,
    id: int = Path(..., description="ID del servicio a modificar"),
    db: Session = Depends(get_db),
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
):
    try:
        usuario = obtener_usuario_actual(credentials)
    except HTTPException as exc:
        return JSONResponse(
            status_code=exc.status_code,
            headers=exc.headers,
            content={"mensaje": str(exc.detail), "data": None, "success": False},
        )

    if usuario.rol not in {"Administrador", "Gerente"}:
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={
                "mensaje": "No tiene permisos para modificar el catálogo.",
                "data": None,
                "success": False,
            },
        )

    try:
        servicio_actualizado = catalogo_service.actualizar_modalidad(
            db, id, payload
        )
        
        return ModalidadResponse(
            message="Modalidad de servicio actualizada exitosamente",
            data=ModalidadDataResponse(
                id_servicio=servicio_actualizado.id_servicio,
                aplica_domicilio=servicio_actualizado.aplica_domicilio
            ),
            success=True
        )
        
    except KeyError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"mensaje": str(e).strip("'"), "data": None, "success": False}
        )
    except Exception:
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"mensaje": "Error al actualizar la modalidad del servicio.", "data": None, "success": False}
        )
