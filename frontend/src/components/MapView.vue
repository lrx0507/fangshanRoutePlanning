<template>
  <div class="map-container">
    <div ref="mapRef" class="map"></div>
    
    <div class="map-controls">
      <el-card class="control-panel">
        <template #header>
          <div class="card-header">
            <span>路径规划</span>
            <el-button 
              v-if="planningResult" 
              type="primary" 
              size="small" 
              @click="exportGPX"
              :loading="exportLoading"
            >
              <Download /> 导出GPX
            </el-button>
          </div>
        </template>
        
        <div class="planning-form">
          <div class="point-input">
            <label>起点:</label>
            <el-input
              v-model="startPointText"
              placeholder="在地图上点击选择起点"
              readonly
            />
            <el-button @click="clearStartPoint" size="small" type="danger">清除</el-button>
          </div>
          
          <div class="point-input">
            <label>终点:</label>
            <el-select
              v-model="selectedEndPOI"
              placeholder="选择目标POI"
              filterable
              clearable
              @change="onEndPOIChange"
            >
              <el-option
                v-for="poi in nearbyPOIs"
                :key="poi.id"
                :label="poi.name"
                :value="poi.id"
              >
                <span>{{ poi.name }}</span>
                <span style="color: #8492a6; font-size: 12px;">
                  {{ poi.distance }}m - {{ poi.type }}
                </span>
              </el-option>
            </el-select>
          </div>
          
          <div class="strategy-selection">
            <label>规划策略:</label>
            <el-radio-group v-model="planningStrategy">
              <el-radio label="shortest">最短距离</el-radio>
              <el-radio label="gentlest_slope">坡度最平缓</el-radio>
            </el-radio-group>
          </div>
          
          <el-button 
            type="primary" 
            @click="planPath" 
            :disabled="!canPlan"
            :loading="planningLoading"
            block
          >
            开始规划
          </el-button>
          
          <el-button 
            v-if="planningResult"
            @click="clearResult" 
            type="info"
            block
          >
            清除路径
          </el-button>
        </div>
        
        <div v-if="planningResult" class="planning-result">
          <el-divider>规划结果</el-divider>
          <div class="result-stats">
            <div class="stat-item">
              <span class="label">总距离:</span>
              <span class="value">{{ (planningResult.total_distance / 1000).toFixed(2) }}km</span>
            </div>
            <div class="stat-item">
              <span class="label">总爬升:</span>
              <span class="value">{{ planningResult.total_ascent?.toFixed(1) || 0 }}m</span>
            </div>
            <div class="stat-item">
              <span class="label">总下降:</span>
              <span class="value">{{ planningResult.total_descent?.toFixed(1) || 0 }}m</span>
            </div>
            <div class="stat-item">
              <span class="label">最大坡度:</span>
              <span class="value">{{ planningResult.max_slope?.toFixed(1) || 0 }}%</span>
            </div>
            <div class="stat-item">
              <span class="label">预计时间:</span>
              <span class="value">{{ planningResult.estimated_time || 0 }}分钟</span>
            </div>
            <div class="stat-item">
              <span class="label">难度等级:</span>
              <el-rate 
                v-model="planningResult.difficulty_level" 
                disabled 
                show-score 
                text-color="#ff9900"
              />
            </div>
          </div>

          <div v-if="Object.keys(elevationChartOption).length" class="elevation-chart-wrap">
            <el-divider content-position="left"><span class="chart-title">高程剖面</span></el-divider>
            <VChart class="elevation-chart" :option="elevationChartOption" autoresize />
          </div>
        </div>
      </el-card>
      
      <el-card v-if="slopeColorLegend.length" class="legend-panel">
        <template #header>
          <span>坡度图例</span>
        </template>
        <div class="slope-legend">
          <div 
            v-for="item in slopeColorLegend" 
            :key="item.description"
            class="legend-item"
          >
            <div 
              class="color-box" 
              :style="{ backgroundColor: item.color }"
            ></div>
            <span>{{ item.description }}</span>
          </div>
        </div>
      </el-card>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import Map from 'ol/Map'
