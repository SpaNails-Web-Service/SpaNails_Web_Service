from typing import Optional
from pydantic import BaseModel


class ResenaCreate(BaseModel):
    id_cita: int
    calificacion: int
    comentario: Optional[str] = None


class ResenaDataResponse(BaseModel):
    id_resena: int
    calificacion: int


class ResenaResponse(BaseModel):
    message: str
    data: Optional[ResenaDataResponse] = None
    success: bool