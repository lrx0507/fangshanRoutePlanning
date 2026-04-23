import json
import math
import psycopg2

# ====================== 数据库配置 ======================
DB_CONFIG = {
    "host": "localhost",
    "database": "grad_project_db",
    "user": "samuel",
    "password": "123456",
    "port": 5432
}

def haversine_distance(lon1, lat1, lon2, lat2):
    R = 6371000
    dLat = math.radians(lat2 - lat1)
    dLon = math.radians(lon2 - lon1)
    a = math.sin(dLat/2) **2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dLon/2)** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

def import_network_to_db(networks_path: str):
    conn = None
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        with open(networks_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        nodes = data["nodes"]
        edges = data["edges"]
        print(f"读取成功：节点 {len(nodes)}，边 {len(edges)}")

        cur.execute("DELETE FROM road_network")
        conn.commit()

        node_map = {n["id"]: (n["lon"], n["lat"]) for n in nodes}
        count = 0

        for edge in edges:
            u = edge["u"]
            v = edge["v"]
            length = edge.get("length", 0)

            if u not in node_map or v not in node_map:
                continue

            lon1, lat1 = node_map[u]
            lon2, lat2 = node_map[v]

            # 生成 start_point 和 end_point
            start_wkt = f"SRID=4326;POINT({lon1} {lat1})"
            end_wkt = f"SRID=4326;POINT({lon2} {lat2})"
            line_wkt = f"SRID=4326;LINESTRING({lon1} {lat1}, {lon2} {lat2})"

            # ✅ 这里修复了：补上 start_point 和 end_point
            cur.execute("""
                INSERT INTO road_network
                (start_point, end_point, line_geometry, avg_slope, distance, road_type, surface_type, is_active)
                VALUES
                (ST_GeomFromText(%s), ST_GeomFromText(%s), ST_GeomFromText(%s), %s, %s, 'trail', 'natural', true)
            """, (start_wkt, end_wkt, line_wkt, 3.0, round(length, 2)))
            count += 1

        conn.commit()
        print(f"✅ 导入完成！共导入 {count} 条道路！")

    except Exception as e:
        if conn:
            conn.rollback()
        print(f"❌ 错误：{e}")
    finally:
        if conn:
            conn.close()

if __name__ == "__main__":
    import_network_to_db("/Users/samuel/Documents/gradProject/0330_01/backend/networks.json")