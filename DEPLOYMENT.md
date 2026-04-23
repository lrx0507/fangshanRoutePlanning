# 南京方山徒步路径规划系统 - 部署指南

## 系统概述

本系统是一个基于 WebGIS 的轻量级徒步辅助系统，专门针对南京方山徒步场景设计，集成智能路径规划、坡度可视化和轨迹导出功能。

### 技术栈
- **前端**: Vue 3 + TypeScript + Vite + OpenLayers + Element Plus + ECharts
- **后端**: FastAPI + Python + NetworkX + SQLAlchemy
- **数据库**: PostgreSQL 14+ + PostGIS 3.3+
- **容器化**: Docker + Docker Compose

## 环境要求

### 系统要求
- **操作系统**: Windows 10/11, macOS 10.15+, Ubuntu 18.04+
- **内存**: 最低 4GB RAM，推荐 8GB+
- **存储**: 最低 10GB 可用空间
- **网络**: 稳定的互联网连接（用于地图服务和DEM数据下载）

### 软件依赖
- **Docker**: 20.10+
- **Docker Compose**: 2.0+
- **Node.js**: 18.0+ (开发环境)
- **Python**: 3.9+ (开发环境)

## 快速部署

### 1. 克隆项目
```bash
git clone <repository-url>
cd bs_project/0330_01
```

### 2. 启动数据库服务
```bash
cd docker
docker-compose up -d
```

等待 PostgreSQL + PostGIS 容器启动完成。

### 3. 配置环境变量
```bash
# 后端配置
cd ../backend
cp .env.example .env
# 编辑 .env 文件，配置数据库连接和API密钥
```

### 4. 安装后端依赖并启动
```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 启动后端服务
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 安装前端依赖并启动
```bash
cd ../frontend
npm install
npm run dev
```

### 6. 访问系统
- **前端应用**: http://localhost:5173
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs

## 生产环境部署

### 1. 数据库配置

#### PostgreSQL + PostGIS 设置
```sql
-- 创建数据库
CREATE DATABASE fangshan_hiking;

-- 连接到数据库并启用PostGIS
\c fangshan_hiking;
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- 执行初始化脚本
\i docker/init.sql
```

#### 性能优化配置
```sql
-- postgresql.conf 建议配置
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.7
wal_buffers = 16MB
default_statistics_target = 100
random_page_cost = 1.1
effective_io_concurrency = 200
work_mem = 4MB
min_wal_size = 1GB
max_wal_size = 4GB
```

### 2. 后端生产配置

#### requirements-prod.txt
```txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
gunicorn==21.2.0
sqlalchemy==2.0.23
psycopg2-binary==2.9.9
geoalchemy2==0.14.2
pydantic==2.5.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6
networkx==3.2.1
numpy==1.24.3
pandas==2.0.3
geopy==2.4.0
requests==2.31.0
python-dotenv==1.0.0
gpxpy==1.5.0
scipy==1.11.4
shapely==2.0.2
```

#### 生产环境启动脚本
```bash
#!/bin/bash
# start-backend.sh

# 激活虚拟环境
source venv/bin/activate

# 启动Gunicorn
gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --access-logfile /var/log/fangshan/access.log \
    --error-logfile /var/log/fangshan/error.log \
    --log-level info \
    --timeout 120 \
    --keepalive 5
```

### 3. 前端构建部署

#### 构建生产版本
```bash
cd frontend
npm run build
```

#### Nginx 配置示例
```nginx
server {
    listen 80;
    server_name your-domain.com;
    
    # 重定向到HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;
    
    # SSL证书配置
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    # 前端静态文件
    location / {
        root /var/www/fangshan/frontend/dist;
        index index.html;
        try_files $uri $uri/ /index.html;
        
        # 缓存策略
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
    
    # 后端API代理
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # WebSocket支持
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        
        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }
    
    # 文件上传大小限制
    client_max_body_size 50M;
    
    # Gzip压缩
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types text/plain text/css text/xml text/javascript application/javascript application/json application/xml+rss;
}
```

## DEM数据处理

### 1. 数据获取
从"地理空间数据云"下载 ASTER GDEM V3 数据，覆盖南京方山区域。

### 2. 数据处理脚本
```python
# scripts/process_dem.py
import rasterio
import numpy as np
from sqlalchemy import create_engine, text
from scipy import ndimage
import os

