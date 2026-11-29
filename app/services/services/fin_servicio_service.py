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