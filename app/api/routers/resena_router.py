from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.api.schemas.resena_schema import ResenaCreate, ResenaResponse
from app.repositories.repositories.resena_repository import ResenaRepository
from app.services.services.resena_service import ResenaService
from database import get_db

router = APIRouter(prefix="/api/v1", tags=["Reseñas"])
security = HTTPBearer()


@router.post(
    "/resenas",
    response_model=ResenaResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Publicar reseña con validación",
)
def publicar_resena(
    resena_data: ResenaCreate,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    token = credentials.credentials
    repo = ResenaRepository(db)
    service = ResenaService(repo)
    return service.publicar_resena(
        id_cita=resena_data.id_cita,
        calificacion=resena_data.calificacion,
        comentario=resena_data.comentario,
        token=token,
    )