<template>
  <div class="routes-page">
    <div class="page-hero">
      <div class="page-hero-inner">
      <h1>特色路线</h1>
      <p>发现方山精选徒步路线，享受不同的自然风光体验</p>
    </div>

    <el-card class="filter-card">
      <div class="filter-bar">
        <el-input
          v-model="searchText"
          placeholder="搜索路线名称"
          style="width: 300px"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>

        <el-select
          v-model="selectedDifficulty"
          placeholder="选择难度"
          clearable
          style="width: 150px"
        >
          <el-option label="简单" :value="1" />
          <el-option label="容易" :value="2" />
          <el-option label="中等" :value="3" />
          <el-option label="困难" :value="4" />
          <el-option label="极难" :value="5" />
        </el-select>

        <el-button @click="resetFilters">重置筛选</el-button>
      </div>
    </el-card>

    <div class="routes-grid">
      <el-card
        v-for="route in filteredRoutes"
        :key="route.id"
        class="route-card"
        :body-style="{ padding: '0' }"
      >
        <div class="route-image" :style="!route.cover_image ? { background: getGradient(route.id) } : {}">
          <img
            v-if="route.cover_image"
            :src="route.cover_image"
            :alt="route.name"
          />
          <div v-else class="img-placeholder">
            <svg width="48" height="48" viewBox="0 0 32 32"><path d="M16 2L28 26H4L16 2Z" fill="rgba(255,255,255,0.3)"/><circle cx="8" cy="20" r="3" fill="rgba(255,255,255,0.4)"/></svg>
            <span>{{ route.name }}</span>
          </div>
          <div class="difficulty-badge">
            <el-tag :type="getDifficultyType(route.difficulty_level)">
              {{ getDifficultyText(route.difficulty_level) }}
            </el-tag>
          </div>
          <div class="route-stats-overlay">
            <div class="stat-item">
              <el-icon><Odometer /></el-icon>
              <span>{{ (route.total_distance / 1000).toFixed(1) }}km</span>
            </div>
            <div class="stat-item">
              <el-icon><Timer /></el-icon>
              <span>{{ route.estimated_time }}分钟</span>
            </div>
            <div class="stat-item">
              <el-icon><Top /></el-icon>
              <span>{{ route.total_ascent?.toFixed(0) || 0 }}m</span>
            </div>
          </div>
        </div>

        <div class="route-content">
          <div class="route-header">
            <h3 class="route-name">{{ route.name }}</h3>
            <el-rate
              v-model="route.rating"
              disabled
              show-score
              text-color="#ff9900"
            />
          </div>

          <p class="route-description">
            {{ route.description }}
          </p>

          <div class="route-highlights" v-if="route.highlights">
            <h4>路线亮点</h4>
            <ul>
              <li v-for="highlight in parseHighlights(route.highlights)" :key="highlight">
                {{ highlight }}
              </li>
            </ul>
          </div>

          <div class="route-details">
            <div class="detail-item">
              <span class="label">路线类型:</span>
              <span class="value">{{ route.route_type || '徒步' }}</span>
            </div>
            <div class="detail-item">
              <span class="label">推荐季节:</span>
              <span class="value">{{ route.best_season || '四季皆宜' }}</span>
            </div>
            <div class="detail-item">
              <span class="label">更新时间:</span>
              <span class="value">{{ formatDate(route.updated_at) }}</span>
            </div>
          </div>

          <div class="route-actions">
            <el-button type="primary" @click="viewRouteDetail(route)">
              <el-icon><View /></el-icon>
              查看详情
            </el-button>
            <el-button type="primary" @click="startPlanning(route)">
              <el-icon><Guide /></el-icon>
              开始规划
            </el-button>
            <el-button @click="downloadGPX(route)" :loading="route.downloading">
              <el-icon><Download /></el-icon>
              下载GPX
            </el-button>
          </div>
        </div>
      </el-card>
    </div>

    <div v-if="filteredRoutes.length === 0" class="empty-state">
      <el-empty description="暂无符合条件的路线" />
    </div>

    <!-- 分页 -->
    <div class="pagination-container" v-if="totalRoutes > pageSize">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[6, 12, 18]"
        :total="totalRoutes"
        layout="total, sizes, prev, pager, next, jumper"
      />
    </div>

    <!-- 路线详情对话框 -->
    <el-dialog
      v-model="showRouteDetail"
      :title="selectedRoute?.name"
      width="800px"
      :close-on-click-modal="false"
    >
      <div v-if="selectedRoute" class="route-detail-content">
        <div class="detail-image">
          <img
            :src="selectedRoute.cover_image || '/images/route-default.jpg'"
            :alt="selectedRoute.name"
          />
        </div>

        <div class="detail-info">
          <div class="route-stats-grid">
            <div class="stat-card">
              <div class="stat-icon">
                <el-icon color="#1976D2"><Odometer /></el-icon>
              </div>
              <div class="stat-content">
                <div class="stat-number">{{ (selectedRoute.total_distance / 1000).toFixed(1) }}</div>
                <div class="stat-label">公里</div>
              </div>
            </div>

            <div class="stat-card">
              <div class="stat-icon">
                <el-icon color="#4CAF50"><Top /></el-icon>
              </div>
              <div class="stat-content">
                <div class="stat-number">{{ selectedRoute.total_ascent?.toFixed(0) || 0 }}</div>
                <div class="stat-label">米爬升</div>
              </div>
            </div>

            <div class="stat-card">
              <div class="stat-icon">
                <el-icon color="#FF9800"><Timer /></el-icon>
              </div>
              <div class="stat-content">
                <div class="stat-number">{{ selectedRoute.estimated_time }}</div>
                <div class="stat-label">分钟</div>
              </div>
            </div>

            <div class="stat-card">
              <div class="stat-icon">
                <el-icon color="#9C27B0"><TrendCharts /></el-icon>
              </div>
              <div class="stat-content">
                <div class="stat-number">{{ selectedRoute.difficulty_level }}</div>
                <div class="stat-label">难度</div>
              </div>
            </div>
          </div>

          <div class="detail-description">
            <h4>路线描述</h4>
            <p>{{ selectedRoute.description }}</p>
          </div>

          <div class="detail-highlights" v-if="selectedRoute.highlights">
            <h4>路线亮点</h4>
            <ul>
              <li v-for="highlight in parseHighlights(selectedRoute.highlights)" :key="highlight">
                {{ highlight }}
              </li>
            </ul>
          </div>
        </div>
      </div>

      <template #footer>
        <el-button @click="showRouteDetail = false">关闭</el-button>
        <el-button type="primary" @click="startPlanningFromDetail">
          开始规划此路线
        </el-button>
      </template>
    </el-dialog>
    </div><!-- /page-body -->
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Search, Odometer, Timer, Top, View, Guide, Download, TrendCharts
} from '@element-plus/icons-vue'
import { api } from '@/utils/api'

