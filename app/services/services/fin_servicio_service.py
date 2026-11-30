from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.api.schemas.fin_servicio_schema import (
    ViajeFinalizarCreate,
    ViajeIniciarCreate,
)
from app.domain.models.fin_servicio_model import Viaje
from app.repositories.repositories.fin_servicio_repository import ViajeRepository

ZONA_HORARIA_COLOMBIA = timezone(timedelta(hours=-5))


class ViajeService:
    def __init__(self, repository: ViajeRepository):
        self.repository = repository

    def iniciar_viaje(
        self,
        db: Session,
        datos: ViajeIniciarCreate,
        administrador_id: int,
    ) -> dict:
        reserva = self.repository.find_reserva_by_id(db, datos.id_reserva)
        if reserva is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Reserva no encontrada",
            )

        estado = (reserva.estado or "").strip().casefold()
        modalidad = (reserva.modalidad or "").strip().casefold()
        if estado != "confirmada" or modalidad != "a domicilio":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La reserva no está en un estado válido para iniciar el viaje",
            )

        viaje_activo = self.repository.find_active_by_reserva(
            db, datos.id_reserva
        )
        if viaje_activo is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un viaje activo para esta reserva",
            )

        fecha_inicio = datetime.now(ZONA_HORARIA_COLOMBIA)
        ubicacion = datos.ubicacion_inicial

        viaje = Viaje(
            id_reserva=reserva.id_reserva,
            domiciliario_id=None,
            iniciado_por_id=administrador_id,
            estado="En camino",
            fecha_hora_inicio=fecha_inicio,
            latitud_inicio=ubicacion.latitud if ubicacion else None,
            longitud_inicio=ubicacion.longitud if ubicacion else None,
        )
        viaje = self.repository.create_and_save(db, viaje)

        return {
            "mensaje": "Viaje logístico iniciado exitosamente",
            "data": {
                "id_viaje": viaje.id,
                "id_reserva": viaje.id_reserva,
                "estado": viaje.estado,
                "fecha_hora_inicio": fecha_inicio.isoformat(),
                "responsable": "Administrador logístico",
            },
            "success": True,
        }

    def obtener_rastreo(
        self, db: Session, id_viaje: int, usuario_actual: dict
    ) -> dict:
        viaje = self.repository.find_by_id(db, id_viaje)
        if not viaje:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "mensaje": "El viaje especificado no existe",
                    "data": None,
                    "success": False,
                },
            )

        roles = usuario_actual.get("roles", [])
        es_admin = any(
            str(rol).strip().lower()
            in {"administrador", "admin", "admin_logistico"}
            for rol in roles
        )
        es_asignado = viaje.domiciliario_id == usuario_actual.get("id")
        if not es_admin and not es_asignado:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail={
                    "mensaje": "No cuenta con los permisos para consultar el rastreo de este viaje",
                    "data": None,
                    "success": False,
                },
            )

        ultima_ubicacion = getattr(viaje, "ultima_ubicacion", None) or getattr(
            viaje, "ubicacion_actual", None
        )
        if ultima_ubicacion is None and (
            getattr(viaje, "latitud_actual", None) is not None
            or getattr(viaje, "longitud_actual", None) is not None
        ):
            ultima_ubicacion = {
                "latitud": getattr(viaje, "latitud_actual", None),
                "longitud": getattr(viaje, "longitud_actual", None),
            }

        fecha_fin = getattr(viaje, "fecha_hora_fin", None)
        fecha_inicio = getattr(viaje, "fecha_hora_inicio", None)

        return {
            "id_viaje": viaje.id,
            "id_reserva": viaje.id_reserva,
            "estado": viaje.estado,
            "fecha_hora_inicio": (
                fecha_inicio.isoformat() if fecha_inicio else None
            ),
            "fecha_hora_fin": fecha_fin.isoformat() if fecha_fin else None,
            "ultima_ubicacion": ultima_ubicacion,
        }

    def finalizar_viaje(
        self,
        db: Session,
        id_viaje: int,
        datos: ViajeFinalizarCreate,
        usuario_actual: dict,
    ):
        viaje = self.repository.find_by_id(db, id_viaje)
        if not viaje:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El viaje especificado no existe",
            )

        if viaje.estado == "Finalizado":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail={
                    "mensaje": "El viaje ya se encuentra finalizado",
                    "data": None,
                    "success": False,
                },
            )

        es_admin = "Administrador" in usuario_actual.get("roles", [])
        es_asignado = viaje.domiciliario_id == usuario_actual.get("id")

        if not es_admin and not es_asignado:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No cuenta con los permisos para finalizar este viaje",
            )

        fecha_actual = datetime.now(ZONA_HORARIA_COLOMBIA)
        viaje.estado = "Finalizado"
        viaje.resultado = datos.resultado
        viaje.observaciones = datos.observaciones
        viaje.fecha_hora_fin = fecha_actual

        viaje_actualizado = self.repository.update_and_save(db, viaje)
        return {
            "mensaje": "Servicio logístico finalizado exitosamente",
            "data": {
                "id_viaje": viaje_actualizado.id,
                "id_reserva": viaje_actualizado.id_reserva,
                "estado": viaje_actualizado.estado,
                "resultado": viaje_actualizado.resultado,
                "fecha_hora_fin": viaje_actualizado.fecha_hora_fin.isoformat(),
            },
            "success": True,
        }