from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.database import engine, Base
from app.routers import auth, pois, routes, planning, admin
from app.core.config import settings

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时创建数据库表
    Base.metadata.create_all(bind=engine)
    yield
    # 关闭时清理资源

app = FastAPI(
    title=settings.APP_NAME,
    description="南京方山徒步路径规划与坡度分析系统API",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(pois.router, prefix="/api/pois", tags=["POI管理"])
app.include_router(routes.router, prefix="/api/routes", tags=["路线管理"])
app.include_router(planning.router, prefix="/api/planning", tags=["路径规划"])
app.include_router(admin.router, prefix="/api/admin", tags=["后台管理"])

@app.get("/")
async def root():
    return {
        "message": "南京方山徒步路径规划与坡度分析系统API",
        "version": settings.APP_VERSION,
        "status": "运行中"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