const router = useRouter()

// 响应式数据
const searchText = ref('')
const selectedDifficulty = ref('')
const currentPage = ref(1)
const pageSize = ref(6)
const routesList = ref<any[]>([])
const loading = ref(false)
const showRouteDetail = ref(false)
const selectedRoute = ref<any>(null)

// 计算属性
const filteredRoutes = computed(() => {
  let result = routesList.value

  if (searchText.value) {
    result = result.filter(route =>
      route.name.toLowerCase().includes(searchText.value.toLowerCase())
    )
  }

  if (selectedDifficulty.value) {
    result = result.filter(route => route.difficulty_level === selectedDifficulty.value)
  }

  const start = (currentPage.value - 1) * pageSize.value
  return result.slice(start, start + pageSize.value)
})

const totalRoutes = computed(() => {
  let result = routesList.value

  if (searchText.value) {
    result = result.filter(route =>
      route.name.toLowerCase().includes(searchText.value.toLowerCase())
    )
  }

  if (selectedDifficulty.value) {
    result = result.filter(route => route.difficulty_level === selectedDifficulty.value)
  }

  return result.length
})

onMounted(async () => {
  await loadRoutes()
})

const loadRoutes = async () => {
  try {
    loading.value = true
    const response = await api.routes.getFeatured({ limit: 50 })
    if (response.data?.data?.length) {
      routesList.value = response.data.data.map((route: any) => ({
        ...route,
        rating: Math.random() * 2 + 3,
        downloading: false
      }))
      return
    }
    // 方山真实徒步路线数据（南京市江宁区方山国家地质公园）
    routesList.value = [
      {
        id: 1,
        name: '方山主峰环线',
        description: '方山最经典的环形徒步路线，从东门入口出发，沿东坡登顶208m主峰，经天印广场观览南京全景，再由西坡缓降返回。沿途经过玄武岩柱状节理地貌和天印寺遗址，全程标识清晰，适合入门级徒步者。',
        total_distance: 3200,
        difficulty_level: 2,
        estimated_time: 90,
        total_ascent: 163,
        total_descent: 163,
        tags: ['环线', '入门', '地质公园', '全景观景'],
        cover_image: '/images/routes/route1-summit-loop.jpg',
        is_active: true,
        rating: 4.6,
        route_type: '环线',
        best_season: '春秋',
        downloading: false
      },
      {
        id: 2,
        name: '天印山观景台直达路线',
        description: '从方山北门停车场直线冲顶，全程1.8km，坡度较陡（平均坡度9%），是最快抵达天印广场观景台的路线。晴天可俯瞰秦淮新河、将军山及南京主城轮廓。推荐早晨6~8点出发，可欣赏日出。',
        total_distance: 1800,
        difficulty_level: 3,
        estimated_time: 55,
        total_ascent: 163,
        total_descent: 0,
        tags: ['直达', '观景台', '日出', '中级'],
        cover_image: '/images/routes/route2-viewpoint.jpg',
        is_active: true,
        rating: 4.4,
        route_type: '单程',
        best_season: '四季皆宜',
        downloading: false
      },
      {
        id: 3,
        name: '方山休闲漫步径',
        description: '沿方山山腰铺设的硬化步道，海拔60~120m之间起伏，全程坡度不超过5%，老人和儿童均可轻松完成。途经方山植物园、枫叶观赏区及多处凉亭，秋季红叶时节景色尤为优美，是周末家庭出游的首选路线。',
        total_distance: 2500,
        difficulty_level: 1,
        estimated_time: 70,
        total_ascent: 75,
        total_descent: 75,
        tags: ['休闲', '家庭', '无障碍', '枫叶'],
        cover_image: '/images/routes/route3-forest-path.jpg',
        is_active: true,
        rating: 4.3,
        route_type: '环线',
        best_season: '秋季最佳',
        downloading: false
      },
      {
        id: 4,
        name: '定林寺历史文化路线',
        description: '以方山定林寺为核心的人文徒步路线。定林寺始建于南朝，是南京重要的佛教圣地，现存明代建筑群。路线由南门入山，途经萧梁古道石刻、定林寺大雄宝殿，登至方山南峰眺望台，全程文化氛围浓郁。',
        total_distance: 2800,
        difficulty_level: 2,
        estimated_time: 85,
        total_ascent: 118,
        total_descent: 118,
        tags: ['文化', '古寺', '历史', '南朝遗迹'],
        cover_image: '/images/routes/route4-temple.jpg',
        is_active: true,
        rating: 4.5,
        route_type: '环线',
        best_season: '四季皆宜',
        downloading: false
      },
      {
        id: 5,
        name: '方山南坡登顶路线',
        description: '从方山南门沿南坡山脊线登顶的挑战路线，坡度最大处达18%，是四条登顶路线中最陡峭的一条。路面以原始山石小径为主，需具备一定体力。登顶后可看到与北坡截然不同的玄武岩台地地貌，是地质爱好者的理想路线。',
        total_distance: 2100,
        difficulty_level: 4,
        estimated_time: 80,
        total_ascent: 163,
        total_descent: 0,
        tags: ['挑战', '地质', '陡坡', '山脊线'],
        cover_image: '/images/routes/route5-south-slope.jpg',
        is_active: true,
        rating: 4.1,
        route_type: '单程',
        best_season: '春秋',
        downloading: false
      }
    ]
  } finally {
    loading.value = false
  }
}

