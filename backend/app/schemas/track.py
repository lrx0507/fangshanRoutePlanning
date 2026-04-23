from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class TrackSamplePointResponse(BaseModel):
    id: int
    sequence: int
    lat: float
    lng: float
    elevation: Optional[float] = None
    slope: Optional[float] = None
    distance_from_start: Optional[float] = None
    
    class Config:
        from_attributes = True

class TrackCreate(BaseModel):
    start_lat: float
    start_lng: float
    end_lat: float
    end_lng: float
    planning_strategy: str  # "shortest" or "gentlest_slope"
    notes: Optional[str] = None

class TrackResponse(BaseModel):
    id: int
    start_lat: float
    start_lng: float
    end_lat: float
    end_lng: float
    planning_strategy: str
    total_distance: Optional[float] = None
    total_ascent: Optional[float] = None
    total_descent: Optional[float] = None
    max_slope: Optional[float] = None
    estimated_time: Optional[int] = None
    difficulty_level: Optional[int] = None
    notes: Optional[str] = None
    user_id: Optional[int] = None
    created_at: datetime
    sample_points: List[TrackSamplePointResponse] = []
    
    class Config:
        from_attributes = True

class TrackListResponse(BaseModel):
    data: List[TrackResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
