import fs from 'fs'
import path from 'path'

// ========== 【可选】如果你还需要坐标纠偏 WGS84 → GCJ02 ==========
const PI = 3.14159265358979323846
const A = 6378245.0
const EE = 0.006693421622965943

function isOutOfChina(lat, lon) {
  return lon < 72 || lon > 137.8347 || lat < 0.8293 || lat > 55.8271
}
function transformLat(x, y) {
  let ret = -100 + 2*x + 3*y + 0.2*y*y + 0.1*x*y + 0.2*Math.sqrt(Math.abs(x))
  ret += (20*Math.sin(6*x*PI) + 20*Math.sin(2*x*PI)) * 2/3
  ret += (20*Math.sin(y*PI) + 40*Math.sin(y/3*PI)) * 2/3
  ret += (160*Math.sin(y/12*PI) + 320*Math.sin(y/30*PI)) * 2/3
  return ret
}
function transformLon(x, y) {
  let ret = 300 + x + 2*y + 0.1*x*x + 0.1*x*y + 0.1*Math.sqrt(Math.abs(x))
  ret += (20*Math.sin(6*x*PI) + 20*Math.sin(2*x*PI)) * 2/3
  ret += (20*Math.sin(x*PI) + 40*Math.sin(x/3*PI)) * 2/3
  ret += (150*Math.sin(x/12*PI) + 300*Math.sin(x/30*PI)) * 2/3
  return ret
}
function wgs84ToGcj02(lat, lon) {
  if (isOutOfChina(lat, lon)) return [lat, lon]
  let dLat = transformLat(lon-105, lat-35)
  let dLon = transformLon(lon-105, lat-35)
  const radLat = lat / 180 * PI
  let magic = Math.sin(radLat)
  magic = 1 - EE * magic * magic
  const sqrtMagic = Math.sqrt(magic)
  dLat = (dLat * 180) / ((A*(1-EE))/(magic*sqrtMagic)*PI)
  dLon = (dLon * 180) / (A/sqrtMagic * Math.cos(radLat)*PI)
  return [lat + dLat, lon + dLon]
}

// ========== 工具函数：两点距离 ==========
function distance(lon1, lat1, lon2, lat2) {
  const R = 6371000
  const dLat = (lat2 - lat1) * Math.PI / 180
  const dLon = (lon2 - lon1) * Math.PI / 180
  const a =
    Math.sin(dLat/2) * Math.sin(dLat/2) +
    Math.cos(lat1*Math.PI/180) * Math.cos(lat2*Math.PI/180) *
    Math.sin(dLon/2) * Math.sin(dLon/2)
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a))
}

// ========== 主逻辑：GeoJSON → nodes + edges ==========
async function convert() {
  const __dirname = path.dirname(new URL(import.meta.url).pathname)
  const geojson = JSON.parse(fs.readFileSync(path.join(__dirname, 'map.geojson'), 'utf8'))

  const nodes = []
  const edges = []
  const nodeMap = new Map()
  let nodeId = 1

  function getNodeId(lon, lat) {
    const key = `${lon.toFixed(7)},${lat.toFixed(7)}`
    if (nodeMap.has(key)) return nodeMap.get(key)
    const id = nodeId++
    nodeMap.set(key, id)
    nodes.push({ id, lon, lat })
    return id
  }

  for (const f of geojson.features) {
    const coords = f.geometry?.coordinates
    if (!coords) continue

    let lineCoords = []
    if (f.geometry.type === 'LineString') lineCoords = [coords]
    else if (f.geometry.type === 'MultiLineString') lineCoords = coords

    for (const line of lineCoords) {
      for (let i=0; i<line.length-1; i++) {
        const p1 = line[i]
        const p2 = line[i+1]
        let lon1 = p1[0], lat1 = p1[1]
        let lon2 = p2[0], lat2 = p2[1]

        // 【开启纠偏】打开下面 2 行
        // [lat1, lon1] = wgs84ToGcj02(lat1, lon1)
        // [lat2, lon2] = wgs84ToGcj02(lat2, lon2)

        const u = getNodeId(lon1, lat1)
        const v = getNodeId(lon2, lat2)
        const d = distance(lon1, lat1, lon2, lat2)

        edges.push({ u, v, length: d })
        edges.push({ u:v, v:u, length: d })
      }
    }
  }

  const output = { nodes, edges }
  fs.writeFileSync(path.join(__dirname, 'networks.json'), JSON.stringify(output, null, 2))
  console.log(`✅ 转换完成！`)
  console.log(`📊 节点数：${nodes.length}`)
  console.log(`🔗 边数：${edges.length}`)
  console.log(`📄 输出：networks.json`)
}

convert()