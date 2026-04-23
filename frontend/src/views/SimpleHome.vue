<template>
  <div class="home-page">

    <!-- Hero区域 -->
    <section class="hero">
      <div class="hero-bg">
        <div class="hero-bg-circle c1"></div>
        <div class="hero-bg-circle c2"></div>
        <div class="hero-bg-circle c3"></div>
      </div>
      <div class="hero-inner">
        <div class="hero-left">
          <div class="hero-badge">
            <el-icon><Location /></el-icon>
            南京方山 · 江宁区核心景区
          </div>
          <h1 class="hero-title">智能徒步<br><span class="gradient-text">路径规划系统</span></h1>
          <p class="hero-desc">
            基于 WebGIS 技术，提供最短距离与坡度最平缓两种策略智能规划，
            实时高程剖面图，GPX 轨迹一键导出，让每次徒步更安全、更科学。
          </p>
          <div class="hero-btns">
            <el-button type="primary" size="large" class="btn-primary-grad" @click="router.push('/planning')">
              <el-icon><MapLocation /></el-icon>
              开始规划路径
            </el-button>
            <el-button size="large" class="btn-outline" @click="router.push('/routes')">
              <el-icon><Guide /></el-icon>
              浏览特色路线
            </el-button>
          </div>
          <div class="hero-stats">
            <div class="hstat" v-for="s in heroStats" :key="s.label">
              <span class="hstat-val">{{ s.value }}</span>
              <span class="hstat-lbl">{{ s.label }}</span>
            </div>
          </div>
        </div>
        <div class="hero-right">
          <div class="hero-map-card">
            <div class="map-card-header">
              <div class="map-dot red"></div><div class="map-dot yellow"></div><div class="map-dot green"></div>
              <span class="map-card-title">路径规划预览</span>
            </div>
            <div class="map-card-body">
              <svg viewBox="0 0 300 200" class="map-svg">
                <defs>
                  <linearGradient id="pathGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stop-color="#22c55e"/>
                    <stop offset="40%" stop-color="#f59e0b"/>
                    <stop offset="70%" stop-color="#ef4444"/>
                    <stop offset="100%" stop-color="#22c55e"/>
                  </linearGradient>
                </defs>
                <!-- 地形轮廓 -->
                <path d="M0 160 Q40 140 70 110 Q100 80 130 60 Q160 40 180 55 Q200 70 220 90 Q250 120 280 130 L300 160 Z" fill="rgba(102,126,234,0.08)"/>
                <!-- 路径线 -->
                <path d="M30 155 Q60 130 90 100 Q120 70 150 52 Q175 40 200 58 Q225 75 250 110 Q268 130 285 140" stroke="url(#pathGrad)" stroke-width="4" fill="none" stroke-linecap="round" stroke-dasharray="6 3"/>
                <!-- 起点 -->
                <circle cx="30" cy="155" r="8" fill="#667eea"/>
                <circle cx="30" cy="155" r="4" fill="white"/>
                <!-- 终点 -->
                <circle cx="285" cy="140" r="8" fill="#764ba2"/>
                <circle cx="285" cy="140" r="4" fill="white"/>
                <!-- POI点 -->
                <circle cx="150" cy="52" r="5" fill="#f59e0b"/>
                <circle cx="210" cy="62" r="5" fill="#22c55e"/>
                <circle cx="90" cy="100" r="5" fill="#ef4444"/>
                <!-- 标签 -->
                <text x="15" y="175" font-size="9" fill="#667eea" font-weight="bold">起点</text>
                <text x="270" y="158" font-size="9" fill="#764ba2" font-weight="bold">终点</text>
                <text x="138" y="45" font-size="9" fill="#f59e0b">观景台</text>
              </svg>
              <div class="map-card-info">
                <div class="info-chip"><el-icon><Odometer /></el-icon> 3.2 km</div>
                <div class="info-chip success"><el-icon><Top /></el-icon> 爬升 180m</div>
                <div class="info-chip warning"><el-icon><Timer /></el-icon> 约 90 min</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 功能特色 -->
    <section class="features">
      <div class="section-inner">
        <div class="section-header">
          <h2 class="section-title">核心功能</h2>
          <p class="section-sub">专为近郊徒步爱好者设计，安全规划每一条路</p>
        </div>
        <div class="features-grid">
          <div class="feat-card" v-for="f in features" :key="f.title" @click="router.push(f.link)">
            <div class="feat-icon" :style="{ background: f.bg }">
              <el-icon size="28" :color="f.color"><component :is="f.icon" /></el-icon>
            </div>
            <h3>{{ f.title }}</h3>
            <p>{{ f.desc }}</p>
            <span class="feat-arrow">→</span>
          </div>
        </div>
      </div>
    </section>

    <!-- 使用流程 -->
    <section class="steps">
      <div class="section-inner">
        <div class="section-header">
          <h2 class="section-title">三步开始徒步规划</h2>
        </div>
        <div class="steps-grid">
          <div class="step-item" v-for="(step, i) in steps" :key="i">
            <div class="step-num">{{ i + 1 }}</div>
            <h4>{{ step.title }}</h4>
            <p>{{ step.desc }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 数据统计横幅 -->
    <section class="stats-banner">
      <div class="section-inner">
        <div class="stats-row">
          <div class="stat-item" v-for="s in bannerStats" :key="s.label">
            <div class="stat-num">{{ s.value }}</div>
            <div class="stat-label">{{ s.label }}</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Footer -->
    <footer class="home-footer">
      <p>© 2025 南京方山徒步路径规划系统 · 毕业设计项目</p>
    </footer>

  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { MapLocation, Guide, Location, Odometer, Timer, Top, TrendCharts, Download, DataAnalysis } from '@element-plus/icons-vue'

const router = useRouter()

const heroStats = [
  { value: '25+', label: '兴趣点' },
  { value: '8条', label: '特色路线' },
  { value: '208m', label: '最高海拔' },
  { value: '2种', label: '规划策略' },
]

const features = [
  {
    icon: 'MapLocation', title: '智能路径规划', color: '#667eea',
    bg: 'rgba(102,126,234,0.1)',
    desc: '支持最短距离与坡度最平缓两种策略，在地图上点击选择起终点即可规划。',
    link: '/planning'
  },
  {
    icon: 'TrendCharts', title: '坡度可视化', color: '#f59e0b',
    bg: 'rgba(245,158,11,0.1)',
    desc: '路径按坡度分段着色，配合高程剖面图直观展示爬升难度与地形变化。',
    link: '/planning'
  },
  {
    icon: 'Download', title: 'GPX轨迹导出', color: '#22c55e',
    bg: 'rgba(34,197,94,0.1)',
    desc: '一键导出含经纬度、高程、坡度的标准GPX文件，兼容各类户外导航设备。',
    link: '/planning'
  },
  {
    icon: 'DataAnalysis', title: '特色路线推荐', color: '#ef4444',
    bg: 'rgba(239,68,68,0.1)',
    desc: '精选多条方山特色徒步路线，含路线详情、难度评级和亮点介绍。',
    link: '/routes'
  },
]

const steps = [
  { title: '选择起终点', desc: '在地图上点击设置起点，选择目标 POI 或任意位置作为终点。' },
  { title: '选择规划策略', desc: '根据体力和需求，选择最短距离或坡度最平缓策略进行路径计算。' },
  { title: '导出轨迹', desc: '查看高程剖面图，确认路线后一键导出 GPX 文件，导入设备出发。' },
]

const bannerStats = [
  { value: '25+', label: '景区兴趣点' },
  { value: '8条', label: '精选特色路线' },
  { value: '2种', label: '路径规划策略' },
  { value: '30m', label: 'DEM数据精度' },
  { value: '100%', label: 'GPX标准兼容' },
]
</script>

<style scoped>
.home-page { background: #f5f6fa; }

/* Hero */
.hero {
  position: relative;
  min-height: 90vh;
  display: flex;
  align-items: center;
  overflow: hidden;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
}

.hero-bg { position: absolute; inset: 0; overflow: hidden; }
.hero-bg-circle {
  position: absolute;
  border-radius: 50%;
  opacity: 0.15;
}
.c1 { width: 600px; height: 600px; background: #667eea; top: -200px; right: -100px; animation: float1 8s ease-in-out infinite; }
.c2 { width: 400px; height: 400px; background: #764ba2; bottom: -100px; left: 10%; animation: float2 10s ease-in-out infinite; }
.c3 { width: 300px; height: 300px; background: #f59e0b; top: 30%; left: 40%; animation: float1 12s ease-in-out infinite reverse; }

@keyframes float1 { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-30px); } }
@keyframes float2 { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(20px); } }

.hero-inner {
  position: relative;
  z-index: 1;
  max-width: 1280px;
  margin: 0 auto;
  padding: 80px 24px;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 60px;
  align-items: center;
  width: 100%;
}

.hero-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: rgba(102, 126, 234, 0.2);
  border: 1px solid rgba(102, 126, 234, 0.4);
  color: #a5b4fc;
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 13px;
  margin-bottom: 24px;
}

.hero-title {
  font-size: 3.2rem;
  font-weight: 800;
  color: white;
  line-height: 1.2;
  margin-bottom: 20px;
}

.gradient-text {
  background: linear-gradient(135deg, #667eea, #f59e0b);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.hero-desc {
  color: rgba(255,255,255,0.7);
  font-size: 16px;
  line-height: 1.7;
  margin-bottom: 36px;
}

.hero-btns { display: flex; gap: 16px; margin-bottom: 40px; flex-wrap: wrap; }

.btn-primary-grad {
  background: linear-gradient(135deg, #667eea, #764ba2) !important;
  border: none !important;
  border-radius: 12px !important;
  padding: 14px 28px !important;
  font-size: 15px !important;
  font-weight: 600 !important;
  box-shadow: 0 8px 24px rgba(102,126,234,0.4) !important;
  transition: all 0.3s ease !important;
}
.btn-primary-grad:hover { transform: translateY(-2px) !important; box-shadow: 0 12px 32px rgba(102,126,234,0.5) !important; }

.btn-outline {
  background: rgba(255,255,255,0.08) !important;
  border: 1px solid rgba(255,255,255,0.3) !important;
  color: white !important;
  border-radius: 12px !important;
  padding: 14px 28px !important;
  font-size: 15px !important;
  font-weight: 600 !important;
  backdrop-filter: blur(10px);
}
.btn-outline:hover { background: rgba(255,255,255,0.15) !important; }

.hero-stats { display: flex; gap: 32px; }
.hstat { text-align: center; }
.hstat-val { display: block; font-size: 22px; font-weight: 700; color: white; }
.hstat-lbl { font-size: 12px; color: rgba(255,255,255,0.6); }

/* Hero Card */
.hero-map-card {
  background: rgba(255,255,255,0.05);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255,255,255,0.15);
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0,0,0,0.3);
}

.map-card-header {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 12px 16px;
  background: rgba(255,255,255,0.08);
  border-bottom: 1px solid rgba(255,255,255,0.1);
}
.map-dot { width: 10px; height: 10px; border-radius: 50%; }
.map-dot.red { background: #ef4444; }
.map-dot.yellow { background: #f59e0b; }
.map-dot.green { background: #22c55e; }
.map-card-title { color: rgba(255,255,255,0.7); font-size: 12px; margin-left: 8px; }

.map-card-body { padding: 20px; }
.map-svg { width: 100%; border-radius: 10px; background: rgba(255,255,255,0.03); }
.map-card-info { display: flex; gap: 10px; margin-top: 12px; flex-wrap: wrap; }
.info-chip {
  display: flex; align-items: center; gap: 4px;
  background: rgba(255,255,255,0.1);
  color: rgba(255,255,255,0.8);
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
}
.info-chip.success { background: rgba(34,197,94,0.2); color: #86efac; }
.info-chip.warning { background: rgba(245,158,11,0.2); color: #fcd34d; }

/* Sections */
.section-inner { max-width: 1280px; margin: 0 auto; padding: 80px 24px; }
.section-header { text-align: center; margin-bottom: 50px; }
.section-title { font-size: 2.2rem; font-weight: 700; color: #1a1a2e; margin-bottom: 12px; }
.section-sub { color: #666; font-size: 16px; }

/* Features */
.features { background: white; }
.features-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 24px; }
.feat-card {
  padding: 32px;
  border-radius: 20px;
  border: 1px solid #f0f0f0;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}
.feat-card:hover { transform: translateY(-6px); box-shadow: 0 20px 50px rgba(0,0,0,0.1); border-color: transparent; }
.feat-icon {
  width: 60px; height: 60px;
  border-radius: 16px;
  display: flex; align-items: center; justify-content: center;
  margin-bottom: 20px;
}
.feat-card h3 { font-size: 18px; font-weight: 700; color: #1a1a2e; margin-bottom: 10px; }
.feat-card p { color: #666; font-size: 14px; line-height: 1.6; }
.feat-arrow {
  position: absolute; right: 24px; bottom: 24px;
  font-size: 18px; color: #ccc;
  transition: all 0.3s ease;
}
.feat-card:hover .feat-arrow { color: #667eea; transform: translateX(4px); }

/* Steps */
.steps { background: linear-gradient(135deg, #667eea08, #764ba208); }
.steps-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 40px; }
.step-item { text-align: center; position: relative; }
.step-item:not(:last-child)::after {
  content: '→';
  position: absolute;
  right: -20px;
  top: 20px;
  font-size: 24px;
  color: #ccc;
}
.step-num {
  width: 50px; height: 50px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 20px; font-weight: 700;
  margin: 0 auto 16px;
}
.step-item h4 { font-size: 16px; font-weight: 700; color: #1a1a2e; margin-bottom: 10px; }
.step-item p { font-size: 14px; color: #666; line-height: 1.6; }

/* Stats Banner */
.stats-banner { background: linear-gradient(135deg, #1a1a2e, #16213e); }
.stats-banner .section-inner { padding: 60px 24px; }
.stats-row { display: flex; justify-content: space-around; flex-wrap: wrap; gap: 30px; }
.stat-item { text-align: center; }
.stat-num { font-size: 2.4rem; font-weight: 800; color: white; margin-bottom: 6px; }
.stat-label { color: rgba(255,255,255,0.6); font-size: 13px; }

/* Footer */
.home-footer { background: #0f0f1a; padding: 24px; text-align: center; color: rgba(255,255,255,0.4); font-size: 13px; }

/* Responsive */
@media (max-width: 900px) {
  .hero-inner { grid-template-columns: 1fr; }
  .hero-right { display: none; }
  .hero-title { font-size: 2.4rem; }
  .steps-grid { grid-template-columns: 1fr; }
  .step-item::after { display: none; }
}
</style>

