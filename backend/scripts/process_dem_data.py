#!/usr/bin/env python3
"""
DEM数据处理脚本
处理ASTER GDEM V3数据，计算坡度并导入数据库
"""

import os
import sys
import numpy as np
import rasterio
from rasterio.windows import Window
from scipy import ndimage
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
import logging
from typing import Tuple, List, Dict
import argparse
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.core.config import settings

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('dem_processing.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DEMProcessor:
    """DEM数据处理器"""
    
    def __init__(self, db_url: str = None):
        """初始化处理器"""
        self.db_url = db_url or settings.DATABASE_URL
        self.engine = create_engine(self.db_url, echo=False)
        
        # 方山区域边界 (扩展一些边界以确保覆盖)
        self.bounds = {
            'min_lng': 118.710,
            'max_lng': 118.740,
            'min_lat': 31.940,
            'max_lat': 31.970
        }
    
    def clip_dem_to_bounds(self, input_dem: str, output_dem: str) -> bool:
        """裁剪DEM数据到方山区域"""
        try:
            with rasterio.open(input_dem) as src:
                # 计算裁剪窗口
                window = rasterio.windows.from_bounds(
                    self.bounds['min_lng'], self.bounds['min_lat'],
                    self.bounds['max_lng'], self.bounds['max_lat'],
                    src.transform
                )
                
                # 读取裁剪区域数据
                clipped_data = src.read(1, window=window)
                
                # 计算新的变换矩阵
                transform = rasterio.windows.transform(window, src.transform)
                
                # 保存裁剪后的数据
                profile = src.profile.copy()
                profile.update({
                    'height': clipped_data.shape[0],
                    'width': clipped_data.shape[1],
                    'transform': transform
                })
                
                with rasterio.open(output_dem, 'w', **profile) as dst:
                    dst.write(clipped_data, 1)
                
                logger.info(f"DEM裁剪完成: {output_dem}")
                return True
                
        except Exception as e:
            logger.error(f"DEM裁剪失败: {e}")
            return False
    
    def calculate_slope(self, elevation_data: np.ndarray, 
                       pixel_size: float) -> np.ndarray:
        """计算坡度"""
        # 使用Sobel算子计算梯度
        grad_x = ndimage.sobel(elevation_data, axis=1) / (8 * pixel_size)
        grad_y = ndimage.sobel(elevation_data, axis=0) / (8 * pixel_size)
        
        # 计算坡度 (弧度转度数再转百分比)
        slope_radians = np.arctan(np.sqrt(grad_x**2 + grad_y**2))
        slope_percent = np.tan(slope_radians) * 100
        
        return slope_percent
    
    def calculate_aspect(self, elevation_data: np.ndarray) -> np.ndarray:
        """计算坡向"""
        grad_x = ndimage.sobel(elevation_data, axis=1)
        grad_y = ndimage.sobel(elevation_data, axis=0)
        
        aspect = np.arctan2(-grad_x, grad_y) * 180 / np.pi
        aspect = np.where(aspect < 0, 360 + aspect, aspect)
        
        return aspect
    
    def process_dem_file(self, dem_file: str, sample_interval: int = 5) -> bool:
        """处理单个DEM文件"""
        try:
            logger.info(f"开始处理DEM文件: {dem_file}")
            
            with rasterio.open(dem_file) as dataset:
                elevation = dataset.read(1)
                transform = dataset.transform
                crs = dataset.crs
                
                # 获取像素大小
                pixel_size_x = abs(transform[0])
                pixel_size_y = abs(transform[4])
                pixel_size = (pixel_size_x + pixel_size_y) / 2
                
                logger.info(f"DEM尺寸: {elevation.shape}, 像素大小: {pixel_size:.6f}度")
                
                # 计算坡度和坡向
                slope = self.calculate_slope(elevation, pixel_size)
                aspect = self.calculate_aspect(elevation)
                
                # 批量处理数据
                batch_size = 1000
                elevation_batch = []
                slope_batch = []
                total_points = 0
                
                rows, cols = elevation.shape
                for i in range(0, rows, sample_interval):
                    for j in range(0, cols, sample_interval):
                        # 转换像素坐标到地理坐标
                        lng, lat = rasterio.transform.xy(transform, i, j)
                        
                        elev_value = float(elevation[i, j])
                        slope_value = float(slope[i, j])
                        aspect_value = float(aspect[i, j])
                        
                        # 过滤无效值
                        if (not np.isnan(elev_value) and 
                            elev_value > -9999 and 
                            self._is_in_bounds(lng, lat)):
                            
                            elevation_batch.append({
                                'lng': lng,
                                'lat': lat,
                                'elevation': elev_value
                            })
                            
                            slope_batch.append({
                                'lng': lng,
                                'lat': lat,
                                'slope': min(slope_value, 100.0),  # 限制最大坡度
                                'aspect': aspect_value
                            })
                            
                            total_points += 1
                        
                        # 批量插入
                        if len(elevation_batch) >= batch_size:
                            self._insert_batch_data(elevation_batch, slope_batch)
                            elevation_batch = []
                            slope_batch = []
                            
                            if total_points % 10000 == 0:
                                logger.info(f"已处理 {total_points} 个点")
                
                # 插入剩余数据
                if elevation_batch:
                    self._insert_batch_data(elevation_batch, slope_batch)
                
                logger.info(f"DEM文件处理完成，共处理 {total_points} 个数据点")
                return True
                
        except Exception as e:
            logger.error(f"DEM文件处理失败: {e}")
            return False
    
    def _is_in_bounds(self, lng: float, lat: float) -> bool:
        """检查坐标是否在边界内"""
        return (self.bounds['min_lng'] <= lng <= self.bounds['max_lng'] and
                self.bounds['min_lat'] <= lat <= self.bounds['max_lat'])
    
    def _insert_batch_data(self, elevation_batch: List[Dict], 
                          slope_batch: List[Dict]) -> bool:
        """批量插入数据到数据库"""
        try:
            with self.engine.begin() as conn:
                # 插入高程数据
                for data in elevation_batch:
                    conn.execute(text("""
                        INSERT INTO elevation_data (location, elevation, data_source)
                        VALUES (ST_SetSRID(ST_MakePoint(:lng, :lat), 4326), :elevation, 'ASTER_GDEM_V3')
                        ON CONFLICT DO NOTHING
                    """), data)
                
                # 插入坡度数据
                for data in slope_batch:
                    conn.execute(text("""
                        INSERT INTO slope_data (location, slope_gradient, aspect, data_source)
                        VALUES (ST_SetSRID(ST_MakePoint(:lng, :lat), 4326), :slope, :aspect, 'CALCULATED_FROM_DEM')
                        ON CONFLICT DO NOTHING
                    """), data)
            
            return True
            
        except Exception as e:
            logger.error(f"批量数据插入失败: {e}")
            return False
    
    def generate_road_network(self, grid_size: int = 25) -> bool:
        """生成路网数据"""
        try:
            logger.info("开始生成路网数据...")
            
            # 生成网格节点
            lng_step = (self.bounds['max_lng'] - self.bounds['min_lng']) / (grid_size - 1)
            lat_step = (self.bounds['max_lat'] - self.bounds['min_lat']) / (grid_size - 1)
            
            nodes = []
            for i in range(grid_size):
                for j in range(grid_size):
                    lng = self.bounds['min_lng'] + i * lng_step
                    lat = self.bounds['min_lat'] + j * lat_step
                    nodes.append((lng, lat, i, j))
            
            # 生成连接
            connections = []
            for i in range(grid_size):
                for j in range(grid_size):
                    current_idx = i * grid_size + j
                    
                    # 连接右边节点
                    if i < grid_size - 1:
                        right_idx = (i + 1) * grid_size + j
                        connections.append((current_idx, right_idx))
                    
                    # 连接下边节点
                    if j < grid_size - 1:
                        down_idx = i * grid_size + (j + 1)
                        connections.append((current_idx, down_idx))
                    
                    # 连接对角线节点 (增加路径多样性)
                    if i < grid_size - 1 and j < grid_size - 1:
                        diag_idx = (i + 1) * grid_size + (j + 1)
                        connections.append((current_idx, diag_idx))
            
            # 插入路网数据
            total_segments = 0
            with self.engine.begin() as conn:
                for conn_idx, (idx1, idx2) in enumerate(connections):
                    node1 = nodes[idx1]
                    node2 = nodes[idx2]
                    
                    # 计算距离 (米)
                    from geopy.distance import geodesic
                    distance = geodesic((node1[1], node1[0]), (node2[1], node2[0])).meters
                    
                    # 获取节点的平均坡度
                    avg_slope = self._get_average_slope_between_points(
                        node1[0], node1[1], node2[0], node2[1]
                    )
                    
                    # 路径类型和难度
                    road_type = 'trail'
                    surface_type = 'dirt'
                    difficulty = min(5, max(1, int(avg_slope / 5) + 1))
                    
                    conn.execute(text("""
                        INSERT INTO road_network 
                        (start_point, end_point, line_geometry, distance, avg_slope, max_slope, 
                         road_type, surface_type, difficulty, is_active)
                        VALUES 
                        (ST_SetSRID(ST_MakePoint(:lng1, :lat1), 4326),
                         ST_SetSRID(ST_MakePoint(:lng2, :lat2), 4326),
                         ST_SetSRID(ST_MakeLine(ST_MakePoint(:lng1, :lat1), ST_MakePoint(:lng2, :lat2)), 4326),
                         :distance, :avg_slope, :max_slope, :road_type, :surface_type, :difficulty, true)
                    """), {
                        'lng1': node1[0], 'lat1': node1[1],
                        'lng2': node2[0], 'lat2': node2[1],
                        'distance': distance,
                        'avg_slope': avg_slope,
                        'max_slope': avg_slope * 1.2,  # 估算最大坡度
                        'road_type': road_type,
                        'surface_type': surface_type,
                        'difficulty': difficulty
                    })
                    
                    total_segments += 1
                    
                    if total_segments % 100 == 0:
                        logger.info(f"已生成 {total_segments} 条路网段")
            
            logger.info(f"路网生成完成，共 {total_segments} 条线段")
            return True
            
        except Exception as e:
            logger.error(f"路网生成失败: {e}")
            return False
    
    def _get_average_slope_between_points(self, lng1: float, lat1: float, 
                                        lng2: float, lat2: float) -> float:
        """获取两点间的平均坡度"""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("""
                    SELECT AVG(slope_gradient) as avg_slope
                    FROM slope_data
                    WHERE ST_DWithin(
                        location, 
                        ST_SetSRID(ST_MakeLine(ST_MakePoint(:lng1, :lat1), ST_MakePoint(:lng2, :lat2)), 4326),
                        0.001
                    )
                """), {
                    'lng1': lng1, 'lat1': lat1,
                    'lng2': lng2, 'lat2': lat2
                }).scalar()
                
                return float(result) if result else 5.0  # 默认坡度
        except:
            return 5.0  # 出错时返回默认值
    
    def create_spatial_indexes(self) -> bool:
        """创建空间索引以提高查询性能"""
        try:
            logger.info("创建空间索引...")
            
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_elevation_location_gist ON elevation_data USING GIST (location);",
                "CREATE INDEX IF NOT EXISTS idx_slope_location_gist ON slope_data USING GIST (location);", 
                "CREATE INDEX IF NOT EXISTS idx_road_network_start_gist ON road_network USING GIST (start_point);",
                "CREATE INDEX IF NOT EXISTS idx_road_network_end_gist ON road_network USING GIST (end_point);",
                "CREATE INDEX IF NOT EXISTS idx_road_network_line_gist ON road_network USING GIST (line_geometry);",
                "CREATE INDEX IF NOT EXISTS idx_elevation_elevation ON elevation_data (elevation);",
                "CREATE INDEX IF NOT EXISTS idx_slope_gradient ON slope_data (slope_gradient);",
                "CREATE INDEX IF NOT EXISTS idx_road_network_difficulty ON road_network (difficulty);",
                "CREATE INDEX IF NOT EXISTS idx_road_network_active ON road_network (is_active);"
            ]
            
            with self.engine.begin() as conn:
                for idx_sql in indexes:
                    conn.execute(text(idx_sql))
            
            logger.info("空间索引创建完成")
            return True
            
        except Exception as e:
            logger.error(f"空间索引创建失败: {e}")
            return False


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='处理DEM数据并导入数据库')
    parser.add_argument('--dem-file', type=str, help='DEM文件路径')
    parser.add_argument('--clip-only', action='store_true', help='仅裁剪DEM文件')
    parser.add_argument('--network-only', action='store_true', help='仅生成路网')
    parser.add_argument('--sample-interval', type=int, default=3, help='采样间隔')
    
    args = parser.parse_args()
    
    processor = DEMProcessor()
    
    try:
        if args.clip_only and args.dem_file:
            # 仅裁剪DEM文件
            output_file = args.dem_file.replace('.tif', '_clipped.tif')
            success = processor.clip_dem_to_bounds(args.dem_file, output_file)
            if success:
                logger.info(f"DEM文件裁剪完成: {output_file}")
            else:
                logger.error("DEM文件裁剪失败")
                sys.exit(1)
        
        elif args.network_only:
            # 仅生成路网
            success = processor.generate_road_network()
            if not success:
                logger.error("路网生成失败")
                sys.exit(1)
        
        elif args.dem_file:
            # 处理DEM数据
            success = processor.process_dem_file(args.dem_file, args.sample_interval)
            if not success:
                logger.error("DEM数据处理失败")
                sys.exit(1)
            
            # 生成路网
            logger.info("开始生成路网数据...")
            success = processor.generate_road_network()
            if not success:
                logger.error("路网生成失败")
                sys.exit(1)
        
        else:
            logger.error("请指定DEM文件路径或使用 --network-only 选项")
            sys.exit(1)
        
        # 创建空间索引
        processor.create_spatial_indexes()
        
        logger.info("所有处理完成！")
        
    except KeyboardInterrupt:
        logger.info("用户中断处理")
        sys.exit(1)
    except Exception as e:
        logger.error(f"处理过程中发生错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
