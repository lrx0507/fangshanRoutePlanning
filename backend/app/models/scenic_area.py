from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from app.database import Base

class ScenicArea(Base):
    """景区模型"""
    __tablename__ = "scenic_areas"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="景区名称")
    description = Column(Text, comment="景区描述")
    center_point = Column(Geometry("POINT", srid=4326), comment="中心点坐标")
    boundary = Column(Geometry("POLYGON", srid=4326), comment="景区边界")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    is_active = Column(Boolean, default=True, comment="是否启用")
    
    # 关联关系
    pois = relationship("POI", back_populates="scenic_area")
    featured_routes = relationship("FeaturedRoute", back_populates="scenic_area")
    
    def __repr__(self):
        return f"<ScenicArea(id={self.id}, name='{self.name}')>"
