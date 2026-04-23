from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class POICreate(BaseModel):
    """POI创建模型"""
    name: str = Field(..., description="POI名称", max_length=100)
    type: str = Field(..., description="POI类型", max_length=50)
    description: Optional[str] = Field(None, description="描述")
    lng: float = Field(..., description="经度", ge=-180, le=180)
    lat: float = Field(..., description="纬度", ge=-90, le=90)
    elevation: Optional[float] = Field(None, description="海拔高度(米)")
    facilities: Optional[str] = Field(None, description="设施信息(JSON格式)")
    image_url: Optional[str] = Field(None, description="图片URL")
    scenic_area_id: int = Field(..., description="所属景区ID")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "方山观景台",
                "type": "viewpoint",
                "description": "可观赏周边山景的观景台",
                "lng": 118.7244,
                "lat": 31.9527,
                "elevation": 208.1,
                "scenic_area_id": 1
            }
        }

class POIUpdate(BaseModel):
    """POI更新模型"""
    name: Optional[str] = Field(None, description="POI名称", max_length=100)
    type: Optional[str] = Field(None, description="POI类型", max_length=50)
    description: Optional[str] = Field(None, description="描述")
    lng: Optional[float] = Field(None, description="经度", ge=-180, le=180)
    lat: Optional[float] = Field(None, description="纬度", ge=-90, le=90)
    elevation: Optional[float] = Field(None, description="海拔高度(米)")
    facilities: Optional[str] = Field(None, description="设施信息(JSON格式)")
    image_url: Optional[str] = Field(None, description="图片URL")
    is_active: Optional[bool] = Field(None, description="是否启用")

class POIResponse(BaseModel):
    """POI响应模型"""
    id: int = Field(..., description="POI ID")
    name: str = Field(..., description="POI名称")
    type: str = Field(..., description="POI类型")
    description: Optional[str] = Field(None, description="描述")
    lng: float = Field(..., description="经度")
    lat: float = Field(..., description="纬度")
    elevation: Optional[float] = Field(None, description="海拔高度(米)")
    facilities: Optional[str] = Field(None, description="设施信息")
    image_url: Optional[str] = Field(None, description="图片URL")
    is_active: bool = Field(..., description="是否启用")
    created_at: datetime = Field(..., description="创建时间")
    
    class Config:
        from_attributes = True

class POIListResponse(BaseModel):
    """POI列表响应模型"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="响应消息")
    data: List[POIResponse] = Field(..., description="POI列表")
    total: int = Field(..., description="总数量")
