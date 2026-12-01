# Importaciones base de FastAPI y SQLAlchemy para rutas, estados HTTP, respuestas JSON y sesión de BD
from fastapi import APIRouter, Depends, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

# Dependencia de autenticación que extrae el ID del cliente desde el token JWT (retorna 401 si falta o es inválido)
from app.api.dependencies.auth import obtener_cliente_actual

# Esquemas Pydantic para validar la entrada y estructurar la respuesta de reservas
from app.api.schemas.reserva_schema import (
    ReservaCreate,
    ReservaDataResponse,
    ReservaResponse,
    ServicioReservaResponse,
)

# Excepciones de dominio asociadas a direcciones, cobertura y tarifas a domicilio
from app.services.services.domicilio_service import (
    DireccionNoEncontradaError,
    FueraDeCoberturaError,
    TarifaNoConfiguradaError,
)

# Excepciones y servicio principal de reservas (incluye creación y consulta de citas futuras)
from app.services.services.reserva_service import (
    FechaReservaInvalidaError,
    HorarioNoDisponibleError,
    ModalidadReservaNoDisponibleError,
    ServicioReservaNoDisponibleError,
    ServicioReservaNoEncontradoError,
    reserva_service,
)

# Dependencia que provee y cierra la sesión de base de datos MySQL por petición
from database import get_db


# Definición del router de reservas con su prefijo base y etiqueta para Swagger UI
router = APIRouter(prefix="/api/v1/reservas", tags=["Reservas"])


@router.post(
    "",
    response_model=ReservaResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear reserva de servicio",
    description=(
        "Crea una reserva para el cliente autenticado. Revalida la agenda, "
        "calcula los precios desde el catálogo y, para domicilio, consulta la tarifa vigente."
    ),
    responses={
        400: {"description": "Datos, servicio o modalidad inválidos"},
        401: {"description": "Autenticación requerida"},
        404: {"description": "Servicio o dirección inexistente"},
        409: {"description": "El horario está ocupado o no hay tarifa configurada"},
        503: {"description": "No fue posible guardar la reserva"},
    },
)
def crear_reserva(
    solicitud: ReservaCreate,
    cliente_id: int = Depends(obtener_cliente_actual),
    db: Session = Depends(get_db),
):
    # Intenta validar reglas de negocio, disponibilidad y persistir la reserva en MySQL
    try:
        reserva = reserva_service.crear(db, cliente_id, solicitud)

        # Construye el cuerpo de datos de la reserva creada a partir del modelo de dominio
        data = ReservaDataResponse(
            id_reserva=reserva.id_reserva,
            estado=reserva.estado,
            fecha=reserva.fecha,
            hora_inicio=reserva.hora_inicio,
            modalidad=reserva.modalidad,
            servicios=[ServicioReservaResponse(**item) for item in reserva.servicios_detalle],
            id_direccion=reserva.id_direccion,
            subtotal=reserva.subtotal,
            costo_domicilio=reserva.costo_domicilio,
            total=reserva.total,
            moneda=reserva.moneda,
        )

        # Retorna respuesta estándar exitosa con código 201
        return ReservaResponse(
            mensaje="Reserva creada exitosamente",
            data=data,
            success=True,
        )

    # Error 404 cuando el servicio o la dirección indicada no existen
    except ServicioReservaNoEncontradoError as exc:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"mensaje": str(exc), "data": None, "success": False},
        )
    except DireccionNoEncontradaError as exc:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"mensaje": str(exc), "data": None, "success": False},
        )

    # Error 409 cuando hay choque de horario o falta tarifa configurada
    except HorarioNoDisponibleError as exc:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"mensaje": str(exc), "data": None, "success": False},
        )
    except TarifaNoConfiguradaError as exc:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"mensaje": str(exc), "data": None, "success": False},
        )

    # Error 400 para validaciones de datos, fecha pasada, cobertura o modalidad no disponible
    except (
        ValueError,
        FechaReservaInvalidaError,
        FueraDeCoberturaError,
        ModalidadReservaNoDisponibleError,
        ServicioReservaNoDisponibleError,
    ) as exc:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"mensaje": str(exc), "data": None, "success": False},
        )

    # Error 503 si ocurre un fallo en base de datos; se revierte la transacción activa
    except SQLAlchemyError:
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "mensaje": "No fue posible guardar la reserva en este momento",
                "data": None,
                "success": False,
            },
        )


@router.get(
    "/futuras",
    status_code=status.HTTP_200_OK,
    summary="Consultar citas futuras del cliente",
    description=(
        "Lista las citas futuras en estado Pendiente o Confirmada para el cliente "
        "autenticado mediante su token JWT, ordenadas cronológicamente."
    ),
    responses={
        200: {"description": "Consulta exitosa (con citas o lista vacía)"},
        401: {"description": "Autenticación requerida"},
        503: {"description": "Error al consultar la base de datos"},
    },
)
def consultar_citas_futuras(
    cliente_id: int = Depends(obtener_cliente_actual),
    db: Session = Depends(get_db),
):
    # 1. Consulta en MySQL las citas futuras del cliente identificado por el token JWT
    try:
        citas = reserva_service.listar_citas_futuras(db, cliente_id)
    except SQLAlchemyError:
        # 2. Si falla la base de datos durante el filtro/consulta, revierte y retorna 503
        db.rollback()
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={
                "mensaje": "No fue posible consultar las citas futuras en este momento",
                "data": None,
                "success": False,
            },
        )

    # 3. Caso sin citas futuras: retorna 200 con arreglo vacío y mensaje indicado por la HU-061
    if not citas:
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={
                "mensaje": "No tienes citas futuras programadas",
                "data": [],
                "success": True,
            },
        )

    # 4. Caso con citas futuras: retorna 200 con el listado ordenado cronológicamente
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "message": "Citas futuras consultadas",
            "data": citas,
            "success": True,
        },
    )