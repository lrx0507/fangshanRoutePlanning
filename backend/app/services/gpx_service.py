import gpxpy
import gpxpy.gpx
from datetime import datetime
from typing import List, Dict, Any
from io import StringIO

class GPXService:
    """GPX文件生成服务"""
    
    @staticmethod
    def generate_gpx_from_path(path_data: Dict[str, Any], 
                              track_name: str = "方山徒步轨迹") -> str:
        """从路径数据生成GPX文件内容"""
        
        # 创建GPX对象
        gpx = gpxpy.gpx.GPX()
        
        # 添加元数据
        gpx.creator = "Route Planner"
        gpx.name = track_name
        gpx.description = f"Strategy: {path_data.get('strategy', 'unknown')}"
        gpx.time = datetime.now()
        
        # 创建轨迹
        gpx_track = gpxpy.gpx.GPXTrack()
        gpx_track.name = track_name
        gpx_track.description = f"""
Distance: {path_data.get('total_distance', 0):.1f}m
Ascent: {path_data.get('total_ascent', 0):.1f}m
Descent: {path_data.get('total_descent', 0):.1f}m
Max Slope: {path_data.get('max_slope', 0):.1f}%
        """.strip()
        
        gpx.tracks.append(gpx_track)
        
        # 创建轨迹段
        gpx_segment = gpxpy.gpx.GPXTrackSegment()
        gpx_track.segments.append(gpx_segment)
        
        # 添加轨迹点
        path_points = path_data.get('path_points', [])
        for point in path_points:
            gpx_point = gpxpy.gpx.GPXTrackPoint(
                latitude=point['lat'],
                longitude=point['lng'],
                elevation=point.get('elevation'),
                time=datetime.now()
            )
            
            # 添加扩展信息(坡度和累计距离)
         #   if point.get('slope') is not None:
          #      gpx_point.extensions.append({
           #         'slope_gradient': point['slope'],
            #        'cumulative_distance': point.get('cumulative_distance', 0)
             #   })
            
            gpx_segment.points.append(gpx_point)
        
        # 返回GPX字符串
        return gpx.to_xml()
    
    @staticmethod
    def generate_gpx_from_featured_route(route_points: List[Dict[str, Any]],
                                       route_name: str,
                                       route_description: str = "") -> str:
        """从特色路线数据生成GPX文件"""
        
        gpx = gpxpy.gpx.GPX()
        gpx.creator = "南京方山徒步路径规划系统"
        gpx.name = route_name
        gpx.description = route_description
        gpx.time = datetime.now()
        
        # 创建轨迹
        gpx_track = gpxpy.gpx.GPXTrack()
        gpx_track.name = route_name
        gpx_track.description = route_description
        gpx.tracks.append(gpx_track)
        
        # 创建轨迹段
        gpx_segment = gpxpy.gpx.GPXTrackSegment()
        gpx_track.segments.append(gpx_segment)
        
        # 添加轨迹点
        for point in route_points:
            gpx_point = gpxpy.gpx.GPXTrackPoint(
                latitude=point['lat'],
                longitude=point['lng'],
                elevation=point.get('elevation'),
                time=datetime.now()
            )
            
            if point.get('slope_gradient') is not None:
                gpx_point.extensions.append({
                    'slope_gradient': point['slope_gradient'],
                    'cumulative_distance': point.get('cumulative_distance', 0)
                })
            
            gpx_segment.points.append(gpx_point)
        
        return gpx.to_xml()
    
    @staticmethod
    def validate_gpx_content(gpx_content: str) -> bool:
        """验证GPX内容是否有效"""
        try:
            gpxpy.parse(gpx_content)
            return True
        except Exception:
            return False
