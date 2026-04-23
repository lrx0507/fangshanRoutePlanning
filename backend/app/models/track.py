from sqlalchemy import Column, Integer, String, DECIMAL, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from geoalchemy2 import Geometry
from app.database import Base

class UserTrack(Base):
    """用户规划轨迹模型"""
    __tablename__ = "user_tracks"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), comment="用户ID")
    start_point = Column(Geometry("POINT", srid=4326), nullable=False, comment="起点坐标")
    end_point = Column(Geometry("POINT", srid=4326), nullable=False, comment="终点坐标")
    planning_strategy = Column(String(20), nullable=False, comment="规划策略")
    track_geometry = Column(Geometry("LINESTRING", srid=4326), nullable=False, comment="轨迹几何")
    total_distance = Column(DECIMAL(10, 2), comment="总距离(米)")
    total_ascent = Column(DECIMAL(8, 2), comment="总爬升(米)")
    total_descent = Column(DECIMAL(8, 2), comment="总下降(米)")
    max_slope = Column(DECIMAL(5, 2), comment="最大坡度(百分比)")
    avg_slope = Column(DECIMAL(5, 2), comment="平均坡度(百分比)")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    # 关联关系
    user = relationship("User", back_populates="tracks")
    sample_points = relationship("TrackSamplePoint", back_populates="track", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<UserTrack(id={self.id}, user_id={self.user_id}, strategy='{self.planning_strategy}')>"

class TrackSamplePoint(Base):
    """轨迹采样点模型"""
    __tablename__ = "track_sample_points"
    
    id = Column(Integer, primary_key=True, index=True)
    track_id = Column(Integer, ForeignKey("user_tracks.id"), nullable=False, comment="所属轨迹ID")
    point_order = Column(Integer, nullable=False, comment="点的顺序")
    location = Column(Geometry("POINT", srid=4326), nullable=False, comment="位置坐标")
    elevation = Column(DECIMAL(8, 2), comment="海拔高度(米)")
    slope_gradient = Column(DECIMAL(5, 2), comment="坡度百分比")
    cumulative_distance = Column(DECIMAL(10, 2), comment="累计距离(米)")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    # 关联关系
    track = relationship("UserTrack", back_populates="sample_points")
    
    def __repr__(self):
        return f"<TrackSamplePoint(id={self.id}, track_id={self.track_id}, order={self.point_order})>"
