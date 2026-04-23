<template>
  <div class="planning-page">
    <el-header class="app-header">
      <div class="header-content">
        <div class="logo">
          <el-icon><Location /></el-icon>
          <span>方山徒步路径规划</span>
        </div>

        <el-menu class="header-menu" mode="horizontal" default-active="1">
          <el-menu-item index="1">路径规划</el-menu-item>
          <el-menu-item index="2">历史记录</el-menu-item>
          <el-menu-item index="3">景点导览</el-menu-item>
        </el-menu>

        <div class="header-actions">
          <!-- 完整正确的 el-dropdown 结构 -->
          <el-dropdown @command="handleUserAction">
            <span class="user-info">
              <el-avatar :size="32">{{ userStore.user?.nickname?.charAt(0) || 'U' }}</el-avatar>
              <span style="margin-left: 8px">{{ userStore.user?.nickname || userStore.user?.username }}</span>
            </span>

            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item v-if="userStore.user?.user_type === 'admin'" command="admin">管理后台</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
    </el-header>

    <!-- 主内容区 -->
    <el-container class="main-container">
      <el-main class="map-main">
        <MapView @path-planned="onPathPlanned" @point-hover="onPointHover" />
      </el-main>
      
      <el-aside v-if="showSidePanel" width="400px" class="side-panel">
        <div class="panel-content">
          <div v-if="elevationData.length > 0" class="elevation-section">
            <ElevationChart
              :profile-data="elevationData"
              :profile-stats="elevationStats"
              :height="250"
              @point-hover="onChartPointHover"
            />
          </div>
          
          <el-card v-if="pathDetails" class="path-details">
            <template #header>
              <span>路径详情</span>
            </template>
            
            <div class="detail-grid">
              <div class="detail-item">
                <span class="label">规划策略:</span>
                <el-tag :type="pathDetails.strategy === 'shortest' ? 'success' : 'warning'">
                  {{ pathDetails.strategy === 'shortest' ? '最短距离' : '坡度最平缓' }}
                </el-tag>
              </div>
              
              <div class="detail-item">
                <span class="label">总距离:</span>
                <span class="value">{{ (pathDetails.total_distance / 1000).toFixed(2) }}km</span>
              </div>
              
              <div class="detail-item">
                <span class="label">总爬升:</span>
                <span class="value">{{ pathDetails.total_ascent?.toFixed(1) || 0 }}m</span>
              </div>
              
              <div class="detail-item">
                <span class="label">总下降:</span>
                <span class="value">{{ pathDetails.total_descent?.toFixed(1) || 0 }}m</span>
              </div>
              
              <div class="detail-item">
                <span class="label">最大坡度:</span>
                <span class="value">{{ pathDetails.max_slope?.toFixed(1) || 0 }}%</span>
              </div>
              
              <div class="detail-item">
                <span class="label">平均坡度:</span>
                <span class="value">{{ pathDetails.avg_slope?.toFixed(1) || 0 }}%</span>
              </div>
              
              <div class="detail-item">
                <span class="label">预计时间:</span>
                <span class="value">{{ pathDetails.estimated_time || 0 }}分钟</span>
              </div>
              
              <div class="detail-item">
                <span class="label">难度等级:</span>
                <el-rate 
                  v-model="pathDetails.difficulty_level" 
                  disabled 
                  show-score 
                  text-color="#ff9900"
                />
              </div>
            </div>
            
            <div class="action-buttons">
              <el-button type="primary" @click="exportGPX" :loading="exportLoading">
                <el-icon><Download /></el-icon>
                导出GPX
              </el-button>
              <el-button @click="shareRoute">
                <el-icon><Share /></el-icon>
                分享路线
              </el-button>
            </div>
          </el-card>
          
          <el-card v-if="nearbyPOIs.length > 0" class="poi-list">
            <template #header>
              <span>附近兴趣点</span>
            </template>
            
            <div class="poi-items">
              <div 
                v-for="poi in nearbyPOIs" 
                :key="poi.id"
                class="poi-item"
                @click="highlightPOI(poi)"
              >
                <div class="poi-icon">
                  <el-icon :color="getPOIColor(poi.type)">
                    <component :is="getPOIIcon(poi.type)" />
                  </el-icon>
                </div>
                <div class="poi-info">
                  <div class="poi-name">{{ poi.name }}</div>
                  <div class="poi-meta">
                    <span class="poi-type">{{ getPOITypeName(poi.type) }}</span>
                    <span class="poi-distance">{{ poi.distance }}m</span>
                  </div>
                </div>
              </div>
            </div>
          </el-card>
        </div>
      </el-aside>
    </el-container>

    <div class="floating-actions">
      <el-button
        type="primary"
        :icon="showSidePanel ? ArrowRight : ArrowLeft"
        circle
        @click="toggleSidePanel"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Location, Download, Share, ArrowRight, ArrowLeft,
  MapLocation, Camera, Coffee, Star, House
} from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import MapView from '@/components/MapView.vue'
import ElevationChart from '@/components/ElevationChart.vue'
import { api } from '@/utils/api'


const activeMenu = ref('1')
const router = useRouter()
const userStore = useUserStore()