import View from 'ol/View'
import TileLayer from 'ol/layer/Tile'
import VectorLayer from 'ol/layer/Vector'
import VectorSource from 'ol/source/Vector'
import XYZ from 'ol/source/XYZ'
import { fromLonLat, toLonLat } from 'ol/proj'
import { Feature } from 'ol'
import { Point, LineString } from 'ol/geom'
import { Style, Circle,Icon, Fill, Stroke, Text } from 'ol/style'
import GeoJSON from 'ol/format/GeoJSON'
import { api } from '@/utils/api'

import { useRoute } from 'vue-router'


use([LineChart, GridComponent, TooltipComponent, CanvasRenderer])
const route = useRoute()
// 地图
const mapRef = ref<any>(null)
let map: Map | null = null

// 图层
let baseLayer: TileLayer<XYZ>
let poiLayer: VectorLayer<VectorSource>
let routeLayer: VectorLayer<VectorSource>
let startPointLayer: VectorLayer<VectorSource>
let roadNetworkLayer: VectorLayer<VectorSource>

// 数据源
let poiSource: VectorSource
let routeSource: VectorSource  
let startPointSource: VectorSource

// 规划
const startPoint = ref<[number, number] | null>(null)
const endPoint = ref<[number, number] | null>(null)
const startPointText = ref('')
const selectedEndPOI = ref<number | null>(null)
const planningStrategy = ref<'shortest' | 'gentlest_slope'>('shortest')
const planningLoading = ref(false)
const exportLoading = ref(false)
const planningResult = ref<any>(null)

// POI
const nearbyPOIs = ref<any[]>([])
const slopeColorLegend = ref<any[]>([])

// ✅ 方山山体+核心徒步路网 精准边界（WGS84经纬度）
const FANGSHAN_BOUNDS = {
  minLng: 118.860,  // 西边界（山脚）
  maxLng: 118.895,  // 东边界（山脚）
  minLat: 31.880,   // 南边界（山脚）
  maxLat: 31.910    // 北边界（山顶/定林寺）
}

// 计算
/*
const canPlan = computed(() => {
  return !!startPoint.value && !!selectedEndPOI.value
})
*/

const canPlan = computed(() => {
  // 如果有 endPoint 坐标，即使没选下拉框，也应该允许规划（针对自定义终点或自动加载场景）
  return !!startPoint.value && (!!selectedEndPOI.value || !!endPoint.value)
})

// 3. 添加策略监听器：当策略改变且起终点存在时，自动重新规划
watch(planningStrategy, async (newStrategy, oldStrategy) => {
  // 避免初始化时触发，或者确保起终点都已就绪
  if (oldStrategy && startPoint.value && endPoint.value) {
    await planPath()
  }
})

const elevationChartOption = computed(() => {
  if (!planningResult.value?.path_points?.length) return {}
  const pts = planningResult.value.path_points
  const hasData = pts.some((p: any) => p.elevation != null)
  if (!hasData) return {}

  const xData = pts.map((p: any) => (p.cumulative_distance / 1000).toFixed(2))
  const yData = pts.map((p: any) => p.elevation ?? 0)
  const minY = Math.max(0, Math.min(...yData) - 20)
  const maxY = Math.max(...yData) + 20

  return {
    grid: { top: 15, right: 12, bottom: 28, left: 48 },
    xAxis: {
      type: 'category',
      data: xData,
      axisLabel: { fontSize: 10, formatter: (v: string) => `${v}km` }
    },
    yAxis: {
      type: 'value',
      name: '海拔(m)',
      min: minY, max: maxY,
      nameTextStyle: { fontSize: 10, color: '#909399' },
      axisLabel: { fontSize: 10, formatter: (v: number) => `${v}m` }
    },
    series: [{
      type: 'line',
      data: yData,
      smooth: true,
      areaStyle: { opacity: 0.25, color: '#409EFF' },
      lineStyle: { color: '#409EFF', width: 2 },
      itemStyle: { color: '#409EFF' },
      symbol: 'circle',
      symbolSize: 5
    }],
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) =>
        `累计: ${params[0].axisValue}km<br/>海拔: <b>${params[0].value}m</b>`
    }
  }
})

