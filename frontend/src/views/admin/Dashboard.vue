<template>
  <div class="admin-dashboard">
    <!-- 管理员导航 -->
    <el-container class="admin-layout">
      <el-aside width="250px" class="admin-sidebar">
        <div class="admin-logo">
          <el-icon size="30" color="#a5b4fc"><Location /></el-icon>
          <div class="admin-logo-text">
            <span class="admin-logo-title">管理后台</span>
            <span class="admin-logo-sub">方山徒步系统</span>
          </div>
        </div>
        
        <el-menu
          :default-active="$route.path"
          router
          class="admin-menu"
        >
          <el-menu-item index="/admin">
            <el-icon><Odometer /></el-icon>
            <span>仪表板</span>
          </el-menu-item>
          
          <el-menu-item index="/admin/pois">
            <el-icon><MapLocation /></el-icon>
            <span>POI管理</span>
          </el-menu-item>
          
          <el-menu-item index="/admin/tracks">
            <el-icon><Guide /></el-icon>
            <span>轨迹管理</span>
          </el-menu-item>
          
          <el-menu-item @click="goToMainSite">
            <el-icon><Back /></el-icon>
            <span>返回主站</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <el-container>
        <el-header class="admin-header">
          <div class="header-content">
            <h2>系统仪表板</h2>
            <div class="user-info">
              <span>欢迎，{{ userStore.user?.username }}</span>
              <el-button @click="logout" type="danger" size="small">
                退出登录
              </el-button>
            </div>
          </div>
        </el-header>

        <el-main class="admin-main">
          <!-- 统计卡片 -->
          <div class="stats-grid">
            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-icon success">
                  <el-icon size="24"><MapLocation /></el-icon>
                </div>
                <div class="stat-info">
                  <div class="stat-number">{{ dashboardData.poi_count || 0 }}</div>
                  <div class="stat-label">活跃POI</div>
                </div>
              </div>
            </el-card>

            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-icon warning">
                  <el-icon size="24"><Guide /></el-icon>
                </div>
                <div class="stat-info">
                  <div class="stat-number">{{ dashboardData.route_count || 0 }}</div>
                  <div class="stat-label">特色路线</div>
                </div>
              </div>
            </el-card>

            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-icon info">
                  <el-icon size="24"><Guide /></el-icon>
                </div>
                <div class="stat-info">
                  <div class="stat-number">{{ dashboardData.track_count || 0 }}</div>
                  <div class="stat-label">用户轨迹</div>
                </div>
              </div>
            </el-card>

            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-icon primary">
                  <el-icon size="24"><TrendCharts /></el-icon>
                </div>
                <div class="stat-info">
                  <div class="stat-number">{{ dashboardData.monthly_tracks || 0 }}</div>
                  <div class="stat-label">本月轨迹</div>
                </div>
              </div>
            </el-card>
          </div>

          <!-- 图表区域 -->
          <div class="charts-grid">
            <!-- POI类型分布 -->
            <el-card class="chart-card">
              <template #header>
                <span>POI类型分布</span>
              </template>
              <div ref="poiChartRef" class="chart-container"></div>
            </el-card>

            <!-- 规划策略使用统计 -->
            <el-card class="chart-card">
              <template #header>
                <span>规划策略使用统计</span>
              </template>
              <div ref="strategyChartRef" class="chart-container"></div>
            </el-card>
          </div>

          <!-- 系统信息 -->
          <el-card class="system-info-card">
            <template #header>
              <span>系统信息</span>
              <el-button @click="refreshSystemInfo" size="small">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </template>
            
            <div v-if="systemInfo" class="system-info-grid">
              <div class="info-item">
                <span class="label">数据库版本:</span>
                <span class="value">PostgreSQL {{ extractVersion(systemInfo.database?.postgresql_version) }}</span>
              </div>
              <div class="info-item">
                <span class="label">PostGIS版本:</span>
                <span class="value">{{ systemInfo.database?.postgis_version }}</span>
              </div>
              <div class="info-item">
                <span class="label">高程数据点:</span>
                <span class="value">{{ systemInfo.data_statistics?.elevation_points?.toLocaleString() || 0 }}</span>
              </div>
              <div class="info-item">
                <span class="label">坡度数据点:</span>
                <span class="value">{{ systemInfo.data_statistics?.slope_points?.toLocaleString() || 0 }}</span>
              </div>
              <div class="info-item">
                <span class="label">路网线段:</span>
                <span class="value">{{ systemInfo.data_statistics?.network_segments?.toLocaleString() || 0 }}</span>
              </div>
              <div class="info-item">
                <span class="label">系统状态:</span>
                <el-tag type="success">{{ systemInfo.system_status }}</el-tag>
              </div>
            </div>
          </el-card>

          <!-- 最近活动 -->
          <el-card class="recent-activity-card">
            <template #header>
              <span>最近轨迹记录</span>
            </template>
            
            <el-table :data="recentTracks" style="width: 100%" v-loading="tracksLoading">
              <el-table-column prop="id" label="ID" width="80" />
              <el-table-column label="起点" width="150">
                <template #default="scope">
                  <span>{{ formatCoordinate(scope.row.start_point) }}</span>
                </template>
              </el-table-column>
              <el-table-column label="终点" width="150">
                <template #default="scope">
                  <span>{{ formatCoordinate(scope.row.end_point) }}</span>
                </template>
              </el-table-column>
              <el-table-column prop="planning_strategy" label="策略" width="120">
                <template #default="scope">
                  <el-tag :type="scope.row.planning_strategy === 'shortest' ? 'success' : 'warning'">
                    {{ scope.row.planning_strategy === 'shortest' ? '最短距离' : '坡度最平缓' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="距离" width="100">
                <template #default="scope">
                  <span>{{ (scope.row.total_distance / 1000).toFixed(2) }}km</span>
                </template>
              </el-table-column>
              <el-table-column label="爬升" width="80">
                <template #default="scope">
                  <span>{{ scope.row.total_ascent?.toFixed(0) || 0 }}m</span>
                </template>
              </el-table-column>
              <el-table-column label="创建时间" width="160">
                <template #default="scope">
                  <span>{{ formatDate(scope.row.created_at) }}</span>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Location, Odometer, MapLocation, Guide, Back, TrendCharts, 
  Refresh
} from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { useUserStore } from '@/stores/user'
import { api } from '@/utils/api'

const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const dashboardData = ref<any>({})
const systemInfo = ref<any>(null)
const recentTracks = ref<any[]>([])
const tracksLoading = ref(false)

// 图表引用
const poiChartRef = ref()
const strategyChartRef = ref()

let poiChart: echarts.ECharts | null = null
let strategyChart: echarts.ECharts | null = null

onMounted(async () => {
  await loadDashboardData()
  await loadSystemInfo()
  await loadRecentTracks()
  await nextTick()
  initCharts()
})

const loadDashboardData = async () => {
  try {
    const response = await api.admin.getDashboard()
    dashboardData.value = response.data.data
  } catch (error) {
    console.error('仪表板数据加载失败:', error)
  }
}

const loadSystemInfo = async () => {
  try {
    const response = await api.admin.getSystemInfo()
    systemInfo.value = response.data.data
  } catch (error) {
    console.error('系统信息加载失败:', error)
  }
}

const loadRecentTracks = async () => {
  try {
    tracksLoading.value = true
    const response = await api.admin.getTracks({ page: 1, page_size: 10 })
    recentTracks.value = response.data.data
  } catch (error) {
    console.error('轨迹数据加载失败:', error)
  } finally {
    tracksLoading.value = false
  }
}

const initCharts = () => {
  // POI类型分布饼图
  if (poiChartRef.value) {
    poiChart = echarts.init(poiChartRef.value)
    
    const poiData = dashboardData.value.popular_poi_types?.map((item: any) => ({
      name: getPOITypeName(item.type),
      value: item.count
    })) || []
    
    poiChart.setOption({
      tooltip: {
        trigger: 'item',
        formatter: '{a} <br/>{b}: {c} ({d}%)'
      },
      series: [
        {
          name: 'POI类型',
          type: 'pie',
          radius: '50%',
          data: poiData,
          emphasis: {
            itemStyle: {
              shadowBlur: 10,
              shadowOffsetX: 0,
              shadowColor: 'rgba(0, 0, 0, 0.5)'
            }
          }
        }
      ]
    })
  }
  
  // 规划策略使用柱状图
  if (strategyChartRef.value) {
    strategyChart = echarts.init(strategyChartRef.value)
    
    const strategyData = dashboardData.value.strategy_stats || []
    const categories = strategyData.map((item: any) => 
      item.strategy === 'shortest' ? '最短距离' : '坡度最平缓'
    )
    const values = strategyData.map((item: any) => item.count)
    
    strategyChart.setOption({
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'shadow'
        }
      },
      xAxis: {
        type: 'category',
        data: categories
      },
      yAxis: {
        type: 'value'
      },
      series: [
        {
          name: '使用次数',
          type: 'bar',
          data: values,
          itemStyle: {
            color: '#1976D2'
          }
        }
      ]
    })
  }
}

