from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class PlanningStrategy(str, Enum):
    """路径规划策略枚举"""
    SHORTEST = "shortest"
    GENTLEST_SLOPE = "gentlest_slope"

class PlanningRequest(BaseModel):
    """路径规划请求模型"""
    start_lng: float = Field(..., description="起点经度", ge=-180, le=180)
    start_lat: float = Field(..., description="起点纬度", ge=-90, le=90)
    end_lng: float = Field(..., description="终点经度", ge=-180, le=180)
    end_lat: float = Field(..., description="终点纬度", ge=-90, le=90)
    strategy: PlanningStrategy = Field(..., description="规划策略")
    
    class Config:
        json_schema_extra = {
            "example": {
                "start_lng": 118.7220,
                "start_lat": 31.9500,
                "end_lng": 118.7244,
                "end_lat": 31.9527,
                "strategy": "shortest"
            }
        }

class PathPoint(BaseModel):
    """路径点模型"""
    lng: float = Field(..., description="经度")
    lat: float = Field(..., description="纬度")
    elevation: Optional[float] = Field(None, description="海拔高度(米)")
    slope: Optional[float] = Field(None, description="坡度百分比")
    cumulative_distance: float = Field(..., description="累计距离(米)")
    slope_color: Optional[str] = Field(None, description="坡度颜色代码")

class PlanningResponse(BaseModel):
    """路径规划响应模型"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="响应消息")
    data: Optional[Dict[str, Any]] = Field(None, description="路径数据")
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "message": "路径规划成功",
                "data": {
                    "strategy": "shortest",
                    "path_points": [
                        {
                            "lng": 118.7220,
                            "lat": 31.9500,
                            "elevation": 45.2,
                            "slope": 5.5,
                            "cumulative_distance": 0,
                            "slope_color": "#7FFF00"
                        }
                    ],
                    "total_distance": 1250.5,
                    "total_ascent": 163.2,
                    "total_descent": 25.8,
                    "max_slope": 18.5,
                    "avg_slope": 8.2,
                    "estimated_time": 25,
                    "difficulty_level": 3
                }
            }
        }

class NearestPOIRequest(BaseModel):
    """最近POI查询请求"""
    lng: float = Field(..., description="查询点经度", ge=-180, le=180)
    lat: float = Field(..., description="查询点纬度", ge=-90, le=90)
    max_distance: float = Field(1000, description="最大查询距离(米)", gt=0, le=5000)
    poi_type: Optional[str] = Field(None, description="POI类型过滤")

class NearestPOIResponse(BaseModel):
    """最近POI响应模型"""
    id: int = Field(..., description="POI ID")
    name: str = Field(..., description="POI名称")
    type: str = Field(..., description="POI类型")
    lng: float = Field(..., description="经度")
    lat: float = Field(..., description="纬度")
    elevation: Optional[float] = Field(None, description="海拔高度")
    distance: float = Field(..., description="距离(米)")

class ElevationProfileRequest(BaseModel):
    """高程剖面请求"""
    path_points: List[Dict[str, float]] = Field(..., description="路径点列表")
    
class ElevationProfileResponse(BaseModel):
    """高程剖面响应"""
    profile_data: List[Dict[str, float]] = Field(..., description="剖面数据")
    total_distance: float = Field(..., description="总距离")
    total_ascent: float = Field(..., description="总爬升")
    total_descent: float = Field(..., description="总下降")
