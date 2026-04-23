-- 南京方山徒步系统数据库初始化脚本
-- 启用PostGIS扩展
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- 用户表
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    nickname VARCHAR(100),
    avatar_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- 管理员表
CREATE TABLE admins (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'scenic_admin', -- scenic_admin, system_admin
    management_scope TEXT, -- JSON格式存储管理范围
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- 景区表
CREATE TABLE scenic_areas (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    center_point GEOMETRY(POINT, 4326), -- 中心点坐标
    boundary GEOMETRY(POLYGON, 4326), -- 景区边界
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- POI兴趣点表
CREATE TABLE pois (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL, -- entrance, viewpoint, rest_area, exit, etc.
    description TEXT,
    location GEOMETRY(POINT, 4326) NOT NULL,
    elevation DECIMAL(8,2), -- 海拔高度(米)
    scenic_area_id INTEGER REFERENCES scenic_areas(id),
    facilities TEXT, -- JSON格式存储设施信息
    image_url VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- 特色路线表
CREATE TABLE featured_routes (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    route_geometry GEOMETRY(LINESTRING, 4326) NOT NULL,
    total_distance DECIMAL(10,2), -- 总距离(米)
    total_ascent DECIMAL(8,2), -- 总爬升(米)
    total_descent DECIMAL(8,2), -- 总下降(米)
    difficulty_level INTEGER DEFAULT 1, -- 1-5难度等级
    estimated_time INTEGER, -- 预计时间(分钟)
    tags TEXT, -- JSON格式存储标签
    cover_image VARCHAR(255),
    scenic_area_id INTEGER REFERENCES scenic_areas(id),
    created_by INTEGER REFERENCES admins(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT true
);

-- 路线坐标点表(用于详细路线数据)
CREATE TABLE route_points (
    id SERIAL PRIMARY KEY,
    route_id INTEGER REFERENCES featured_routes(id) ON DELETE CASCADE,
    point_order INTEGER NOT NULL, -- 点的顺序
    location GEOMETRY(POINT, 4326) NOT NULL,
    elevation DECIMAL(8,2),
    slope_gradient DECIMAL(5,2), -- 坡度百分比
    cumulative_distance DECIMAL(10,2), -- 累计距离(米)
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 用户规划轨迹表
CREATE TABLE user_tracks (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    start_point GEOMETRY(POINT, 4326) NOT NULL,
    end_point GEOMETRY(POINT, 4326) NOT NULL,
    planning_strategy VARCHAR(20) NOT NULL, -- shortest, gentlest_slope
    track_geometry GEOMETRY(LINESTRING, 4326) NOT NULL,
    total_distance DECIMAL(10,2),
    total_ascent DECIMAL(8,2),
    total_descent DECIMAL(8,2),
    max_slope DECIMAL(5,2),
    avg_slope DECIMAL(5,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 轨迹采样点表(用于高程剖面和坡度分析)
CREATE TABLE track_sample_points (
    id SERIAL PRIMARY KEY,
    track_id INTEGER REFERENCES user_tracks(id) ON DELETE CASCADE,
    point_order INTEGER NOT NULL,
    location GEOMETRY(POINT, 4326) NOT NULL,
    elevation DECIMAL(8,2),
    slope_gradient DECIMAL(5,2),
    cumulative_distance DECIMAL(10,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- DEM高程数据表
CREATE TABLE elevation_data (
    id SERIAL PRIMARY KEY,
    location GEOMETRY(POINT, 4326) NOT NULL,
    elevation DECIMAL(8,2) NOT NULL,
    data_source VARCHAR(50) DEFAULT 'ASTER_GDEM_V3'
);

-- 坡度数据表
CREATE TABLE slope_data (
    id SERIAL PRIMARY KEY,
    location GEOMETRY(POINT, 4326) NOT NULL,
    slope_gradient DECIMAL(5,2) NOT NULL, -- 坡度百分比
    aspect DECIMAL(5,2), -- 坡向(度)
    data_source VARCHAR(50) DEFAULT 'CALCULATED_FROM_DEM'
);

-- 路网数据表(用于路径规划算法)
CREATE TABLE road_network (
    id SERIAL PRIMARY KEY,
    start_point GEOMETRY(POINT, 4326) NOT NULL,
    end_point GEOMETRY(POINT, 4326) NOT NULL,
    line_geometry GEOMETRY(LINESTRING, 4326) NOT NULL,
    distance DECIMAL(10,2),
    avg_slope DECIMAL(5,2),
    max_slope DECIMAL(5,2),
    road_type VARCHAR(20), -- trail, path, road
    surface_type VARCHAR(20), -- dirt, stone, paved
    difficulty INTEGER DEFAULT 1,
    is_active BOOLEAN DEFAULT true
);

-- 创建空间索引
CREATE INDEX idx_pois_location ON pois USING GIST (location);
CREATE INDEX idx_featured_routes_geometry ON featured_routes USING GIST (route_geometry);
CREATE INDEX idx_route_points_location ON route_points USING GIST (location);
CREATE INDEX idx_user_tracks_geometry ON user_tracks USING GIST (track_geometry);
CREATE INDEX idx_track_sample_points_location ON track_sample_points USING GIST (location);
CREATE INDEX idx_elevation_data_location ON elevation_data USING GIST (location);
CREATE INDEX idx_slope_data_location ON slope_data USING GIST (location);
CREATE INDEX idx_road_network_start ON road_network USING GIST (start_point);
CREATE INDEX idx_road_network_end ON road_network USING GIST (end_point);
CREATE INDEX idx_road_network_geometry ON road_network USING GIST (line_geometry);

-- 创建业务索引
CREATE INDEX idx_pois_type ON pois (type);
CREATE INDEX idx_pois_active ON pois (is_active);
CREATE INDEX idx_featured_routes_active ON featured_routes (is_active);
CREATE INDEX idx_user_tracks_strategy ON user_tracks (planning_strategy);
CREATE INDEX idx_user_tracks_created ON user_tracks (created_at);

-- 插入南京方山基础数据
INSERT INTO scenic_areas (name, description, center_point, created_at) VALUES 
('南京方山', '南京市江宁区方山风景区，是集自然风光、人文景观于一体的近郊山地公园', 
 ST_GeomFromText('POINT(118.7244 31.9527)', 4326), CURRENT_TIMESTAMP);

-- 插入示例POI数据
INSERT INTO pois (name, type, description, location, elevation, scenic_area_id, is_active) VALUES
('方山南入口', 'entrance', '方山风景区南门入口，有停车场和游客服务中心', ST_GeomFromText('POINT(118.7220 31.9500)', 4326), 45.2, 1, true),
('方山北入口', 'entrance', '方山风景区北门入口', ST_GeomFromText('POINT(118.7250 31.9580)', 4326), 38.5, 1, true),
('方山主峰观景台', 'viewpoint', '方山最高点，可俯瞰周边景色', ST_GeomFromText('POINT(118.7244 31.9527)', 4326), 208.1, 1, true),
('半山休息亭', 'rest_area', '半山腰休息点，有凉亭和座椅', ST_GeomFromText('POINT(118.7235 31.9515)', 4326), 125.3, 1, true),
('方山寺', 'attraction', '历史悠久的佛教寺庙', ST_GeomFromText('POINT(118.7258 31.9540)', 4326), 156.7, 1, true),
('东侧观景点', 'viewpoint', '可观赏日出的观景点', ST_GeomFromText('POINT(118.7280 31.9535)', 4326), 178.9, 1, true);

-- 创建系统管理员账户 (密码: admin123 的bcrypt hash)
INSERT INTO admins (username, password_hash, role, management_scope) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/h1CTTau5W', 'system_admin', '{"areas": ["all"]}');

-- 创建触发器函数用于更新updated_at字段
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为用户表创建触发器
CREATE TRIGGER update_users_updated_at BEFORE UPDATE ON users
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
