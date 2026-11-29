from datetime import datetime

from pydantic import BaseModel, Field
from typing import Optional, Any

class ViajeFinalizarCreate(BaseModel):
    resultsado: str = Field(..., description="Resultado del servicio (ej. Entregado, No entregado)")
    observaciones: Optional[str] = Field(None, max_length=255, description="Detalles adicionales del servicio")

class ViajeRespuesta(BaseModel):
    mensaje: str
    data: Optional[Any] = None
    success: bool

class UbicacionInicial(BaseModel):
    latitud: float = Field(..., ge=-90, le=90, description="Latitud inicial")
    longitud: float = Field(..., ge=-180, le=180, description="Longitud inicial")


class ViajeIniciarCreate(BaseModel):
    id_reserva: int = Field(..., gt=0, description="Identificador de la reserva")
    ubicacion_inicial: Optional[UbicacionInicial] = Field(
        default=None, description="Coordenadas iniciales opcionales"
    )


class ViajeInicioData(BaseModel):
    id_viaje: int
    id_reserva: int
    estado: str
    fecha_hora_inicio: datetime
    responsable: str


class ViajeInicioRespuesta(BaseModel):
    mensaje: str
    data: Optional[ViajeInicioData] = None
    success: bool

