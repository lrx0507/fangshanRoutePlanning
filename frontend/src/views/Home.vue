<template>
  <div class="home-page">
    <!-- 英雄区域 -->
    <section class="hero-section">
      <div class="hero-background">
        <div class="hero-overlay"></div>
        <div class="hero-pattern"></div>
      </div>
      <div class="container">
        <div class="hero-content">
          <div class="hero-text">
            <div class="hero-badge">
              <el-icon><Location /></el-icon>
              <span>南京方山景区</span>
            </div>
            <h1 class="hero-title">智能徒步路径规划系统</h1>
            <p class="hero-subtitle">基于WebGIS的方山徒步路径规划与坡度分析<br/>让每一步都更安全，让每一程都更精彩</p>
            <div class="hero-features">
              <div class="hero-feature">
                <el-icon color="#4CAF50"><TrendCharts /></el-icon>
                <span>智能坡度分析</span>
              </div>
              <div class="hero-feature">
                <el-icon color="#2196F3"><Guide /></el-icon>
                <span>多策略规划</span>
              </div>
              <div class="hero-feature">
                <el-icon color="#FF9800"><Download /></el-icon>
                <span>GPX轨迹导出</span>
              </div>
            </div>
            <div class="hero-actions">
              <el-button type="primary" size="large" @click="$router.push('/planning')">
                <el-icon><Location /></el-icon>
                立即开始规划
              </el-button>
              <el-button size="large" @click="$router.push('/routes')">
                <el-icon><Guide /></el-icon>
                浏览特色路线
              </el-button>
            </div>
          </div>
          <div class="hero-image">
            <div class="hero-placeholder">
              <div class="hero-icon-container">
                <el-icon size="80" color="rgba(255,255,255,0.9)">
                  <Location />
                </el-icon>
                <div class="hero-icon-pulse"></div>
              </div>
              <div class="hero-stats-mini">
                <div class="stat-mini">
                  <div class="stat-mini-number">208m</div>
                  <div class="stat-mini-label">最高海拔</div>
                </div>
                <div class="stat-mini">
                  <div class="stat-mini-number">{{ stats.route_count }}</div>
                  <div class="stat-mini-label">特色路线</div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 功能特色 -->
    <section class="features-section">
      <div class="container">
        <h2 class="section-title">核心功能</h2>
        <div class="features-grid">
          <div class="feature-card">
            <div class="feature-icon">
              <el-icon size="40" color="#1976D2"><Guide /></el-icon>
            </div>
            <h3>智能路径规划</h3>
            <p>支持"最短距离"和"坡度最平缓"两种策略，为不同需求的徒步者提供个性化路线</p>
          </div>
          
          <div class="feature-card">
            <div class="feature-icon">
              <el-icon size="40" color="#4CAF50"><TrendCharts /></el-icon>
            </div>
            <h3>坡度可视化</h3>
            <p>实时显示路径坡度变化，按难度分段着色，生成详细的高程剖面图</p>
          </div>
          
          <div class="feature-card">
            <div class="feature-icon">
              <el-icon size="40" color="#FF9800"><Download /></el-icon>
            </div>
            <h3>GPX轨迹导出</h3>
            <p>一键导出标准GPX文件，支持户外导航设备，实现线上规划与线下导航无缝对接</p>
          </div>
          
          <div class="feature-card">
            <div class="feature-icon">
              <el-icon size="40" color="#9C27B0"><MapLocation /></el-icon>
            </div>
            <h3>POI智能推荐</h3>
            <p>根据位置智能推荐附近兴趣点，包括入口、观景台、休息点等，优化徒步体验</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 统计数据 -->
    <section class="stats-section">
      <div class="container">
        <div class="stats-grid">
          <div class="stat-item">
            <div class="stat-number">{{ stats.poi_count }}</div>
            <div class="stat-label">兴趣点</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ stats.route_count }}</div>
            <div class="stat-label">特色路线</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">{{ stats.track_count }}</div>
            <div class="stat-label">规划轨迹</div>
          </div>
          <div class="stat-item">
            <div class="stat-number">208m</div>
            <div class="stat-label">最高海拔</div>
          </div>
        </div>
      </div>
    </section>

    <!-- 热门路线 -->
    <section class="popular-routes">
      <div class="container">
        <h2 class="section-title">热门路线推荐</h2>
        <div class="routes-grid">
          <div 
            v-for="route in popularRoutes" 
            :key="route.id"
            class="route-card"
            @click="viewRouteDetail(route.id)"
          >
            <div class="route-image">
              <div class="route-placeholder" v-if="!route.cover_image">
                <el-icon size="60" color="rgba(0,0,0,0.2)">
                  <MapLocation />
                </el-icon>
              </div>
              <img v-else :src="route.cover_image" :alt="route.name" />
              <div class="difficulty-badge">
                <el-tag :type="getDifficultyType(route.difficulty_level)">
                  {{ getDifficultyText(route.difficulty_level) }}
                </el-tag>
              </div>
            </div>
            <div class="route-info">
              <h3 class="route-name">{{ route.name }}</h3>
              <p class="route-description">{{ route.description }}</p>
              <div class="route-stats">
                <span class="stat">
                  <el-icon><Odometer /></el-icon>
                  {{ (route.total_distance / 1000).toFixed(1) }}km
                </span>
                <span class="stat">
                  <el-icon><Timer /></el-icon>
                  {{ route.estimated_time }}分钟
                </span>
                <span class="stat">
                  <el-icon><Top /></el-icon>
                  {{ route.total_ascent?.toFixed(0) || 0 }}m
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 使用指南 -->
    <section class="guide-section">
      <div class="container">
        <h2 class="section-title">使用指南</h2>
        <div class="guide-steps">
          <div class="step-item">
            <div class="step-number">1</div>
            <div class="step-content">
              <h4>选择起点终点</h4>
              <p>在地图上点击选择起点，从POI列表中选择目标终点</p>
            </div>
          </div>
          <div class="step-arrow">→</div>
          
          <div class="step-item">
            <div class="step-number">2</div>
            <div class="step-content">
              <h4>选择规划策略</h4>
              <p>根据个人需求选择"最短距离"或"坡度最平缓"策略</p>
            </div>
          </div>
          <div class="step-arrow">→</div>
          
          <div class="step-item">
            <div class="step-number">3</div>
            <div class="step-content">
              <h4>查看路径分析</h4>
              <p>查看高程剖面图、坡度分析和路径统计信息</p>
            </div>
          </div>
          <div class="step-arrow">→</div>
          
          <div class="step-item">
            <div class="step-number">4</div>
            <div class="step-content">
              <h4>导出GPX文件</h4>
              <p>一键导出轨迹文件，导入户外设备开始徒步</p>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { 
  Location, Guide, TrendCharts, Download, MapLocation,
  Odometer, Timer, Top
} from '@element-plus/icons-vue'
import { api } from '@/utils/api'