const refreshSystemInfo = async () => {
  await loadSystemInfo()
  ElMessage.success('系统信息已刷新')
}

const goToMainSite = () => {
  router.push('/')
}

const logout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗?', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    userStore.logout()
    ElMessage.success('已退出登录')
    router.push('/login')
  } catch {
    // 用户取消
  }
}

const getPOITypeName = (type: string): string => {
  const names: { [key: string]: string } = {
    entrance: '入口',
    viewpoint: '观景点',
    rest_area: '休息区',
    attraction: '景点',
    exit: '出口'
  }
  return names[type] || type
}

const extractVersion = (versionString: string): string => {
  if (!versionString) return 'Unknown'
  const match = versionString.match(/PostgreSQL (\d+\.\d+)/)
  return match ? match[1] : versionString.split(' ')[1] || 'Unknown'
}

const formatCoordinate = (point: any): string => {
  if (!point) return '-'
  return `${point.lat?.toFixed(4) || 0}, ${point.lng?.toFixed(4) || 0}`
}

const formatDate = (dateString: string): string => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleString('zh-CN')
}
</script>

<style scoped>
.admin-dashboard {
  height: 100vh;
}

.admin-layout {
  height: 100%;
}

.admin-sidebar {
  overflow: hidden;
}

.admin-header {
  padding: 0;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  padding: 0 20px;
}

