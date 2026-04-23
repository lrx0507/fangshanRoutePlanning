from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from app.database import Base

class POI(Base):
    """POI兴趣点模型"""
    __tablename__ = "pois"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="POI名称")
    type = Column(String(50), nullable=False, comment="POI类型")
    description = Column(Text, comment="描述")
    location = Column(Geometry("POINT", srid=4326), nullable=False, comment="位置坐标")
    elevation = Column(DECIMAL(8, 2), comment="海拔高度(米)")
    scenic_area_id = Column(Integer, ForeignKey("scenic_areas.id"), comment="所属景区ID")
    facilities = Column(Text, comment="设施信息(JSON格式)")
    image_url = Column(String(255), comment="图片URL")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    is_active = Column(Boolean, default=True, comment="是否启用")
    
    # 关联关系
    scenic_area = relationship("ScenicArea", back_populates="pois")
    
    def __repr__(self):
        return f"<POI(id={self.id}, name='{self.name}', type='{self.type}')>"