const resetFilters = () => {
  searchText.value = ''
  selectedDifficulty.value = ''
  currentPage.value = 1
}

const viewRouteDetail = (route: any) => {
  selectedRoute.value = route
  showRouteDetail.value = true
}

const startPlanning = (route: any) => {
  // 检查是否有有效的起终点
  if (!route.start_lng || !route.end_lng) {
    ElMessage.warning('该路线数据不完整，无法规划')
    return
  }

  // 跳转到 Planning 页面，并通过 Query 参数传递坐标
  router.push({
    name: 'Planning', // 确保你的路由表中 Planning 组件对应的 name 是 'Planning'
    query: {
      startLng: route.start_lng,
      startLat: route.start_lat,
      endLng: route.end_lng,
      endLat: route.end_lat,
      sourceRoute: route.name // 可选：用于提示用户
    }
  })
}

const startPlanningFromDetail = () => {
  if (selectedRoute.value) {
    router.push({
      name: 'Planning',
      query: { routeId: selectedRoute.value.id }
    })
  }
}

const downloadGPX = async (route: any) => {
  try {
    route.downloading = true
    
    // 模拟GPX文件内容
    const gpxContent = `<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="方山徒步系统">
  <trk>
    <name>${route.name}</name>
    <desc>${route.description}</desc>
    <trkseg>
      <trkpt lat="31.9527" lon="118.7244"><ele>45</ele></trkpt>
      <trkpt lat="31.9560" lon="118.7280"><ele>208</ele></trkpt>
    </trkseg>
  </trk>
</gpx>`
    
    // 创建下载链接
    const blob = new Blob([gpxContent], { type: 'application/gpx+xml' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `${route.name.replace(/[^a-zA-Z0-9\u4e00-\u9fa5]/g, '_')}.gpx`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
    
    ElMessage.success('GPX文件下载成功')
  } catch (error: any) {
    console.error('GPX下载失败:', error)
    ElMessage.error('GPX下载失败')
  } finally {
    route.downloading = false
  }
}

const gradients = [
  'linear-gradient(135deg, #667eea, #764ba2)',
  'linear-gradient(135deg, #f093fb, #f5576c)',
  'linear-gradient(135deg, #4facfe, #00f2fe)',
  'linear-gradient(135deg, #43e97b, #38f9d7)',
  'linear-gradient(135deg, #fa709a, #fee140)',
  'linear-gradient(135deg, #a18cd1, #fbc2eb)',
]
const getGradient = (id: number) => gradients[(id - 1) % gradients.length]

const getDifficultyType = (level: number): 'primary' | 'success' | 'warning' | 'info' | 'danger' => {
  const types: Array<'primary' | 'success' | 'warning' | 'info' | 'danger'> = ['info', 'success', 'info', 'warning', 'warning', 'danger']
  return types[level] ?? 'info'
}

const getDifficultyText = (level: number): string => {
  const texts = ['', '简单', '容易', '中等', '困难', '极难']
  return texts[level] || '未知'
}

const parseHighlights = (highlights: string): string[] => {
  try {
    const parsed = JSON.parse(highlights)
    return Array.isArray(parsed) ? parsed : [highlights]
  } catch {
    return highlights.split(',').map(h => h.trim())
  }
}

const formatDate = (dateString: string): string => {
  if (!dateString) return '未知'
  return new Date(dateString).toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.routes-page {
  min-height: 100vh;
  background: #f5f6fa;
}

.page-hero {
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 60%, #0f3460 100%);
  padding: 60px 24px 50px;
}

.page-hero-inner {
  max-width: 1200px;
  margin: 0 auto;
}

.hero-title {
  font-size: 2.4rem;
  font-weight: 800;
  color: white;
  margin-bottom: 10px;
}

.hero-sub {
  color: rgba(255,255,255,0.7);
  font-size: 16px;
}

.page-body {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}

.filter-card {
  margin-bottom: 24px;
  border-radius: 16px !important;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06) !important;
}

.filter-bar {
  display: flex;
  gap: 15px;
  align-items: center;
  flex-wrap: wrap;
}

.routes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.route-card {
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
  overflow: hidden;
}

.route-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.route-image {
  position: relative;
  height: 200px;
  overflow: hidden;
}

.route-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.img-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  color: rgba(255,255,255,0.9);
  font-size: 15px;
  font-weight: 600;
  padding: 0 20px;
  text-align: center;
}

.difficulty-badge {
  position: absolute;
  top: 12px;
  right: 12px;
}

.route-stats-overlay {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: linear-gradient(transparent, rgba(0, 0, 0, 0.8));
  color: white;
  padding: 20px 15px 15px;
  display: flex;
  justify-content: space-between;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 14px;
}

.route-content {
  padding: 20px;
}

.route-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
}