.header-content h2 {
  margin: 0;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 15px;
  color: #606266;
}

.admin-main {
  overflow-y: auto;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  transition: transform 0.2s ease;
}

.stat-card:hover {
  transform: translateY(-3px);
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.stat-icon.success { background: linear-gradient(135deg, #34d399, #10b981); }
.stat-icon.warning { background: linear-gradient(135deg, #fbbf24, #f59e0b); }
.stat-icon.info    { background: linear-gradient(135deg, #60a5fa, #3b82f6); }
.stat-icon.primary { background: linear-gradient(135deg, #818cf8, #6366f1); }

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 26px;
  font-weight: 700;
  color: #111827;
  margin-bottom: 4px;
}

.stat-label {
  color: #909399;
  font-size: 14px;
}

.charts-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.chart-card { overflow: hidden; }

.chart-container {
  height: 300px;
  width: 100%;
}

.system-info-card,
.recent-activity-card {
  margin-bottom: 20px;
}

.system-info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}

.info-item:last-child {
  border-bottom: none;
}

.info-item .label {
  color: #606266;
  font-weight: 500;
}

.info-item .value {
  color: #303133;
  font-weight: bold;
}

@media (max-width: 768px) {
  .admin-sidebar {
    width: 100% !important;
    position: fixed;
    z-index: 1000;
    height: 60px;
  }
  
  .admin-logo {
    padding: 10px 20px;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
  
  .charts-grid {
    grid-template-columns: 1fr;
  }
  
  .system-info-grid {
    grid-template-columns: 1fr;
  }
}
</style>
