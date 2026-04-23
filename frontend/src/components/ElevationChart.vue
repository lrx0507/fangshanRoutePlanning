<template>
  <div class="elevation-chart">
    <el-card>
      <template #header>
        <div class="chart-header">
          <span>高程剖面图</span>
          <el-switch
            v-model="showSlope"
            active-text="坡度"
            inactive-text="高程"
            @change="updateChart"
          />
        </div>
      </template>
      
      <div
        ref="chartRef"
        :style="{ width: '100%', height: chartHeight + 'px' }"
      ></div>
      
      <div v-if="profileStats" class="profile-stats">
        <div class="stat-row">
          <div class="stat-item">
            <span class="label">总距离:</span>
            <span class="value">{{ (profileStats.total_distance / 1000).toFixed(2) }}km</span>
          </div>
          <div class="stat-item">
            <span class="label">总爬升:</span>
            <span class="value">{{ profileStats.total_ascent?.toFixed(1) || 0 }}m</span>
          </div>
          <div class="stat-item">
            <span class="label">总下降:</span>
            <span class="value">{{ profileStats.total_descent?.toFixed(1) || 0 }}m</span>
          </div>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch, nextTick } from 'vue'
import * as echarts from 'echarts'
import type { EChartsOption } from 'echarts'

interface ProfileData {
  distance: number
  elevation: number
  slope: number
  lng: number
  lat: number
}

interface ProfileStats {
  total_distance: number
  total_ascent: number
  total_descent: number
}

interface Props {
  profileData: ProfileData[]
  profileStats?: ProfileStats
  height?: number
}

const props = withDefaults(defineProps<Props>(), {
  height: 300
})

const emit = defineEmits<{
  pointHover: [point: ProfileData | null]
}>()

const chartRef = ref<HTMLDivElement>()
const showSlope = ref(false)
const chartHeight = ref(props.height)

let chartInstance: echarts.ECharts | null = null

onMounted(async () => {
  await nextTick()
  initChart()
})

onUnmounted(() => {
  if (chartInstance) {
    chartInstance.dispose()
    chartInstance = null
  }
})

watch(() => props.profileData, () => {
  updateChart()
}, { deep: true })

watch(() => props.height, (newHeight) => {
  chartHeight.value = newHeight
  if (chartInstance) {
    chartInstance.resize()
  }
})

const initChart = () => {
  if (!chartRef.value) return
  
  chartInstance = echarts.init(chartRef.value)
  
  // 添加鼠标事件监听
  chartInstance.on('mouseover', (params: any) => {
    if (params.dataIndex !== undefined && props.profileData[params.dataIndex]) {
      emit('pointHover', props.profileData[params.dataIndex])
    }
  })
  
  chartInstance.on('mouseout', () => {
    emit('pointHover', null)
  })
  
  updateChart()
}

const updateChart = () => {
  if (!chartInstance || !props.profileData.length) return
  
  const option: EChartsOption = {
    title: {
      text: showSlope.value ? '坡度剖面' : '高程剖面',
      left: 'center',
      textStyle: {
        fontSize: 16,
        fontWeight: 'normal'
      }
    },
    tooltip: {
      trigger: 'axis',
      formatter: (params: any) => {
        const data = params[0]
        const point = props.profileData[data.dataIndex]
        if (!point) return ''
        
        return `
          <div style="padding: 8px;">
            <div><strong>距离:</strong> ${(point.distance / 1000).toFixed(2)}km</div>
            <div><strong>高程:</strong> ${point.elevation?.toFixed(1) || 0}m</div>
            <div><strong>坡度:</strong> ${point.slope?.toFixed(1) || 0}%</div>
            <div><strong>坐标:</strong> ${point.lat.toFixed(6)}, ${point.lng.toFixed(6)}</div>
          </div>
        `
      },
      backgroundColor: 'rgba(0, 0, 0, 0.8)',
      borderColor: '#ccc',
      borderWidth: 1,
      textStyle: {
        color: '#fff'
      }
    },
    xAxis: {
      type: 'value',
      name: '距离 (km)',
      nameLocation: 'middle',
      nameGap: 30,
      axisLabel: {
        formatter: (value: number) => (value / 1000).toFixed(1)
      }
    },
    yAxis: {
      type: 'value',
      name: showSlope.value ? '坡度 (%)' : '高程 (m)',
      nameLocation: 'middle',
      nameGap: 50,
      axisLabel: {
        formatter: (value: number) => {
          return showSlope.value ? `${value.toFixed(1)}%` : `${value.toFixed(0)}m`
        }
      }
    },
    grid: {
      left: '80px',
      right: '30px',
      bottom: '60px',
      top: '60px'
    },
    series: [
      {
        type: 'line',
        name: showSlope.value ? '坡度' : '高程',
        data: props.profileData.map(point => [
          point.distance,
          showSlope.value ? (point.slope || 0) : (point.elevation || 0)
        ]),
        smooth: true,
        lineStyle: {
          width: 2,
          color: showSlope.value ? '#FF6B6B' : '#4ECDC4'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              {
                offset: 0,
                color: showSlope.value ? 'rgba(255, 107, 107, 0.3)' : 'rgba(78, 205, 196, 0.3)'
              },
              {
                offset: 1,
                color: showSlope.value ? 'rgba(255, 107, 107, 0.1)' : 'rgba(78, 205, 196, 0.1)'
              }
            ]
          }
        },
        emphasis: {
          focus: 'series',
          lineStyle: {
            width: 4
          }
        }
      }
    ],
    dataZoom: [
      {
        type: 'slider',
        show: true,
        xAxisIndex: [0],
        bottom: 10,
        start: 0,
        end: 100,
        height: 20,
        borderColor: '#ccc'
      },
      {
        type: 'inside',
        xAxisIndex: [0]
      }
    ]
  }
  
  // 如果显示坡度，添加坡度等级区域
  if (showSlope.value) {
    option.visualMap = {
      show: false,
      type: 'piecewise',
      pieces: [
        { min: 0, max: 5, color: '#00FF00' },
        { min: 5, max: 10, color: '#7FFF00' },
        { min: 10, max: 15, color: '#FFFF00' },
        { min: 15, max: 20, color: '#FF7F00' },
        { min: 20, max: 30, color: '#FF0000' },
        { min: 30, color: '#8B0000' }
      ],
      seriesIndex: 0,
      dimension: 1
    }
  }
  
  chartInstance.setOption(option)
}

// 导出方法供父组件使用
const exportChart = () => {
  if (chartInstance) {
    const url = chartInstance.getDataURL({
      type: 'png',
      backgroundColor: '#fff'
    })
    
    const a = document.createElement('a')
    a.href = url
    a.download = `elevation-profile-${new Date().toISOString().split('T')[0]}.png`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
  }
}

// 调整图表大小
const resize = () => {
  if (chartInstance) {
    chartInstance.resize()
  }
}

defineExpose({
  exportChart,
  resize
})
</script>

<style scoped>
.elevation-chart {
  width: 100%;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.profile-stats {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #ebeef5;
}

.stat-row {
  display: flex;
  justify-content: space-around;
  flex-wrap: wrap;
  gap: 10px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 80px;
}

.stat-item .label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.stat-item .value {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}
</style>