def process_dem_data(dem_file_path, db_url):
    """处理DEM数据并导入数据库"""
    
    # 读取DEM数据
    with rasterio.open(dem_file_path) as dataset:
        elevation = dataset.read(1)
        transform = dataset.transform
        crs = dataset.crs
    
    # 计算坡度
    dy, dx = np.gradient(elevation)
    slope = np.arctan(np.sqrt(dx*dx + dy*dy)) * 180 / np.pi
    
    # 连接数据库
    engine = create_engine(db_url)
    
    # 批量插入数据
    batch_size = 1000
    elevation_data = []
    slope_data = []
    
    rows, cols = elevation.shape
    for i in range(0, rows, 10):  # 每10个像素采样一次
        for j in range(0, cols, 10):
            # 计算地理坐标
            x, y = rasterio.transform.xy(transform, i, j)
            
            elev_value = float(elevation[i, j])
            slope_value = float(slope[i, j])
            
            # 过滤无效值
            if not np.isnan(elev_value) and elev_value > -9999:
                elevation_data.append({
                    'longitude': x,
                    'latitude': y, 
                    'elevation': elev_value
                })
                
                slope_data.append({
                    'longitude': x,
                    'latitude': y,
                    'slope': slope_value
                })
            
            # 批量插入
            if len(elevation_data) >= batch_size:
                insert_batch_data(engine, elevation_data, slope_data)
                elevation_data = []
                slope_data = []
    
    # 插入剩余数据
    if elevation_data:
        insert_batch_data(engine, elevation_data, slope_data)

def insert_batch_data(engine, elevation_data, slope_data):
    """批量插入高程和坡度数据"""
    
    with engine.begin() as conn:
        # 插入高程数据
        for data in elevation_data:
            conn.execute(text("""
                INSERT INTO elevation_data (location, elevation)
                VALUES (ST_SetSRID(ST_MakePoint(:lng, :lat), 4326), :elevation)
            """), {
                'lng': data['longitude'],
                'lat': data['latitude'], 
                'elevation': data['elevation']
            })
        
        # 插入坡度数据
        for data in slope_data:
            conn.execute(text("""
                INSERT INTO slope_data (location, slope_gradient)
                VALUES (ST_SetSRID(ST_MakePoint(:lng, :lat), 4326), :slope)
            """), {
                'lng': data['longitude'],
                'lat': data['latitude'],
                'slope': data['slope']
            })

if __name__ == "__main__":
    dem_file = "data/fangshan_dem.tif"
    db_url = "postgresql://admin:admin123@localhost:5432/fangshan_hiking"
    process_dem_data(dem_file, db_url)
```

### 3. 路网数据生成
```python
# scripts/generate_road_network.py
import networkx as nx
from sqlalchemy import create_engine, text
from geopy.distance import geodesic
import random

def generate_road_network(db_url):
    """生成方山区域的路网数据"""
    
    # 方山区域边界
    bounds = {
        'min_lng': 118.715,
        'max_lng': 118.735, 
        'min_lat': 31.945,
        'max_lat': 31.965
    }
    
    engine = create_engine(db_url)
    
    # 生成网格化路网节点
    lng_step = (bounds['max_lng'] - bounds['min_lng']) / 20
    lat_step = (bounds['max_lat'] - bounds['min_lat']) / 20
    
    nodes = []
    for i in range(21):
        for j in range(21):
            lng = bounds['min_lng'] + i * lng_step
            lat = bounds['min_lat'] + j * lat_step
            nodes.append((lng, lat))
    
    # 创建路网连接
    G = nx.grid_2d_graph(21, 21)
    
    with engine.begin() as conn:
        for edge in G.edges():
            node1 = nodes[edge[0][0] * 21 + edge[0][1]]
            node2 = nodes[edge[1][0] * 21 + edge[1][1]]
            
            # 计算距离
            distance = geodesic(node1[::-1], node2[::-1]).meters
            
            # 随机生成坡度和路面类型
            avg_slope = random.uniform(0, 25)
            max_slope = avg_slope + random.uniform(0, 10)
            road_type = random.choice(['trail', 'path', 'road'])
            surface_type = random.choice(['dirt', 'stone', 'paved'])
            
            # 插入路网数据
            conn.execute(text("""
                INSERT INTO road_network 
                (start_point, end_point, line_geometry, distance, avg_slope, max_slope, road_type, surface_type)
                VALUES 
                (ST_SetSRID(ST_MakePoint(:lng1, :lat1), 4326),
                 ST_SetSRID(ST_MakePoint(:lng2, :lat2), 4326),
                 ST_SetSRID(ST_MakeLine(ST_MakePoint(:lng1, :lat1), ST_MakePoint(:lng2, :lat2)), 4326),
                 :distance, :avg_slope, :max_slope, :road_type, :surface_type)
            """), {
                'lng1': node1[0], 'lat1': node1[1],
                'lng2': node2[0], 'lat2': node2[1], 
                'distance': distance,
                'avg_slope': avg_slope,
                'max_slope': max_slope,
                'road_type': road_type,
                'surface_type': surface_type
            })