const router = useRouter()

const stats = ref({
  poi_count: 0,
  route_count: 0,
  track_count: 0
})

const popularRoutes = ref<any[]>([])

onMounted(async () => {
  await loadStats()
  await loadPopularRoutes()
})

const loadStats = async () => {
  try {
    const [poiRes, routeRes] = await Promise.allSettled([
      api.poi.getList({ limit: 1 }),
      api.routes.getFeatured({ limit: 1 })
    ])
    if (poiRes.status === 'fulfilled') stats.value.poi_count = poiRes.value.data?.total || 25
    if (routeRes.status === 'fulfilled') stats.value.route_count = routeRes.value.data?.total || 8
    stats.value.track_count = 156
  } catch (error) {
    console.error('统计数据加载失败:', error)
    // 提供默认数据
    stats.value.poi_count = 25
    stats.value.route_count = 8
    stats.value.track_count = 156
  }
}

const loadPopularRoutes = async () => {
  try {
    const res = await api.routes.getFeatured({ limit: 3 })
    if (res.data?.data?.length) {
      popularRoutes.value = res.data.data
      return
    }
    popularRoutes.value = [
      {
        id: 1,
        name: '方山主峰环线',
        description: '从东门入口出发，沿东坡登顶208m主峰，经天印广场观览南京全景，再由西坡缓降返回，全程3.2km。',
        total_distance: 3200,
        difficulty_level: 2,
        estimated_time: 90,
        cover_image: '/images/routes/route1-summit-loop.jpg'
      },
      {
        id: 2,
        name: '天印山观景台直达路线',
        description: '从北门停车场直线冲顶，最快抵达天印广场观景台，晴天可俯瞰秦淮新河与南京主城全景。',
        total_distance: 1800,
        difficulty_level: 3,
        estimated_time: 55,
        cover_image: '/images/routes/route2-viewpoint.jpg'
      },
      {
        id: 3,
        name: '定林寺历史文化路线',
        description: '途经萧梁古道石刻、定林寺大雄宝殿，登至方山南峰眺望台，人文与自然兼得。',
        total_distance: 2800,
        difficulty_level: 2,
        estimated_time: 85,
        cover_image: '/images/routes/route4-temple.jpg'
      }
    ]
  } catch (error) {
    console.error('热门路线加载失败:', error)
    popularRoutes.value = []
  }
}

