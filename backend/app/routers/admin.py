from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from app.database import get_db
from app.routers.auth import get_current_user
from app.models.poi import POI
from app.models.route import FeaturedRoute
from app.models.track import UserTrack
from app.schemas.poi import POICreate, POIUpdate
from pydantic import BaseModel  # 你已经有了就不用加

# 定义请求模型（如果还没有的话）
class POICreateRequest(BaseModel):
    name: str
    type: str
    lng: float
    lat: float
    elevation: float = None
    description: str = ""
    image_url: str = ""
    facilities: str = ""
    scenic_area_id: int = 1

router = APIRouter()

def verify_admin_permission(current_user):
    """验证管理员权限"""
    if current_user["type"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user["user"]

@router.get("/dashboard")
async def get_dashboard_stats(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取管理后台仪表板统计"""
    admin = verify_admin_permission(current_user)
    
    try:
        # 获取基础统计数据
        poi_count = db.query(POI).filter(POI.is_active == True).count()
        route_count = db.query(FeaturedRoute).filter(FeaturedRoute.is_active == True).count()
        track_count = db.query(UserTrack).count()
        
        # 获取本月新增轨迹数
        monthly_tracks = db.execute(text("""
            SELECT COUNT(*) FROM user_tracks 
            WHERE created_at >= DATE_TRUNC('month', CURRENT_DATE)
        """)).scalar()
        
        # 获取最受欢迎的POI类型
        popular_poi_types = db.execute(text("""
            SELECT type, COUNT(*) as count 
            FROM pois 
            WHERE is_active = true 
            GROUP BY type 
            ORDER BY count DESC 
            LIMIT 5
        """)).fetchall()
        
        # 获取规划策略使用统计
        strategy_stats = db.execute(text("""
            SELECT planning_strategy, COUNT(*) as count
            FROM user_tracks
            GROUP BY planning_strategy
            ORDER BY count DESC
        """)).fetchall()
        
        return {
            "success": True,
            "data": {
                "poi_count": poi_count,
                "route_count": route_count,
                "track_count": track_count,
                "monthly_tracks": monthly_tracks,
                "popular_poi_types": [
                    {"type": row.type, "count": row.count} 
                    for row in popular_poi_types
                ],
                "strategy_stats": [
                    {"strategy": row.planning_strategy, "count": row.count}
                    for row in strategy_stats
                ]
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"统计数据获取失败: {str(e)}")

@router.post("/pois", status_code=status.HTTP_201_CREATED)
async def create_poi(
    poi_data: POICreate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建POI"""
    admin = verify_admin_permission(current_user)
    
    try:
        # 🔥 修复：创建时直接带 location，不然后端报非空约束
        poi = POI(
            name=poi_data.name,
            type=poi_data.type,
            description=poi_data.description,
            elevation=poi_data.elevation,
            scenic_area_id=poi_data.scenic_area_id,
            facilities=poi_data.facilities,
            image_url=poi_data.image_url,
            # ✅ 关键修复：创建时直接赋值 location，避免 NULL
            location=text(f"ST_SetSRID(ST_MakePoint({poi_data.lng}, {poi_data.lat}), 4326)")
        )
        
        # 先添加再提交
        db.add(poi)
        db.commit()
        db.refresh(poi)
        
        return {
            "success": True,
            "message": "POI创建成功",
            "poi_id": poi.id
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"POI创建失败: {str(e)}")
@router.put("/pois/{poi_id}")
async def update_poi(
    poi_id: int,
    poi_data: POIUpdate,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新POI"""
    admin = verify_admin_permission(current_user)
    
    try:
        poi = db.query(POI).filter(POI.id == poi_id).first()
        if not poi:
            raise HTTPException(status_code=404, detail="POI不存在")
        
        # 更新字段
        update_data = poi_data.dict(exclude_unset=True)
        lng, lat = update_data.pop('lng', None), update_data.pop('lat', None)
        
        for field, value in update_data.items():
            setattr(poi, field, value)
        
        # 更新坐标
        if lng is not None and lat is not None:
            db.execute(text("""
                UPDATE pois SET location = ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)
                WHERE id = :poi_id
            """), {"lng": lng, "lat": lat, "poi_id": poi_id})
        
        db.commit()
        
        return {
            "success": True,
            "message": "POI更新成功"
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"POI更新失败: {str(e)}")

@router.delete("/pois/{poi_id}")
async def delete_poi(
    poi_id: int,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除POI【真删除】"""
    admin = verify_admin_permission(current_user)
    
    try:
        poi = db.query(POI).filter(POI.id == poi_id).first()
        if not poi:
            raise HTTPException(status_code=404, detail="POI不存在")
        
        # ✅ 真删除：直接从数据库删除
        db.delete(poi)
        db.commit()
        
        return {
            "success": True,
            "message": "POI已永久删除"
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"POI删除失败: {str(e)}")
@router.get("/tracks")
async def get_user_tracks(
    page: int = 1,
    page_size: int = 20,
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户轨迹列表"""
    admin = verify_admin_permission(current_user)
    
    try:
        offset = (page - 1) * page_size
        
        tracks = db.query(UserTrack).offset(offset).limit(page_size).all()
        total = db.query(UserTrack).count()
        
        track_list = []
        for track in tracks:
            # 获取起终点坐标
            start_coords = db.execute(text("""
                SELECT ST_X(start_point), ST_Y(start_point) 
                FROM user_tracks WHERE id = :id
            """), {"id": track.id}).fetchone()
            
            end_coords = db.execute(text("""
                SELECT ST_X(end_point), ST_Y(end_point) 
                FROM user_tracks WHERE id = :id
            """), {"id": track.id}).fetchone()
            
            track_data = {
                "id": track.id,
                "user_id": track.user_id,
                "start_point": {
                    "lng": float(start_coords[0]) if start_coords else 0,
                    "lat": float(start_coords[1]) if start_coords else 0
                },
                "end_point": {
                    "lng": float(end_coords[0]) if end_coords else 0,
                    "lat": float(end_coords[1]) if end_coords else 0
                },
                "planning_strategy": track.planning_strategy,
                "total_distance": float(track.total_distance) if track.total_distance else 0,
                "total_ascent": float(track.total_ascent) if track.total_ascent else 0,
                "created_at": track.created_at
            }
            track_list.append(track_data)
        
        return {
            "success": True,
            "data": track_list,
            "pagination": {
                "total": total,
                "page": page,
                "page_size": page_size,
                "total_pages": (total + page_size - 1) // page_size
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"轨迹列表获取失败: {str(e)}")

@router.get("/system-info")
async def get_system_info(
    current_user = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取系统信息"""
    admin = verify_admin_permission(current_user)
    
    try:
        # 数据库版本信息
        db_version = db.execute(text("SELECT version()")).scalar()
        postgis_version = db.execute(text("SELECT PostGIS_Version()")).scalar()
        
        # 数据统计
        elevation_points = db.execute(text("SELECT COUNT(*) FROM elevation_data")).scalar()
        slope_points = db.execute(text("SELECT COUNT(*) FROM slope_data")).scalar()
        network_segments = db.execute(text("SELECT COUNT(*) FROM road_network WHERE is_active = true")).scalar()
        
        return {
            "success": True,
            "data": {
                "database": {
                    "postgresql_version": db_version,
                    "postgis_version": postgis_version
                },
                "data_statistics": {
                    "elevation_points": elevation_points,
                    "slope_points": slope_points,
                    "network_segments": network_segments
                },
                "system_status": "运行正常"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"系统信息获取失败: {str(e)}")