if __name__ == "__main__":
    db_url = "postgresql://admin:admin123@localhost:5432/fangshan_hiking"
    generate_road_network(db_url)
```

## 系统监控

### 1. 健康检查
```python
# health_check.py
import requests
import psycopg2
import sys
from datetime import datetime

def check_backend_health():
    """检查后端服务健康状态"""
    try:
        response = requests.get('http://localhost:8000/health', timeout=10)
        return response.status_code == 200
    except:
        return False

def check_database_health():
    """检查数据库连接"""
    try:
        conn = psycopg2.connect(
            host='localhost',
            database='fangshan_hiking',
            user='admin', 
            password='admin123'
        )
        cursor = conn.cursor()
        cursor.execute('SELECT 1')
        cursor.close()
        conn.close()
        return True
    except:
        return False

def main():
    """主健康检查函数"""
    print(f"[{datetime.now()}] 开始系统健康检查...")
    
    backend_ok = check_backend_health()
    database_ok = check_database_health()
    
    print(f"后端服务: {'✓' if backend_ok else '✗'}")
    print(f"数据库: {'✓' if database_ok else '✗'}")
    
    if not (backend_ok and database_ok):
        sys.exit(1)
    
    print("系统运行正常 ✓")

if __name__ == "__main__":
    main()
```

### 2. 系统监控脚本
```bash
#!/bin/bash
# monitor.sh

# 系统监控脚本
LOG_FILE="/var/log/fangshan/monitor.log"
DATE=$(date '+%Y-%m-%d %H:%M:%S')

echo "[$DATE] 开始系统监控..." >> $LOG_FILE

# 检查磁盘使用率
DISK_USAGE=$(df -h / | awk 'NR==2{print $5}' | sed 's/%//')
if [ $DISK_USAGE -gt 80 ]; then
    echo "[$DATE] 警告: 磁盘使用率过高 ($DISK_USAGE%)" >> $LOG_FILE
fi

# 检查内存使用率
MEMORY_USAGE=$(free | grep Mem | awk '{printf("%.2f", ($3/$2) * 100.0)}')
if (( $(echo "$MEMORY_USAGE > 80" | bc -l) )); then
    echo "[$DATE] 警告: 内存使用率过高 ($MEMORY_USAGE%)" >> $LOG_FILE
fi

# 检查服务状态
python health_check.py >> $LOG_FILE 2>&1

echo "[$DATE] 监控完成" >> $LOG_FILE
```

## 故障排除

### 常见问题

#### 1. 数据库连接失败
```bash
# 检查PostgreSQL服务状态
sudo systemctl status postgresql

# 检查端口是否开放
netstat -an | grep 5432

# 检查PostGIS扩展
psql -U admin -d fangshan_hiking -c "SELECT PostGIS_Version();"
```

#### 2. 前端构建失败
```bash
# 清理node_modules并重新安装
rm -rf node_modules package-lock.json
npm install

# 检查Node.js版本
node --version
npm --version
```

#### 3. 地图不显示
- 检查天地图API密钥是否正确
- 检查网络连接
- 查看浏览器控制台错误信息

#### 4. 路径规划失败
- 检查路网数据是否已导入
- 检查起终点是否在覆盖范围内
- 查看后端日志错误信息

## 性能优化

### 1. 数据库优化
- 为空间字段创建GIST索引
- 定期VACUUM和ANALYZE
- 适当的分区策略

### 2. 后端优化
- 使用连接池
- 实施缓存策略
- 异步处理长时间操作

### 3. 前端优化
- 地图瓦片缓存
- 组件懒加载
- 图片压缩优化

## 安全配置

### 1. 数据库安全
- 修改默认密码
- 限制网络访问
- 定期备份

### 2. API安全
- JWT token过期时间
- 请求频率限制
- 输入验证

### 3. 部署安全
- HTTPS配置
- 防火墙设置
- 定期安全更新

## 备份恢复

### 数据库备份
```bash
# 备份数据库
pg_dump -U admin -h localhost fangshan_hiking > backup_$(date +%Y%m%d).sql

# 恢复数据库
psql -U admin -h localhost fangshan_hiking < backup_20240331.sql
```

### 文件备份
```bash
# 创建完整系统备份
tar -czf fangshan_backup_$(date +%Y%m%d).tar.gz \
    --exclude='node_modules' \
    --exclude='venv' \
    --exclude='*.log' \
    /path/to/bs_project/0330_01/
```

## 联系支持

如遇到部署问题，请联系：
- 开发者：[您的姓名]
- 指导教师：林忠副教授
- 邮箱：[contact@example.com]

更多技术文档请参考项目 `docs/` 目录。
