from pydantic import BaseModel, Field
from typing import List, Optional


class EventIn(BaseModel):
    created_at_ms: int = Field(..., description="Unix time in ms")
    lat: float
    lon: float
    probability: float = Field(..., ge=0.0, le=1.0)
    frame_id: int


class UploadResponse(BaseModel):
    stored: int


class IncidentOut(BaseModel):
    incident_id: int
    count: int
    center_lat: float
    center_lon: float
    first_time_ms: int
    last_time_ms: int
    max_probability: float


class IncidentsResponse(BaseModel):
    eps_m: float
    min_samples: int
    points_total: int
    points_used: int
    incidents: List[IncidentOut]
    noise_points: int