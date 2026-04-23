from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class RoutePointResponse(BaseModel):
    id: int
    sequence: int
    lat: float
    lng: float
    elevation: Optional[float] = None
    distance_from_start: Optional[float] = None
    
    class Config:
        from_attributes = True

class FeaturedRouteCreate(BaseModel):
    name: str
    description: Optional[str] = None
    difficulty_level: int = 1  # 1-5
    estimated_time: Optional[int] = None  # minutes
    route_type: Optional[str] = "hiking"
    highlights: Optional[str] = None
    best_season: Optional[str] = None
    is_active: bool = True
    scenic_area_id: Optional[int] = None

class FeaturedRouteUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    difficulty_level: Optional[int] = None
    estimated_time: Optional[int] = None
    route_type: Optional[str] = None
    highlights: Optional[str] = None
    best_season: Optional[str] = None
    is_active: Optional[bool] = None

class FeaturedRouteResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None

    # 新增：起点终点坐标
    start_lng: Optional[float] = None
    start_lat: Optional[float] = None
    end_lng: Optional[float] = None
    end_lat: Optional[float] = None
    

    difficulty_level: int
    estimated_time: Optional[int] = None
    total_distance: Optional[float] = None
    total_ascent: Optional[float] = None
    total_descent: Optional[float] = None
    max_elevation: Optional[float] = None
    min_elevation: Optional[float] = None
    route_type: Optional[str] = None
    highlights: Optional[str] = None
    best_season: Optional[str] = None
    is_active: bool
    scenic_area_id: Optional[int] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    points: List[RoutePointResponse] = []
    
    class Config:
        from_attributes = True

class FeaturedRouteListResponse(BaseModel):
    data: List[FeaturedRouteResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