.route-name {
  margin: 0;
  color: #303133;
  font-size: 1.3rem;
  flex: 1;
  margin-right: 15px;
}

.route-description {
  color: #606266;
  line-height: 1.6;
  margin-bottom: 15px;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.route-highlights {
  margin-bottom: 15px;
}

.route-highlights h4 {
  color: #303133;
  margin-bottom: 8px;
  font-size: 14px;
}

.route-highlights ul {
  color: #606266;
  font-size: 14px;
  padding-left: 20px;
}

.route-details {
  margin-bottom: 20px;
  font-size: 14px;
}

.detail-item {
  display: flex;
  justify-content: space-between;
  margin-bottom: 5px;
}

.label {
  color: #909399;
}

.value {
  color: #303133;
  font-weight: 500;
}

.route-actions {
  display: flex;
  gap: 8px;
  justify-content: center;
}

.empty-state {
  display: flex;
  justify-content: center;
  padding: 60px 20px;
}

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 40px;
}

/* 详情对话框样式 */
.route-detail-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.detail-image {
  width: 100%;
  height: 300px;
  border-radius: 8px;
  overflow: hidden;
}

.detail-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.route-stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
  gap: 15px;
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 15px;
  background: #f8f9fa;
  border-radius: 8px;
}

.stat-icon {
  font-size: 24px;
}

.stat-content {
  flex: 1;
}

.stat-number {
  font-size: 1.5rem;
  font-weight: bold;
  color: #303133;
}

.stat-label {
  font-size: 12px;
  color: #909399;
}

.detail-description,
.detail-highlights {
  margin-bottom: 20px;
}

.detail-description h4,
.detail-highlights h4 {
  color: #303133;
  margin-bottom: 10px;
  font-size: 16px;
}

.detail-description p {
  color: #606266;
  line-height: 1.6;
}

.detail-highlights ul {
  color: #606266;
  padding-left: 20px;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .routes-grid {
    grid-template-columns: 1fr;
  }
  
  .filter-bar {
    flex-direction: column;
    align-items: stretch;
  }
  
  .route-header {
    flex-direction: column;
    gap: 10px;
  }
  
  .route-stats-overlay {
    flex-direction: column;
    gap: 8px;
  }
  
  .route-actions {
    flex-direction: column;
  }
  
  .route-stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
