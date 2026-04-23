from sqlalchemy import Column, Integer, String, DECIMAL
from geoalchemy2 import Geometry
from app.database import Base

class ElevationData(Base):
    """DEM高程数据模型"""
    __tablename__ = "elevation_data"
    
    id = Column(Integer, primary_key=True, index=True)
    location = Column(Geometry("POINT", srid=4326), nullable=False, comment="位置坐标")
    elevation = Column(DECIMAL(8, 2), nullable=False, comment="海拔高度(米)")
    data_source = Column(String(50), default="ASTER_GDEM_V3", comment="数据源")
    
    def __repr__(self):
        return f"<ElevationData(id={self.id}, elevation={self.elevation})>"

class SlopeData(Base):
    """坡度数据模型"""
    __tablename__ = "slope_data"
    
    id = Column(Integer, primary_key=True, index=True)
    location = Column(Geometry("POINT", srid=4326), nullable=False, comment="位置坐标")
    slope_gradient = Column(DECIMAL(5, 2), nullable=False, comment="坡度百分比")
    aspect = Column(DECIMAL(5, 2), comment="坡向(度)")
    data_source = Column(String(50), default="CALCULATED_FROM_DEM", comment="数据源")
    
    def __repr__(self):
        return f"<SlopeData(id={self.id}, slope={self.slope_gradient}%)>"
