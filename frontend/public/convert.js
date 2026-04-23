import fs from 'fs'
import path from 'path'

// ======================================
// 核心：WGS84 转 GCJ-02（火星坐标）
// ======================================
const PI = 3.1415926535897932384626433832795
const A = 6378245.0
const EE = 0.00669342162296594323

function isOutOfChina(lat, lon) {
  if (lon < 72.004 || lon > 137.8347) return true
  if (lat < 0.8293 || lat > 55.8271) return true
  return false
}

function transformLat(x, y) {
  let ret = -100.0 + 2.0 * x + 3.0 * y + 0.2 * y * y + 0.1 * x * y + 0.2 * Math.sqrt(Math.abs(x))
  ret += (20.0 * Math.sin(6.0 * x * PI) + 20.0 * Math.sin(2.0 * x * PI)) * 2.0 / 3.0
  ret += (20.0 * Math.sin(y * PI) + 40.0 * Math.sin(y / 3.0 * PI)) * 2.0 / 3.0
  ret += (160.0 * Math.sin(y / 12.0 * PI) + 320 * Math.sin(y * PI / 30.0)) * 2.0 / 3.0
  return ret
}

function transformLon(x, y) {
  let ret = 300.0 + x + 2.0 * y + 0.1 * x * x + 0.1 * x * y + 0.1 * Math.sqrt(Math.abs(x))
  ret += (20.0 * Math.sin(6.0 * x * PI) + 20.0 * Math.sin(2.0 * x * PI)) * 2.0 / 3.0
  ret += (20.0 * Math.sin(x * PI) + 40.0 * Math.sin(x / 3.0 * PI)) * 2.0 / 3.0
  ret += (150.0 * Math.sin(x / 12.0 * PI) + 300.0 * Math.sin(x / 30.0 * PI)) * 2.0 / 3.0
  return ret
}

function wgs84ToGcj02(wgLat, wgLon) {
  const lat = parseFloat(wgLat)
  const lon = parseFloat(wgLon)

  if (isOutOfChina(lat, lon)) return [lat, lon]

  let dLat = transformLat(lon - 105.0, lat - 35.0)
  let dLon = transformLon(lon - 105.0, lat - 35.0)
  const radLat = lat / 180.0 * PI
  let magic = Math.sin(radLat)
  magic = 1 - EE * magic * magic
  const sqrtMagic = Math.sqrt(magic)
  dLat = (dLat * 180.0) / ((A * (1 - EE)) / (magic * sqrtMagic) * PI)
  dLon = (dLon * 180.0) / (A / sqrtMagic * Math.cos(radLat) * PI)

  const mgLat = lat + dLat
  const mgLon = lon + dLon
  return [mgLat, mgLon]
}

// ======================================
// 读取 GeoJSON 并转换所有坐标
// ======================================
function convertGeoJSONCoords(geojson) {
  function convertCoords(coords) {
    if (typeof coords[0] === 'number') {
      const [lat, lng] = wgs84ToGcj02(coords[1], coords[0])
      return [lng, lat]
    }
    return coords.map(c => convertCoords(c))
  }

  geojson.features.forEach(f => {
    if (f.geometry) {
      f.geometry.coordinates = convertCoords(f.geometry.coordinates)
    }
  })
  return geojson
}

// ======================================
// 主程序
// ======================================
const __dirname = path.dirname(new URL(import.meta.url).pathname)
const inputFile = path.join(__dirname, 'map.geojson')
const outputFile = path.join(__dirname, 'map_gcj02.geojson')

if (!fs.existsSync(inputFile)) {
  console.error('❌ 请把 map.geojson 放在和 convert.js 同一个文件夹')
  process.exit(1)
}

const raw = fs.readFileSync(inputFile, 'utf8')
const geojson = JSON.parse(raw)
const fixed = convertGeoJSONCoords(geojson)

fs.writeFileSync(outputFile, JSON.stringify(fixed, null, 2), 'utf8')

console.log('✅ 转换完成！')
console.log('📄 新文件：map_gcj02.geojson')
console.log('🔄 替换到项目里即可解决偏移！')