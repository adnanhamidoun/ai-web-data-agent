from pydantic import BaseModel, Field


class PartidoLaLiga(BaseModel):
    equipo_local: str = Field(..., description="Nombre del equipo local.")
    equipo_visitante: str = Field(..., description="Nombre del equipo visitante.")
    fecha: str = Field(..., description="Fecha del partido, por ejemplo 17/05/2026.")
    hora: str = Field(..., description="Hora del partido, por ejemplo 21:00 o Por determinar.")
    canal_tv: str = Field(..., description="Canal de TV o No disponible.")