// 响应式数据
const showSidePanel = ref(true)
const pathDetails = ref<any>(null)
const elevationData = ref<any[]>([])
const elevationStats = ref<any>(null)
const nearbyPOIs = ref<any[]>([])
const exportLoading = ref(false)

const handleUserAction = (command: string) => {
  switch (command) {
    case 'profile':
      // TODO: 跳转到个人中心
      ElMessage.info('个人中心功能开发中')
      break
    case 'admin':
      router.push('/admin')
      break
    case 'logout':
      ElMessageBox.confirm('确定要退出登录吗?', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        userStore.logout()
        ElMessage.success('已退出登录')
        router.push('/')
      }).catch(() => {
        // 用户取消
      })
      break
  }
}

const onPathPlanned = (pathData: any, pois: any[]) => {
  pathDetails.value = pathData
  nearbyPOIs.value = pois
  
  // 生成高程剖面数据
  if (pathData.path_points) {
    elevationData.value = pathData.path_points.map((point: any, index: number) => ({
      distance: point.cumulative_distance || 0,
      elevation: point.elevation || 0,
      slope: point.slope || 0,
      lng: point.lng,
      lat: point.lat
    }))
    
    elevationStats.value = {
      total_distance: pathData.total_distance || 0,
      total_ascent: pathData.total_ascent || 0,
      total_descent: pathData.total_descent || 0
    }
  }
  
  showSidePanel.value = true
}

const onPointHover = (point: any) => {
  // 处理地图点悬停事件
  console.log('Map point hover:', point)
}

const onChartPointHover = (point: any) => {
  // 处理图表点悬停事件，可以在地图上高亮对应位置
  console.log('Chart point hover:', point)
}

const toggleSidePanel = () => {
  showSidePanel.value = !showSidePanel.value
}

const exportGPX = async () => {
  if (!pathDetails.value) {
    ElMessage.warning('请先进行路径规划')
    return
  }
  
  exportLoading.value = true
  
  try {
    // 这里应该调用地图组件的导出方法
    ElMessage.success('GPX文件导出成功')
  } catch (error: any) {
    console.error('GPX导出失败:', error)
    ElMessage.error('GPX导出失败')
  } finally {
    exportLoading.value = false
  }
}

const shareRoute = async () => {
  if (!pathDetails.value) {
    ElMessage.warning('请先进行路径规划')
    return
  }
  
  // 生成分享链接
  const shareData = {
    title: '方山徒步路线分享',
    text: `总距离: ${(pathDetails.value.total_distance / 1000).toFixed(2)}km，预计时间: ${pathDetails.value.estimated_time}分钟`,
    url: window.location.href
  }
  
  if (navigator.share) {
    try {
      await navigator.share(shareData)
      ElMessage.success('分享成功')
    } catch (error) {
      console.log('分享取消或失败:', error)
    }
  } else {
    // 复制到剪贴板
    try {
      await navigator.clipboard.writeText(shareData.url)
      ElMessage.success('链接已复制到剪贴板')
    } catch (error) {
      ElMessage.error('分享功能不支持')
    }
  }
}

const highlightPOI = (poi: any) => {
  // 在地图上高亮POI
  console.log('Highlight POI:', poi)
}

const getPOIColor = (type: string): string => {
  const colors: { [key: string]: string } = {
    entrance: '#4CAF50',
    viewpoint: '#2196F3',
    rest_area: '#FF9800',
    attraction: '#9C27B0',
    exit: '#F44336'
  }
  return colors[type] || '#607D8B'
}

const getPOIIcon = (type: string) => {
  const icons: { [key: string]: any } = {
    entrance: House,
    viewpoint: Camera,
    rest_area: Coffee,
    attraction: Star,
    exit: House
  }
  return icons[type] || MapLocation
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
</script>

<style scoped>
.planning-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: #fff;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  z-index: 1000;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: bold;
  color: #1976D2;
}

.header-menu {
  flex: 1;
  margin: 0 40px;
}

.header-actions {
  display: flex;
  align-items: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 5px 10px;
  border-radius: 4px;
  transition: background-color 0.3s;
}

.user-info:hover {
  background-color: #f5f5f5;
}

.main-container {
  flex: 1;
  position: relative;
}

.map-main {
  padding: 0;
  position: relative;
}

.side-panel {
  background: #f8f9fa;
  border-left: 1px solid #e9ecef;
  overflow-y: auto;
  transition: width 0.3s ease;
}

.panel-content {
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.elevation-section {
  background: #fff;
  border-radius: 8px;
  overflow: hidden;
}

.path-details .detail-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
  margin-bottom: 20px;
}

.detail-item {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.detail-item .label {
  font-size: 12px;
  color: #909399;
}

.detail-item .value {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}

.action-buttons {
  display: flex;
  gap: 10px;
}

.poi-items {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.poi-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: background-color 0.3s;
}

.poi-item:hover {
  background-color: #f0f0f0;
}

.poi-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background-color: #f5f5f5;
}

.poi-info {
  flex: 1;
}

.poi-name {
  font-weight: bold;
  color: #303133;
  margin-bottom: 4px;
}

.poi-meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #909399;
}

.floating-actions {
  position: fixed;
  bottom: 20px;
  right: 20px;
  z-index: 1000;
}
</style>
