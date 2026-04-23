from sqlalchemy import Column, Integer, String, DECIMAL, Boolean
from geoalchemy2 import Geometry
from app.database import Base

class RoadNetwork(Base):
    """路网数据模型"""
    __tablename__ = "road_network"
    
    id = Column(Integer, primary_key=True, index=True)
    start_point = Column(Geometry("POINT", srid=4326), nullable=False, comment="起始点坐标")
    end_point = Column(Geometry("POINT", srid=4326), nullable=False, comment="结束点坐标")
    line_geometry = Column(Geometry("LINESTRING", srid=4326), nullable=False, comment="线段几何")
    distance = Column(DECIMAL(10, 2), comment="距离(米)")
    avg_slope = Column(DECIMAL(5, 2), comment="平均坡度(百分比)")
    max_slope = Column(DECIMAL(5, 2), comment="最大坡度(百分比)")
    road_type = Column(String(20), comment="道路类型")
    surface_type = Column(String(20), comment="路面类型")
    difficulty = Column(Integer, default=1, comment="难度等级(1-5)")
    is_active = Column(Boolean, default=True, comment="是否启用")
    
    def __repr__(self):
        return f"<RoadNetwork(id={self.id}, distance={self.distance}, avg_slope={self.avg_slope})>"
