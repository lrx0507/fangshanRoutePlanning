from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from app.database import get_db
from app.models.poi import POI
from app.schemas.poi import POICreate, POIUpdate, POIResponse, POIListResponse

router = APIRouter()

@router.get("/", response_model=POIListResponse)
async def get_pois(
    poi_type: Optional[str] = Query(None, description="POI类型过滤"),
    active_only: bool = Query(True, description="仅显示启用的POI"),
    limit: int = Query(100, ge=1, le=1000, description="返回数量限制"),
    db: Session = Depends(get_db)
):
    """获取POI列表"""
    try:
        query = db.query(POI)
        
        if active_only:
            query = query.filter(POI.is_active == True)
        
        if poi_type:
            query = query.filter(POI.type == poi_type)
        
        pois = query.limit(limit).all()
        
        # 转换为响应格式
        poi_list = []
        for poi in pois:
            # 获取坐标
            coords_result = db.execute(
                text("SELECT ST_X(location), ST_Y(location) FROM pois WHERE id = :id"),
                {"id": poi.id}
            ).fetchone()
            
            lng, lat = coords_result if coords_result else (0, 0)
            
            poi_data = {
                "id": poi.id,
                "name": poi.name,
                "type": poi.type,
                "description": poi.description,
                "lng": float(lng),
                "lat": float(lat),
                "elevation": float(poi.elevation) if poi.elevation else None,
                "facilities": poi.facilities,
                "image_url": poi.image_url,
                "is_active": poi.is_active,
                "created_at": poi.created_at
            }
            poi_list.append(POIResponse(**poi_data))
        
        return POIListResponse(
            success=True,
            message="POI列表获取成功",
            data=poi_list,
            total=len(poi_list)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"POI列表获取失败: {str(e)}")

@router.get("/types")
async def get_poi_types(db: Session = Depends(get_db)):
    """获取POI类型列表"""
    try:
        result = db.execute(
            text("SELECT DISTINCT type, COUNT(*) as count FROM pois WHERE is_active = true GROUP BY type ORDER BY count DESC")
        ).fetchall()
        
        types = []
        for row in result:
            types.append({
                "type": row.type,
                "count": row.count,
                "display_name": {
                    "entrance": "入口",
                    "viewpoint": "观景点", 
                    "rest_area": "休息区",
                    "attraction": "景点",
                    "exit": "出口"
                }.get(row.type, row.type)
            })
        
        return {"types": types}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"POI类型获取失败: {str(e)}")

@router.get("/{poi_id}", response_model=POIResponse)
async def get_poi(poi_id: int, db: Session = Depends(get_db)):
    """获取单个POI详情"""
    try:
        poi = db.query(POI).filter(POI.id == poi_id).first()
        if not poi:
            raise HTTPException(status_code=404, detail="POI不存在")
        
        # 获取坐标
        coords_result = db.execute(
            text("SELECT ST_X(location), ST_Y(location) FROM pois WHERE id = :id"),
            {"id": poi.id}
        ).fetchone()
        
        lng, lat = coords_result if coords_result else (0, 0)
        
        return POIResponse(
            id=poi.id,
            name=poi.name,
            type=poi.type,
            description=poi.description,
            lng=float(lng),
            lat=float(lat),
            elevation=float(poi.elevation) if poi.elevation else None,
            facilities=poi.facilities,
            image_url=poi.image_url,
            is_active=poi.is_active,
            created_at=poi.created_at
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"POI详情获取失败: {str(e)}")

@router.get("/nearby/{lng}/{lat}")
async def get_nearby_pois(
    lng: float,
    lat: float,
    radius: float = Query(1000, description="搜索半径(米)"),
    poi_type: Optional[str] = Query(None, description="POI类型过滤"),
    db: Session = Depends(get_db)
):
    """获取附近POI"""
    try:
        # 将米转换为度(大约)
        radius_degrees = radius / 111320
        
        query = text("""
            SELECT id, name, type, ST_X(location) as lng, ST_Y(location) as lat, elevation,
                   ST_Distance(location, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)) * 111320 as distance_meters
            FROM pois 
            WHERE is_active = true 
              AND ST_DWithin(location, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326), :radius_degrees)
        """)
        
        params = {"lng": lng, "lat": lat, "radius_degrees": radius_degrees}
        
        if poi_type:
            query = text(str(query) + " AND type = :poi_type")
            params["poi_type"] = poi_type
        
        query = text(str(query) + " ORDER BY distance_meters LIMIT 20")
        
        results = db.execute(query, params).fetchall()
        
        nearby_pois = []
        for row in results:
            nearby_pois.append({
                "id": row.id,
                "name": row.name,
                "type": row.type,
                "lng": float(row.lng),
                "lat": float(row.lat),
                "elevation": float(row.elevation) if row.elevation else None,
                "distance": round(row.distance_meters, 2)
            })
        
        return {
            "success": True,
            "message": f"找到 {len(nearby_pois)} 个附近POI",
            "data": nearby_pois
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"附近POI查询失败: {str(e)}")