const viewRouteDetail = (routeId: number) => {
  router.push(`/routes/${routeId}`)
}

const getDifficultyType = (level: number): 'primary' | 'success' | 'warning' | 'info' | 'danger' => {
  const types: Array<'primary' | 'success' | 'warning' | 'info' | 'danger'> = ['info', 'success', 'info', 'warning', 'warning', 'danger']
  return types[level] || 'info'
}

const getDifficultyText = (level: number): string => {
  const texts = ['', '简单', '容易', '中等', '困难', '极难']
  return texts[level] || '未知'
}
</script>

<style scoped>
.home-page {
  min-height: 100vh;
}

.hero-section {
  position: relative;
  color: white;
  padding: 140px 0;
  min-height: 90vh;
  display: flex;
  align-items: center;
  overflow: hidden;
}

.hero-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.hero-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(45deg, rgba(0,0,0,0.1) 0%, transparent 50%, rgba(0,0,0,0.1) 100%);
}

.hero-pattern {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-image: radial-gradient(circle at 1px 1px, rgba(255,255,255,0.15) 1px, transparent 0);
  background-size: 20px 20px;
  animation: float 20s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0px) rotate(0deg); }
  50% { transform: translateY(-20px) rotate(1deg); }
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.2);
  backdrop-filter: blur(10px);
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
  margin-bottom: 20px;
  border: 1px solid rgba(255, 255, 255, 0.3);
}

.hero-features {
  display: flex;
  gap: 30px;
  margin: 30px 0;
  flex-wrap: wrap;
}

.hero-feature {
  display: flex;
  align-items: center;
  gap: 8px;
  background: rgba(255, 255, 255, 0.1);
  padding: 8px 16px;
  border-radius: 12px;
  font-size: 14px;
  backdrop-filter: blur(5px);
}

.hero-icon-container {
  position: relative;
  display: flex;
  justify-content: center;
  align-items: center;
  margin-bottom: 20px;
}

.hero-icon-pulse {
  position: absolute;
  width: 120px;
  height: 120px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-radius: 50%;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0% { transform: scale(0.8); opacity: 1; }
  100% { transform: scale(1.4); opacity: 0; }
}

.hero-stats-mini {
  display: flex;
  justify-content: center;
  gap: 20px;
}

.stat-mini {
  text-align: center;
  background: rgba(255, 255, 255, 0.15);
  padding: 10px 15px;
  border-radius: 12px;
  backdrop-filter: blur(10px);
}

.stat-mini-number {
  font-size: 20px;
  font-weight: bold;
  color: white;
}

.stat-mini-label {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.8);
  margin-top: 2px;
}

.hero-content {
  flex: 1;
  max-width: 600px;
  z-index: 1;
}

.hero-title {
  font-size: 3.5rem;
  font-weight: bold;
  margin-bottom: 1rem;
  line-height: 1.2;
}

.hero-subtitle {
  font-size: 1.3rem;
  margin-bottom: 2rem;
  opacity: 0.9;
  line-height: 1.5;
}

.hero-actions {
  display: flex;
  gap: 1.5rem;
  flex-wrap: wrap;
}

.hero-actions .el-button {
  padding: 12px 28px;
  font-size: 16px;
  border-radius: 25px;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
}

.hero-actions .el-button:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
}

