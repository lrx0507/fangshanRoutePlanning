from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "方山徒步路径规划系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 数据库配置 ✅ 已全部改成你现在的数据库
    DATABASE_URL: str = "postgresql://samuel:123456@localhost:5432/grad_project_db"
    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "grad_project_db"
    DATABASE_USER: str = "samuel"
    DATABASE_PASSWORD: str = "123456"
    
    # JWT配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # 天地图API配置
    TIANDITU_API_KEY: str = ""
    
    # CORS配置
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:8080,http://localhost:5173,http://192.168.0.112:5173"
    
    # 路径规划配置
    MAX_PLANNING_DISTANCE: float = 20000.0  # 最大规划距离(米)
    ELEVATION_SAMPLE_INTERVAL: float = 50.0  # 高程采样间隔(米)
    SLOPE_COLOR_THRESHOLDS: List[float] = [5.0, 10.0, 15.0, 20.0, 30.0]  # 坡度着色阈值(百分比)
    
    # 方山地理范围
    FANGSHAN_BOUNDS: dict = {
         "min_lng": 118.860,   # 西界
        "max_lng": 118.885,   # 东界
        "min_lat": 31.885,    # 南界
        "max_lat": 31.915     # 北界
    }
    
    class Config:
        env_file = ".env"

settings = Settings()