// 样式
const createPOIStyle = (feature: any) => {
  const poiType = feature.get('type')
  const iconMap: { [key: string]: string } = {
    entrance: '/icons/entrance.png',
    viewpoint: '/icons/viewpoint.png',
    rest_area: '/icons/rest_area.png',
    attraction: '/icons/attraction.png',
    exit: '/icons/exit.png',
    default: '/icons/default.png'
  }
  const iconSrc = iconMap[poiType] || iconMap['default']

  return new Style({
    image: new Icon({
      src: iconSrc,
      scale: 0.03, // 调整图标大小，根据需要修改
      anchor: [0.5, 1], // 锚点设置：水平居中，底部对齐坐标点
      anchorXUnits: 'fraction',
      anchorYUnits: 'fraction'
    }),
    text: new Text({
      text: feature.get('name'),
      offsetY: -35, // 因为图标比圆圈高，文字需要再往上移一点
      font: '12px Arial',
      fill: new Fill({ color: '#333' }),
      stroke: new Stroke({ color: '#fff', width: 2 })
    })
  })
}

const createRouteStyle = (feature: any) => {
  const slopeColor = feature.get('slope_color') || '#1976D2'
  return new Style({
    stroke: new Stroke({ color: slopeColor, width: 4 ,lineCap: 'round'})
  })
}

const createStartPointStyle = () => {
  return new Style({
    image: new Circle({
      radius: 10,
      fill: new Fill({ color: '#4CAF50' }),
      stroke: new Stroke({ color: '#fff', width: 3 })
    }),
    text: new Text({
      text: '起点',
      offsetY: -30,
      font: 'bold 14px Arial',
      fill: new Fill({ color: '#4CAF50' }),
      stroke: new Stroke({ color: '#fff', width: 2 })
    })
  })
}

