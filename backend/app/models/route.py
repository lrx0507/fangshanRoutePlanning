from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from app.database import Base

class FeaturedRoute(Base):
    """特色路线模型"""
    __tablename__ = "featured_routes"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="路线名称")
    description = Column(Text, comment="路线描述")
    # 新增字段
    start_point = Column(Geometry(geometry_type='POINT', srid=4326))
    end_point = Column(Geometry(geometry_type='POINT', srid=4326))
    
    total_distance = Column(DECIMAL(10, 2), comment="总距离(米)")
    total_ascent = Column(DECIMAL(8, 2), comment="总爬升(米)")
    total_descent = Column(DECIMAL(8, 2), comment="总下降(米)")
    difficulty_level = Column(Integer, default=1, comment="难度等级(1-5)")
    estimated_time = Column(Integer, comment="预计时间(分钟)")
    tags = Column(Text, comment="标签(JSON格式)")
    cover_image = Column(String(255), comment="封面图片URL")
    scenic_area_id = Column(Integer, ForeignKey("scenic_areas.id"), comment="所属景区ID")
    created_by = Column(Integer, ForeignKey("admins.id"), comment="创建者ID")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    is_active = Column(Boolean, default=True, comment="是否启用")
    
    # 关联关系
    scenic_area = relationship("ScenicArea", back_populates="featured_routes")
    route_points = relationship("RoutePoint", back_populates="route", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<FeaturedRoute(id={self.id}, name='{self.name}')>"

class RoutePoint(Base):
    """路线坐标点模型"""
    __tablename__ = "route_points"
    
    id = Column(Integer, primary_key=True, index=True)
    route_id = Column(Integer, ForeignKey("featured_routes.id"), nullable=False, comment="所属路线ID")
    point_order = Column(Integer, nullable=False, comment="点的顺序")
    location = Column(Geometry("POINT", srid=4326), nullable=False, comment="位置坐标")
    elevation = Column(DECIMAL(8, 2), comment="海拔高度(米)")
    slope_gradient = Column(DECIMAL(5, 2), comment="坡度百分比")
    cumulative_distance = Column(DECIMAL(10, 2), comment="累计距离(米)")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    # 关联关系
    route = relationship("FeaturedRoute", back_populates="route_points")
    
    def __repr__(self):
        return f"<RoutePoint(id={self.id}, route_id={self.route_id}, order={self.point_order})>"
