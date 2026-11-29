from fastapi import FastAPI
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

from database import engine
from app.domain.cliente import Cliente
from app.domain.models.admin_model import Administrador, RolAdministrador
from app.domain.models.direccion_model import Direccion
from app.domain.models.reserva_model import Reserva
from app.domain.models.fin_servicio_model import Viaje
from app.domain.models.empleado_model import Empleado
from app.domain.models.catalogo_model import Servicio
from app.domain.models.zona_model import Zona

from app.api.routers import cliente_router
from app.api.routers import admin_router
from app.api.routers import auth_router
from app.api.routers import catalogo_router
from app.api.routers import zona_router
from app.api.routers import logistica_router
from app.api.routers import citas_router
from app.api.routers import agenda_router
from app.api.routers import reservas_router
from app.api.routers import confirmacion_router
from app.api.routers import notificacion_router
from app.api.routers import resena_router
from app.api.routers import resena_promedio_router
from app.api.routers import alerta_cancelacion_router
from app.api.routers import alerta_logistica_router
from app.api.routers import alerta_asignacion_router
from app.api.routers import cancelacion_router
from app.api.routers import citas_futuras_router
from app.api.routers import direccion_router
from app.api.routers import empleado_citas_router
from app.api.routers import fin_servicio_router
from app.api.router import router as products_router
from app.api.parametrics_router import router as parametrics_router


app = FastAPI(
    title="SpaNails API",
    description="API REST de SpaNails con arquitectura de capas",
    version="1.0.0",
)


@app.on_event("startup")
def initialize_local_client_table():
    if engine.dialect.name == "sqlite":
        Cliente.__table__.create(bind=engine, checkfirst=True)
        RolAdministrador.__table__.create(bind=engine, checkfirst=True)
        Administrador.__table__.create(bind=engine, checkfirst=True)
        Servicio.__table__.create(bind=engine, checkfirst=True)
        Zona.__table__.create(bind=engine, checkfirst=True)

        with Session(bind=engine) as db:
            for role_id, name in ((1, "Gerente"), (2, "Recepcionista")):
                if db.get(RolAdministrador, role_id) is None:
                    db.add(RolAdministrador(id_rol=role_id, nombre=name))
            db.commit()

        with engine.begin() as connection:
            for table in ("clientes", "administradores"):
                columns = {
                    column["name"]
                    for column in inspect(connection).get_columns(table)
                }
                if "activo" not in columns:
                    connection.execute(
                        text(
                            f"ALTER TABLE {table} "
                            "ADD COLUMN activo BOOLEAN NOT NULL DEFAULT 1"
                        )
                    )

    Empleado.__table__.create(bind=engine, checkfirst=True)
    Viaje.__table__.create(bind=engine, checkfirst=True)


@app.exception_handler(RequestValidationError)
async def handle_request_validation_error(request, exc):
    if (
        request.url.path == "/api/v1/catalogo/servicios"
        and request.method == "POST"
    ):
        mensajes_campos = {
            "precio": (
                "El precio es obligatorio.",
                "El precio debe ser un valor numérico mayor a cero.",
            ),
            "duracion_minutos": (
                "La duración es obligatoria.",
                "La duración debe ser un número entero mayor a cero.",
            ),
        }
        for error in exc.errors():
            location = tuple(error.get("loc", ()))
            if len(location) == 2 and location[0] == "body":
                mensajes = mensajes_campos.get(location[1])
                if mensajes:
                    message = mensajes[0] if error.get("type") == "missing" else mensajes[1]
                    return JSONResponse(
                        status_code=400,
                        content={
                            "mensaje": message,
                            "data": None,
                            "success": False,
                        },
                    )

    if request.url.path == "/api/v1/zonas" and request.method == "POST":
        for error in exc.errors():
            if tuple(error.get("loc", ())) == ("body", "nombre_zona"):
                message = (
                    "El nombre de la zona es obligatorio."
                    if error.get("type") == "missing"
                    else "El nombre de la zona no puede estar vacío"
                )
                return JSONResponse(
                    status_code=400,
                    content={
                        "mensaje": message,
                        "data": None,
                        "success": False,
                    },
                )

    invalid_client_email = (
        request.url.path == "/api/v1/usuarios/clientes"
        and any(
            tuple(error.get("loc", ())) == ("body", "email")
            and error.get("type") == "value_error"
            for error in exc.errors()
        )
    )
    if invalid_client_email:
        return JSONResponse(
            status_code=400,
            content={
                "mensaje": "Formato de correo electrónico no válido.",
                "data": None,
                "success": False,
            },
        )

    missing_login_password = (
        request.url.path == "/api/v1/usuarios/login"
        and any(
            tuple(error.get("loc", ())) == ("body", "password")
            and error.get("type") in {"missing", "value_error"}
            for error in exc.errors()
        )
    )
    if missing_login_password:
        return JSONResponse(
            status_code=400,
            content={
                "mensaje": "La contraseña es obligatoria para iniciar sesión.",
                "data": None,
                "success": False,
            },
        )

    return await request_validation_exception_handler(request, exc)


# Registro de Routers
app.include_router(cliente_router.router)
app.include_router(admin_router.router)
app.include_router(auth_router.router)
app.include_router(catalogo_router.router)
app.include_router(zona_router.router)
app.include_router(logistica_router.router)
app.include_router(citas_router.router)
app.include_router(agenda_router.router)
app.include_router(reservas_router.router)
app.include_router(confirmacion_router.router)
app.include_router(notificacion_router.router)
app.include_router(resena_router.router)
app.include_router(resena_promedio_router.router)
app.include_router(alerta_cancelacion_router.router)
app.include_router(alerta_logistica_router.router)
app.include_router(alerta_asignacion_router.router)
app.include_router(cancelacion_router.router)
app.include_router(citas_futuras_router.router)
app.include_router(direccion_router.router)
app.include_router(empleado_citas_router.router)
app.include_router(fin_servicio_router.router)
app.include_router(products_router)
app.include_router(parametrics_router)


@app.get("/")
def root():
    return {"message": "SpaNails API funcionando"}


@app.get("/health")
def health():
    return {"status": "ok", "version": "1.0.0"}