// 初始化
onMounted(async () => {
  initMap()
  await loadPOIs()
  await loadSlopeColorLegend()


  // --- 新增逻辑：处理从POI列表跳转过来的定位请求 ---
  const { lat, lng, zoom } = route.query
  
  if (lat && lng) {
    const targetLat = Number(lat)
    const targetLng = Number(lng)
    // 如果URL没传zoom，默认使用16，否则使用URL传来的值
    const targetZoom = zoom ? Number(zoom) : 16 

    // 验证坐标有效性
    if (!isNaN(targetLat) && !isNaN(targetLng)) {
      // 稍微延迟以确保地图容器完全渲染
      setTimeout(() => {
        if (map) {
          const view = map.getView()
          
          // 使用 animate 方法平滑移动地图中心并缩放
          view.animate({
            center: fromLonLat([targetLng, targetLat]), // 将经纬度转换为地图投影坐标
            zoom: targetZoom,
            duration: 1000 // 动画持续时间，单位毫秒
          })
        }
      }, 500)
    }
  }

  // 2. 检查是否有来自特色路线的参数
  //const { startLng, startLat, endLng, endLat, sourceRoute } = route.query
  const { startLng, startLat, endLng, endLat, strategy: urlStrategy, sourceRoute } = route.query
  if (startLng && startLat && endLng && endLat) {
    const sLng = Number(startLng)
    const sLat = Number(startLat)
    const eLng = Number(endLng)
    const eLat = Number(endLat)
    
    // 设置起点
    startPoint.value = [sLng, sLat]
    startPointText.value = `${sLat.toFixed(6)}, ${sLng.toFixed(6)}`
    
    // 在地图上绘制起点标记
    startPointSource.clear()
    const startFeature = new Feature({
      geometry: new Point(fromLonLat([sLng, sLat]))
    })
    startPointSource.addFeature(startFeature)
    
    // 设置终点 (注意：这里只是设置了坐标变量，如果需要显示终点Marker，需类似处理 endPointSource)
    endPoint.value = [eLng, eLat]
    
    // 如果有终点选择器，可能需要根据坐标反向查找最近的POI或者仅显示坐标
// --- 关键：尝试根据终点坐标查找最近的 POI 并选中 ---
    // 这样可以让 UI 上的下拉框显示对应的 POI，满足原有的交互逻辑
    try {
      // 复用 findNearbyPOIs 逻辑，但针对终点坐标
      const res = await api.poi.getNearby(eLng, eLat, { radius: 50 }) // 缩小半径以精确匹配
      const nearby = res.data.data
      
      if (nearby && nearby.length > 0) {
        // 找到最近的 POI
        const nearestPoi = nearby[0]
        selectedEndPOI.value = nearestPoi.id
        
        // 确保 nearbyPOIs 列表中包含这个 POI，以便下拉框能渲染出名字
        // 如果不在当前列表，手动推入或重新加载附近列表
        if (!nearbyPOIs.value.find(p => p.id === nearestPoi.id)) {
           // 简单处理：将找到的 POI 加入列表，或者重新调用 findNearbyPOIs(sLng, sLat) 可能会覆盖
           // 这里为了稳妥，我们只设置 ID，下拉框如果找不到 ID 可能会显示空白，但规划功能不受影响
           // 更好的做法是更新 nearbyPOIs 列表
           nearbyPOIs.value = [nearestPoi, ...nearbyPOIs.value] 
        }
      } else {
        // 如果附近没有 POI，清空选择，但保留 endPoint 坐标
        selectedEndPOI.value = null
        ElMessage.info('终点位于非 POI 区域，将直接导航至坐标点')
      }
    } catch (error) {
      console.error('查找终点 POI 失败', error)
      selectedEndPOI.value = null
    }
// --- 设置策略 ---
    if (urlStrategy === 'gentlest_slope' || urlStrategy === 'shortest') {
      planningStrategy.value = urlStrategy as any
    }
    // 这里简单处理：提示用户
    ElMessage.success(`已加载路线 "${sourceRoute}" 的起终点，请点击“开始规划”生成路径`)
     // --- 自动开始规划 ---
    await nextTick() // 等待 DOM 和响应式数据更新
    await planPath()
  }
})

onUnmounted(() => {
  if (map) {
    map.setTarget(undefined)
    map = null
  }
})

function initMap() {
  // 天地图底图（替换成你的KEY）
//  const TDT_KEY = "TIANDITU_API_KEY=531f8cf34d45363c78ce8850ed485b75"
  
 // baseLayer = new TileLayer({
   // source: new XYZ({
    //  url: `https://t0.tianditu.gov.cn/vec_w/wmts?SERVICE=WMTS&REQUEST=GetTile&VERSION=1.0.0&LAYER=vec&STYLE=default&TILEMATRIXSET=w&FORMAT=tiles&TILECOL={x}&TILEROW={y}&TILEMATRIX={z}&tk=${TDT_KEY}`,
    //  maxZoom: 18
    //})
  //})
 // 创建底图图层（高德地图，国内可用）
  baseLayer = new TileLayer({
    source: new XYZ({
      url: 'https://webrd01.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scale=1&style=8&x={x}&y={y}&z={z}',
      attributions: '© 高德地图',
      maxZoom: 19
    })
  })
  // 数据源
  poiSource = new VectorSource()
  routeSource = new VectorSource()
  startPointSource = new VectorSource()

  // 路网
  const roadNetworkSource = new VectorSource({
    url: '/map.geojson',
    format: new GeoJSON()
  })

  roadNetworkLayer = new VectorLayer({
    source: roadNetworkSource,
    style: new Style({
      stroke: new Stroke({
        color: 'rgba(25, 118, 210, 0.7)',
        width: 2
      })
    }),
    zIndex: 1
  })

  // POI
  poiLayer = new VectorLayer({
    source: poiSource,
    style: createPOIStyle
  })

  routeLayer = new VectorLayer({
    source: routeSource,
    style: createRouteStyle,
    zIndex: 10
  })

  startPointLayer = new VectorLayer({
    source: startPointSource,
    style: createStartPointStyle
  })

  // 地图
  map = new Map({
    target: mapRef.value,
    layers: [baseLayer, roadNetworkLayer, routeLayer, poiLayer, startPointLayer],
    view: new View({
      center: fromLonLat([118.8760, 31.9040]),
      zoom: 15,
      minZoom: 12,
      maxZoom: 20
    })
  })

  map.on('singleclick', onMapClick)
  drawFangshanBoundary()
}