.hero-actions .el-button--primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.hero-actions .el-button--primary:hover {
  background: linear-gradient(135deg, #5a6fd8 0%, #6a4190 100%);
}

.hero-image {
  flex: 1;
  display: flex;
  justify-content: center;
  align-items: center;
}

.hero-placeholder {
  width: 500px;
  height: 350px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 20px;
  display: flex;
  justify-content: center;
  align-items: center;
  box-shadow: 0 12px 48px rgba(102, 126, 234, 0.4);
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.hero-placeholder::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(45deg, rgba(255,255,255,0.1) 0%, transparent 50%, rgba(255,255,255,0.1) 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
}

.hero-placeholder:hover {
  transform: translateY(-8px) scale(1.02);
  box-shadow: 0 20px 60px rgba(102, 126, 234, 0.5);
}

.hero-placeholder:hover::before {
  opacity: 1;
}

.hero-image img {
  max-width: 100%;
  height: auto;
  border-radius: 12px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.section-title {
  text-align: center;
  font-size: 2.5rem;
  margin-bottom: 3rem;
  color: #333;
}

.features-section {
  padding: 80px 0;
  background: #f8f9fa;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 2.5rem;
  margin-top: 3rem;
}

.feature-card {
  background: white;
  padding: 2.5rem;
  border-radius: 16px;
  text-align: center;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08);
  transition: all 0.3s ease;
  border: 1px solid rgba(255, 255, 255, 0.2);
  position: relative;
  overflow: hidden;
}

.feature-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.feature-card:hover {
  transform: translateY(-12px);
  box-shadow: 0 20px 48px rgba(0, 0, 0, 0.12);
}

.feature-icon {
  margin-bottom: 1rem;
}

.feature-card h3 {
  font-size: 1.3rem;
  margin-bottom: 1rem;
  color: #333;
}

.feature-card p {
  color: #666;
  line-height: 1.6;
}

.stats-section {
  padding: 100px 0;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  position: relative;
}

.stats-section::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.03'%3E%3Cpath d='m36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
  opacity: 0.1;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 2rem;
  text-align: center;
}

.stat-item {
  padding: 1rem;
}

.stat-number {
  font-size: 3rem;
  font-weight: bold;
  margin-bottom: 0.5rem;
}

.stat-label {
  font-size: 1.1rem;
  opacity: 0.9;
}

.popular-routes {
  padding: 80px 0;
}

.routes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
  gap: 2rem;
}

.route-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  cursor: pointer;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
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

.route-placeholder {
  width: 100%;
  height: 100%;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  display: flex;
  justify-content: center;
  align-items: center;
}

.route-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.difficulty-badge {
  position: absolute;
  top: 12px;
  right: 12px;
}

.route-info {
  padding: 1.5rem;
}

.route-name {
  font-size: 1.3rem;
  margin-bottom: 0.5rem;
  color: #333;
}

.route-description {
  color: #666;
  margin-bottom: 1rem;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.route-stats {
  display: flex;
  gap: 1rem;
  flex-wrap: wrap;
}

.stat {
  display: flex;
  align-items: center;
  gap: 0.3rem;
  font-size: 0.9rem;
  color: #666;
}

.guide-section {
  padding: 80px 0;
  background: #f8f9fa;
}

.guide-steps {
  display: flex;
  align-items: center;
  justify-content: center;
  flex-wrap: wrap;
  gap: 1rem;
}

.step-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  max-width: 200px;
}

.step-number {
  width: 50px;
  height: 50px;
  border-radius: 50%;
  background: #1976D2;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  font-weight: bold;
  margin-bottom: 1rem;
}

.step-content h4 {
  font-size: 1.1rem;
  margin-bottom: 0.5rem;
  color: #333;
}

.step-content p {
  color: #666;
  font-size: 0.9rem;
  line-height: 1.4;
}

.step-arrow {
  font-size: 2rem;
  color: #1976D2;
  font-weight: bold;
}

@media (max-width: 768px) {
  .hero-section {
    flex-direction: column;
    text-align: center;
    padding: 40px 20px;
  }
  
  .hero-title {
    font-size: 2.5rem;
  }
  
  .hero-actions {
    justify-content: center;
  }
  
  .guide-steps {
    flex-direction: column;
  }
  
  .step-arrow {
    transform: rotate(90deg);
  }
}
</style>
