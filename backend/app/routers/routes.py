from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import List, Optional
from app.database import get_db
from app.models.route import FeaturedRoute, RoutePoint

router = APIRouter()

def get_point_coords(db: Session, table: str, col: str, id: int):
    """辅助函数：从PostGIS POINT字段提取 lng, lat"""
    sql = f"SELECT ST_X({col}), ST_Y({col}) FROM {table} WHERE id = :id"
    result = db.execute(text(sql), {"id": id}).fetchone()
    if result:
        return float(result[0]), float(result[1])
    return None, None

@router.get("/featured")
async def get_featured_routes(
    limit: int = Query(20, ge=1, le=100, description="返回数量限制"),
    difficulty: Optional[int] = Query(None, ge=1, le=5, description="难度等级过滤"),
    db: Session = Depends(get_db)
):
    """获取特色路线列表"""
    try:
        query = db.query(FeaturedRoute).filter(FeaturedRoute.is_active == True)
        
        if difficulty:
            query = query.filter(FeaturedRoute.difficulty_level == difficulty)
        
        routes = query.limit(limit).all()
        
        route_list = []
        for route in routes:
            
            # 提取起点坐标
            s_lng, s_lat = get_point_coords(db, "featured_routes", "start_point", route.id)
            # 提取终点坐标
            e_lng, e_lat = get_point_coords(db, "featured_routes", "end_point", route.id)
            
            route_data = {
                "id": route.id,
                "name": route.name,
                "description": route.description,
                "start_lng": s_lng,
                "start_lat": s_lat,
                "end_lng": e_lng,
                "end_lat": e_lat,
                "total_distance": float(route.total_distance) if route.total_distance else 0,
                "total_ascent": float(route.total_ascent) if route.total_ascent else 0,
                "total_descent": float(route.total_descent) if route.total_descent else 0,
                "difficulty_level": route.difficulty_level,
                "estimated_time": route.estimated_time,
                "tags": route.tags,
                "cover_image": route.cover_image,
                "created_at": route.created_at
            }
            route_list.append(route_data)
        
        return {
            "success": True,
            "message": "特色路线获取成功",
            "data": route_list,
            "total": len(route_list)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"特色路线获取失败: {str(e)}")

@router.get("/{route_id}")
async def get_route_detail(route_id: int, db: Session = Depends(get_db)):
    """获取路线详情"""
    try:
        route = db.query(FeaturedRoute).filter(FeaturedRoute.id == route_id).first()
        if not route:
            raise HTTPException(status_code=404, detail="路线不存在")
        
        # 获取路线几何数据
        geometry_result = db.execute(
            text("SELECT ST_AsGeoJSON(route_geometry) FROM featured_routes WHERE id = :id"),
            {"id": route.id}
        ).scalar()
        
        # 获取路线点数据
        route_points = db.query(RoutePoint).filter(
            RoutePoint.route_id == route_id
        ).order_by(RoutePoint.point_order).all()
        
        points_data = []
        for point in route_points:
            coords_result = db.execute(
                text("SELECT ST_X(location), ST_Y(location) FROM route_points WHERE id = :id"),
                {"id": point.id}
            ).fetchone()
            
            lng, lat = coords_result if coords_result else (0, 0)
            
            points_data.append({
                "order": point.point_order,
                "lng": float(lng),
                "lat": float(lat),
                "elevation": float(point.elevation) if point.elevation else None,
                "slope": float(point.slope_gradient) if point.slope_gradient else None,
                "cumulative_distance": float(point.cumulative_distance) if point.cumulative_distance else 0
            })
        
        return {
            "success": True,
            "message": "路线详情获取成功",
            "data": {
                "id": route.id,
                "name": route.name,
                "description": route.description,
                "geometry": geometry_result,
                "points": points_data,
                "total_distance": float(route.total_distance) if route.total_distance else 0,
                "total_ascent": float(route.total_ascent) if route.total_ascent else 0,
                "total_descent": float(route.total_descent) if route.total_descent else 0,
                "difficulty_level": route.difficulty_level,
                "estimated_time": route.estimated_time,
                "tags": route.tags,
                "cover_image": route.cover_image,
                "created_at": route.created_at
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"路线详情获取失败: {str(e)}")

@router.get("/{route_id}/export-gpx")
async def export_route_gpx(route_id: int, db: Session = Depends(get_db)):
    """导出特色路线GPX"""
    try:
        from app.services.gpx_service import GPXService
        from fastapi import Response
        
        route = db.query(FeaturedRoute).filter(FeaturedRoute.id == route_id).first()
        if not route:
            raise HTTPException(status_code=404, detail="路线不存在")
        
        # 获取路线点数据
        route_points = db.query(RoutePoint).filter(
            RoutePoint.route_id == route_id
        ).order_by(RoutePoint.point_order).all()
        
        points_data = []
        for point in route_points:
            coords_result = db.execute(
                text("SELECT ST_X(location), ST_Y(location) FROM route_points WHERE id = :id"),
                {"id": point.id}
            ).fetchone()
            
            lng, lat = coords_result if coords_result else (0, 0)
            
            points_data.append({
                "lng": float(lng),
                "lat": float(lat),
                "elevation": float(point.elevation) if point.elevation else None,
                "slope_gradient": float(point.slope_gradient) if point.slope_gradient else None,
                "cumulative_distance": float(point.cumulative_distance) if point.cumulative_distance else 0
            })
        
        # 生成GPX内容
        gpx_content = GPXService.generate_gpx_from_featured_route(
            points_data, route.name, route.description
        )
        
        # 返回GPX文件
        return Response(
            content=gpx_content,
            media_type="application/gpx+xml",
            headers={
                "Content-Disposition": f"attachment; filename={route.name}.gpx"
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"GPX导出失败: {str(e)}")