const drawFangshanBoundary = () => {
  const corners = [
    fromLonLat([FANGSHAN_BOUNDS.minLng, FANGSHAN_BOUNDS.minLat]),
    fromLonLat([FANGSHAN_BOUNDS.maxLng, FANGSHAN_BOUNDS.minLat]),
    fromLonLat([FANGSHAN_BOUNDS.maxLng, FANGSHAN_BOUNDS.maxLat]),
    fromLonLat([FANGSHAN_BOUNDS.minLng, FANGSHAN_BOUNDS.maxLat]),
    fromLonLat([FANGSHAN_BOUNDS.minLng, FANGSHAN_BOUNDS.minLat])
  ]
  const boundaryFeature = new Feature({ geometry: new LineString(corners) })
  boundaryFeature.setStyle(new Style({
    stroke: new Stroke({ color: '#2196F3', width: 2, lineDash: [8, 6] })
  }))
  routeSource.addFeature(boundaryFeature)
}

const isWithinFangshanBounds = (lng: number, lat: number): boolean => {
  return lng >= FANGSHAN_BOUNDS.minLng && lng <= FANGSHAN_BOUNDS.maxLng
    && lat >= FANGSHAN_BOUNDS.minLat && lat <= FANGSHAN_BOUNDS.maxLat
}

const onMapClick = async (evt: any) => {
  const coordinate = evt.coordinate
  const lonLat = toLonLat(coordinate)
  const [lng, lat] = lonLat

  if (startPoint.value) return
  if (!isWithinFangshanBounds(lng, lat)) {
    ElMessage.warning('请在蓝色虚线框内选择起点')
    return
  }

  startPoint.value = [lng, lat]
  startPointText.value = `${lat.toFixed(6)}, ${lng.toFixed(6)}`
  startPointSource.clear()
  startPointSource.addFeature(new Feature({ geometry: new Point(coordinate) }))
  await findNearbyPOIs(lng, lat)
}

const loadPOIs = async () => {
  try {
    const res = await api.poi.getList({ active_only: true })
    const pois = res.data.data
    poiSource.clear()
    pois.forEach((poi: any) => {
      const f = new Feature({
        geometry: new Point(fromLonLat([poi.lng, poi.lat])),
        id: poi.id, name: poi.name, type: poi.type
      })
      poiSource.addFeature(f)
    })
  } catch (e) { console.error('POI加载失败', e) }
}

const findNearbyPOIs = async (lng: number, lat: number) => {
  try {
    const res = await api.poi.getNearby(lng, lat, { radius: 2000 })
    nearbyPOIs.value = res.data.data
  } catch (e) { console.error(e) }
}

const loadSlopeColorLegend = async () => {
  try {
    const res = await api.planning.slopeColors()
    slopeColorLegend.value = res.data.legend
  } catch (e) { console.error(e) }
}

