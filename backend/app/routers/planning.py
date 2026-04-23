from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.planning import (
    PlanningRequest, PlanningResponse, NearestPOIRequest, 
    NearestPOIResponse, ElevationProfileRequest, ElevationProfileResponse
)
from app.services.path_planning import PathPlanningService
from app.services.gpx_service import GPXService
from app.models.track import UserTrack, TrackSamplePoint
from app.services.path_planning import PathPlanningService
from app.services.gpx_service import GPXService # 假设你有这个服务

router = APIRouter()

@router.post("/plan-path", response_model=PlanningResponse)
async def plan_path(
    request: PlanningRequest,
    db: Session = Depends(get_db)
):
    """规划路径"""
    try:
        # 创建路径规划服务
        planning_service = PathPlanningService(db)
        
        # 根据策略进行路径规划
        if request.strategy == "shortest":
            result = planning_service.plan_shortest_path(
                request.start_lng, request.start_lat,
                request.end_lng, request.end_lat
            )
        elif request.strategy == "gentlest_slope":
            result = planning_service.plan_gentlest_slope_path(
                request.start_lng, request.start_lat,
                request.end_lng, request.end_lat
            )
        else:
            raise HTTPException(status_code=400, detail="不支持的规划策略")
        
        if not result:
            return PlanningResponse(
                success=False,
                message="未找到可行路径，请检查起终点是否在路网范围内"
            )
        
        # 为路径点添加坡度颜色
        for point in result['path_points']:
            if point.get('slope') is not None:
                point['slope_color'] = planning_service.get_slope_color(point['slope'])
        
        return PlanningResponse(
            success=True,
            message="路径规划成功",
            data=result
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"路径规划失败: {str(e)}")

@router.post("/nearest-pois", response_model=List[NearestPOIResponse])
async def find_nearest_pois(
    request: NearestPOIRequest,
    db: Session = Depends(get_db)
):
    """查找最近的POI"""
    try:
        planning_service = PathPlanningService(db)
        pois = planning_service.find_nearest_pois(
            request.lng, request.lat, request.max_distance
        )
        
        # 如果指定了POI类型，进行过滤
        if request.poi_type:
            pois = [poi for poi in pois if poi['type'] == request.poi_type]
        
        return [NearestPOIResponse(**poi) for poi in pois]
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"POI查询失败: {str(e)}")


@router.post("/export-gpx")
async def export_gpx(
    request: PlanningRequest,
    db: Session = Depends(get_db)
):
    """导出GPX文件（最终稳定版）"""
    try:
        # 1. 直接复用规划好的路径（和 plan-path 一模一样）
        planning_service = PathPlanningService(db)
        
        if request.strategy == "shortest":
            path_result = planning_service.plan_shortest_path(
                request.start_lng, request.start_lat,
                request.end_lng, request.end_lat
            )
        else:
            path_result = planning_service.plan_gentlest_slope_path(
                request.start_lng, request.start_lat,
                request.end_lng, request.end_lat
            )

        if not path_result:
            raise HTTPException(status_code=404, detail="未找到可行路径")

        # 2. 生成 GPX
        strategy_name = "road_shortest" if request.strategy == "shortest" else "smoothest"
        track_name = f"fangshan_road{strategy_name}"
        
        # 🔥 强制给路径点补全数据，防止 elevation 为空报错
        for p in path_result["path_points"]:
            if "elevation" not in p or p["elevation"] is None:
                p["elevation"] = 0

        gpx_content = GPXService.generate_gpx_from_path(path_result, track_name)

        # 3. 返回文件
        return Response(
            content=gpx_content,
            media_type="application/gpx+xml",
            headers={"Content-Disposition": f"attachment; filename={track_name}.gpx"}
        )

    except Exception as e:
        # 打印真实错误！！！
        print(f"导出真实错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"GPX导出失败: {str(e)}")

@router.post("/elevation-profile", response_model=ElevationProfileResponse)
async def get_elevation_profile(
    request: ElevationProfileRequest,
    db: Session = Depends(get_db)
):
    """获取路径高程剖面"""
    try:
        planning_service = PathPlanningService(db)
        
        profile_data = []
        total_distance = 0
        total_ascent = 0
        total_descent = 0
        prev_elevation = None
        
        for i, point in enumerate(request.path_points):
            lng = point['lng']
            lat = point['lat']
            
            # 获取高程和坡度
            elevation = planning_service._get_elevation_at_point(lng, lat)
            slope = planning_service._get_slope_at_point(lng, lat)
            
            # 计算累计距离
            if i > 0:
                from geopy.distance import geodesic
                prev_point = request.path_points[i-1]
                segment_distance = geodesic(
                    (prev_point['lat'], prev_point['lng']), 
                    (lat, lng)
                ).meters
                total_distance += segment_distance
            
            # 计算爬升下降
            if elevation and prev_elevation:
                elevation_diff = elevation - prev_elevation
                if elevation_diff > 0:
                    total_ascent += elevation_diff
                else:
                    total_descent += abs(elevation_diff)
            
            profile_data.append({
                'distance': total_distance,
                'elevation': elevation or 0,
                'slope': slope or 0,
                'lng': lng,
                'lat': lat
            })
            
            prev_elevation = elevation
        
        return ElevationProfileResponse(
            profile_data=profile_data,
            total_distance=round(total_distance, 2),
            total_ascent=round(total_ascent, 2),
            total_descent=round(total_descent, 2)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"高程剖面生成失败: {str(e)}")

@router.get("/slope-colors")
async def get_slope_color_legend():
    """获取坡度颜色图例"""
    from app.core.config import settings
    
    thresholds = settings.SLOPE_COLOR_THRESHOLDS
    colors = ['#00FF00', '#7FFF00', '#FFFF00', '#FF7F00', '#FF0000', '#8B0000']
    
    legend = []
    for i, threshold in enumerate(thresholds):
        legend.append({
            'min_slope': thresholds[i-1] if i > 0 else 0,
            'max_slope': threshold,
            'color': colors[i],
            'description': f"{thresholds[i-1] if i > 0 else 0}-{threshold}%"
        })
    
    # 添加最高级别
    legend.append({
        'min_slope': thresholds[-1],
        'max_slope': 100,
        'color': colors[-1],
        'description': f">{thresholds[-1]}%"
    })
    
    return {"legend": legend}
