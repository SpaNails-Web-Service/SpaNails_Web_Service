from fastapi import HTTPException, status

from app.repositories.repositories.resena_repository import ResenaRepository


class ResenaService:
    def __init__(self, repository: ResenaRepository):
        self.repository = repository

    def publicar_resena(
        self,
        id_cita: int,
        calificacion: int,
        comentario: str,
        token: str | None = None,
    ):
        # 1. Validar rango de calificación (Caso 4 -> 400 Bad Request)
        if not (1 <= calificacion <= 5):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "mensaje": "La calificación debe estar entre 1 y 5 estrellas",
                    "data": None,
                    "success": False,
                },
            )

        # 2. Validar existencia de la cita en la base de datos
        cita = self.repository.obtener_cita_por_id(id_cita)
        if cita is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "mensaje": "La cita indicada no existe",
                    "data": None,
                    "success": False,
                },
            )

        # 3. Validar estado real de la cita (Caso 2 -> 400 Bad Request si no está completada)
        estado_raw = cita.estado if hasattr(cita, "estado") else cita.get("estado", "")
        estado_normalizado = (estado_raw or "").strip().lower()

        if estado_normalizado not in {
            "finalizado",
            "completado",
            "finalizada",
            "completada",
        }:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "mensaje": "No es posible reseñar un servicio que no ha sido completado",
                    "data": None,
                    "success": False,
                },
            )

        resena = self.repository.guardar_resena(id_cita, calificacion, comentario)

        return {
            "message": "Reseña publicada con éxito",
            "data": {
                "id_resena": resena["id_resena"],
                "calificacion": resena["calificacion"],
            },
            "success": True,
        }