const onEndPOIChange = (poiId: number | null) => {
  if (!poiId) {
    endPoint.value = null
    return
  }
  const poi = nearbyPOIs.value.find(p => p.id === poiId)
  if (poi) endPoint.value = [poi.lng, poi.lat]
}

const planPath = async () => {
  if (!startPoint.value || !endPoint.value) {
    ElMessage.warning('请选择起点和终点')
    return
  }
  planningLoading.value = true
  try {
    const res = await api.planning.planPath({
      start_lng: startPoint.value[0],
      start_lat: startPoint.value[1],
      end_lng: endPoint.value[0],
      end_lat: endPoint.value[1],
      strategy: planningStrategy.value
    })
    if (res.data.success) {
      planningResult.value = res.data.data
      displayRoute(res.data.data)
      ElMessage.success('规划成功')
    }
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '失败')
  } finally {
    planningLoading.value = false
  }
}

//const displayRoute = (data: any) => {
//  routeSource.clear()
//  const pts = data.path_points
  //if (!pts || pts.length < 2) return

//  const lastNode  = pts[pts.length - 1]

  //startPointSource.clear()
  //startPointSource.addFeature(new Feature({
   // geometry: new Point(fromLonLat([pts[0].lng, pts[0].lat]))
  //}))
  
// 1. 更新起点标记（吸附到路网节点）
 // startPointSource.clear()
  //const firstNode = pts[0]
  //startPointSource.addFeature(new Feature({
   // geometry: new Point(fromLonLat([firstNode.lng, firstNode.lat]))
 // }));
  //const snappedFeature = new Feature({ geometry: new Point(fromLonLat([firstNode.lng, firstNode.lat])) })
  //startPointSource.addFeature(snappedFeature)


  //pts.forEach((p: any, i: number) => {
    //if (i < pts.length - 1) {
      //const line = new LineString([
        //fromLonLat([p.lng, p.lat]),
        //fromLonLat([pts[i+1].lng, pts[i+1].lat])
     // ])
      //const f = new Feature({ geometry: line })
      //f.set('slope_color', p.slope_color)
    //  routeSource.addFeature(f)
   // }
 // })
  // 2. 绘制虚线：原始点击位置 → 第一个路网节点
  //if (startPoint.value) {
    //const snapLine = new Feature({ geometry: new LineString([fromLonLat(startPoint.value), fromLonLat([firstNode.lng, firstNode.lat])]) })
   // snapLine.setStyle(new Style({ stroke: new Stroke({ color: '#4CAF50', width: 2, lineDash: [6, 4] }) }))
    //routeSource.addFeature(snapLine)
 // }

  // 3. ✅ 核心：按坡度分段着色绘制路网路线
  //for (let i = 0; i < pts.length - 1; i++) {
    //const p1 = pts[i]
    //const p2 = pts[i + 1]
    
   // const seg = new Feature({
     // geometry: new LineString([
     //   fromLonLat([p1.lng, p1.lat]), 
     //   fromLonLat([p2.lng, p2.lat])
      //]),
      // 关键：将后端返回的颜色存入 feature 属性
   //   slope_color: p1.slope_color || '#1976D2' 
 //   })
    
    // 可选：如果希望每段独立样式，可以直接 setStyle，否则依赖图层样式函数
    // seg.setStyle(createRouteStyle(seg)) 
    
   // routeSource.addFeature(seg)
  //}
  // 4. 绘制虚线：最后路网节点 → 终点POI
 // if (endPoint.value) {
   // const endLine = new Feature({ geometry: new LineString([fromLonLat([lastNode.lng, lastNode.lat]), fromLonLat(endPoint.value)]) })
    //endLine.setStyle(new Style({ stroke: new Stroke({ color: '#F44336', width: 2, lineDash: [6, 4] }) }))
    //routeSource.addFeature(endLine)
 // }

  // 5. 自适应视野
 // const allCoords = [
   // ...(startPoint.value ? [fromLonLat(startPoint.value)] : []),
   // ...pts.map((p: any) => fromLonLat([p.lng, p.lat])),
   // ...(endPoint.value ? [fromLonLat(endPoint.value)] : [])
 // ]
 //if (map) {
 // map.getView().fit(new LineString(allCoords).getExtent(), { 
   // padding: [60, 60, 60, 60] 
 // })
//}
//}

const displayRoute = (data: any) => {
  routeSource.clear();
  
  const pts = data.path_points;
  if (!pts || pts.length < 2) return;

  const firstNode = pts[0];
  startPointSource.clear();
  startPointSource.addFeature(new Feature({
    geometry: new Point(fromLonLat([firstNode.lng, firstNode.lat]))
  }));

  // 按坡度分段上色（修复颜色 + 修复 TS 报错）
  for (let i = 0; i < pts.length - 1; i++) {
    const p1: any = pts[i];
    const p2: any = pts[i + 1];
    
    const seg = new Feature({
      geometry: new LineString([
        fromLonLat([p1.lng, p1.lat]),
        fromLonLat([p2.lng, p2.lat])
      ])
    });

    const color = p1.slope_color || '#1976D2';
    
    seg.setStyle(new Style({
      stroke: new Stroke({
        color: color,
        width: 5,
        lineCap: 'round'
      })
    }));

    routeSource.addFeature(seg);
  }

  // 自适应视野（修复 TS 报错）
  const allCoords = pts.map((point: any) => fromLonLat([point.lng, point.lat]));
  if (map && allCoords.length) {
    map.getView().fit(new LineString(allCoords).getExtent(), {
      padding: [60, 60, 60, 60]
    });
  }
};const exportGPX = async () => {
  if (!planningResult.value) {
    ElMessage.warning('无路径可导出')
    return
  }
  exportLoading.value = true
  try {
    const res = await api.planning.exportGPX({
      start_lng: startPoint.value![0],
      start_lat: startPoint.value![1],
      end_lng: endPoint.value![0],
      end_lat: endPoint.value![1],
      strategy: planningStrategy.value
    })
    const blob = new Blob([res.data], { type: 'application/gpx+xml' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `方山徒步路线_${new Date().toISOString().split('T')[0]}.gpx`
    a.click()
    URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  } finally {
    exportLoading.value = false
  }
}

const clearStartPoint = () => {
  startPoint.value = null
  startPointText.value = ''
  selectedEndPOI.value = null
  endPoint.value = null
  nearbyPOIs.value = []
  startPointSource.clear()
  clearResult()
}

const clearResult = () => {
  planningResult.value = null
  routeSource.clear()
  drawFangshanBoundary()
}
</script>

<style scoped>
.map-container {
  position: relative;
  height: 100vh;
  width: 100vw;
  margin: 0;
  padding: 0;
  overflow: hidden;
}
.map { width: 100%; height: 100%; }
.map-controls {
  position: absolute;
  top: 20px; right: 20px;
  width: 350px;
  max-height: calc(100vh - 100px);
  overflow-y: auto;
  z-index: 1000;
  background: rgba(255,255,255,0.95);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 20px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.15);
}
.control-panel, .legend-panel {
  margin-bottom: 15px;
  border-radius: 12px;
  background: #fff;
  border: none;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.planning-form {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.point-input {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.point-input label {
  font-weight: 600;
  color: #444;
}
.strategy-selection label {
  font-weight: 600;
  margin-bottom: 8px;
  display: block;
}
.result-stats {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.stat-item {
  display: flex;
  justify-content: space-between;
}
.slope-legend {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.legend-item {
  display: flex;
  align-items: center;
  gap: 10px;
}
.color-box {
  width: 22px;
  height: 14px;
  border-radius: 3px;
}
.elevation-chart {
  width: 100%;
  height: 130px;
}
</style>