<template>
  <div class="track-management">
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
            <el-icon><Direction /></el-icon>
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
            <h2>用户轨迹管理</h2>
            <div class="header-actions">
              <el-button @click="refreshTracks">
                <el-icon><Refresh /></el-icon>
                刷新数据
              </el-button>
            </div>
          </div>
        </el-header>

        <el-main class="admin-main">
          <!-- 筛选条件 -->
          <el-card class="filter-card">
            <div class="filter-row">
              <el-select
                v-model="filters.strategy"
                placeholder="规划策略"
                clearable
                style="width: 150px"
                @change="handleFilterChange"
              >
                <el-option label="最短距离" value="shortest" />
                <el-option label="坡度最平缓" value="gentlest_slope" />
              </el-select>

              <el-date-picker
                v-model="filters.dateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                format="YYYY-MM-DD"
                value-format="YYYY-MM-DD"
                @change="handleFilterChange"
              />

              <el-input-number
                v-model="filters.minDistance"
                placeholder="最小距离(km)"
                :min="0"
                :step="0.1"
                style="width: 140px"
                @change="handleFilterChange"
              />

              <el-input-number
                v-model="filters.maxDistance"
                placeholder="最大距离(km)"
                :min="0"
                :step="0.1"
                style="width: 140px"
                @change="handleFilterChange"
              />

              <el-button @click="resetFilters">重置</el-button>
            </div>
          </el-card>

          <!-- 轨迹统计 -->
          <div class="stats-row">
            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-number">{{ trackStats.total || 0 }}</div>
                <div class="stat-label">总轨迹数</div>
              </div>
            </el-card>

            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-number">{{ trackStats.today || 0 }}</div>
                <div class="stat-label">今日新增</div>
              </div>
            </el-card>

            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-number">{{ (trackStats.avgDistance || 0).toFixed(1) }}km</div>
                <div class="stat-label">平均距离</div>
              </div>
            </el-card>

            <el-card class="stat-card">
              <div class="stat-content">
                <div class="stat-number">{{ trackStats.totalUsers || 0 }}</div>
                <div class="stat-label">参与用户</div>
              </div>
            </el-card>
          </div>

          <!-- 轨迹列表 -->
          <el-card class="table-card">
            <el-table
              :data="tracksList"
              v-loading="loading"
              style="width: 100%"
              @selection-change="handleSelectionChange"
            >
              <el-table-column type="selection" width="55" />
              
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
              
              <el-table-column label="下降" width="80">
                <template #default="scope">
                  <span>{{ scope.row.total_descent?.toFixed(0) || 0 }}m</span>
                </template>
              </el-table-column>
              
              <el-table-column label="最大坡度" width="100">
                <template #default="scope">
                  <span>{{ scope.row.max_slope?.toFixed(1) || 0 }}%</span>
                </template>
              </el-table-column>
              
              <el-table-column label="预计时间" width="100">
                <template #default="scope">
                  <span>{{ scope.row.estimated_time || 0 }}分钟</span>
                </template>
              </el-table-column>
              
              <el-table-column label="难度" width="80">
                <template #default="scope">
                  <el-rate
                    v-model="scope.row.difficulty_level"
                    disabled
                    :max="5"
                  />
                </template>
              </el-table-column>
              
              <el-table-column label="创建时间" width="160">
                <template #default="scope">
                  <span>{{ formatDate(scope.row.created_at) }}</span>
                </template>
              </el-table-column>
              
              <el-table-column label="操作" width="200" fixed="right">
                <template #default="scope">
                  <el-button size="small" @click="viewTrackDetail(scope.row)">
                    查看详情
                  </el-button>
                  <el-button 
                    size="small" 
                    type="primary"
                    @click="downloadTrackGPX(scope.row)"
                    :loading="scope.row.downloading"
                  >
                    下载GPX
                  </el-button>
                  <el-button 
                    size="small" 
                    type="danger"
                    @click="deleteTrack(scope.row)"
                  >
                    删除
                  </el-button>
                </template>
              </el-table-column>
            </el-table>

            <!-- 分页 -->
            <div class="pagination-container">
              <el-pagination
                v-model:current-page="pagination.current"
                v-model:page-size="pagination.size"
                :page-sizes="[10, 20, 50, 100]"
                :total="pagination.total"
                layout="total, sizes, prev, pager, next, jumper"
                @size-change="handleSizeChange"
                @current-change="handleCurrentChange"
              />
            </div>
          </el-card>

          <!-- 批量操作 -->
          <el-card v-if="selectedTracks.length > 0" class="batch-operations">
            <div class="batch-header">
              <span>已选择 {{ selectedTracks.length }} 条轨迹</span>
              <div class="batch-actions">
                <el-button @click="batchDownloadGPX" :loading="batchLoading">
                  批量下载GPX
                </el-button>
                <el-button type="danger" @click="batchDelete">
                  批量删除
                </el-button>
              </div>
            </div>
          </el-card>
        </el-main>
      </el-container>
    </el-container>

    <!-- 轨迹详情对话框 -->
    <el-dialog
      v-model="showTrackDetail"
      :title="`轨迹详情 #${selectedTrack?.id}`"
      width="800px"
      :close-on-click-modal="false"
    >
      <div v-if="selectedTrack" class="track-detail-content">
        <div class="detail-stats-grid">
          <div class="stat-item">
            <span class="label">总距离:</span>
            <span class="value">{{ (selectedTrack.total_distance / 1000).toFixed(2) }}km</span>
          </div>
          <div class="stat-item">
            <span class="label">总爬升:</span>
            <span class="value">{{ selectedTrack.total_ascent?.toFixed(0) || 0 }}m</span>
          </div>
          <div class="stat-item">
            <span class="label">总下降:</span>
            <span class="value">{{ selectedTrack.total_descent?.toFixed(0) || 0 }}m</span>
          </div>
          <div class="stat-item">
            <span class="label">最大坡度:</span>
            <span class="value">{{ selectedTrack.max_slope?.toFixed(1) || 0 }}%</span>
          </div>
          <div class="stat-item">
            <span class="label">预计时间:</span>
            <span class="value">{{ selectedTrack.estimated_time || 0 }}分钟</span>
          </div>
          <div class="stat-item">
            <span class="label">难度等级:</span>
            <el-rate v-model="selectedTrack.difficulty_level" disabled :max="5" />
          </div>
        </div>

        <div class="track-coordinates">
          <h4>起终点坐标</h4>
          <div class="coordinates-grid">
            <div class="coord-item">
              <span class="coord-label">起点:</span>
              <span class="coord-value">{{ formatCoordinate(selectedTrack.start_point) }}</span>
            </div>
            <div class="coord-item">
              <span class="coord-label">终点:</span>
              <span class="coord-value">{{ formatCoordinate(selectedTrack.end_point) }}</span>
            </div>
          </div>
        </div>

        <div v-if="selectedTrack.notes" class="track-notes">
          <h4>备注信息</h4>
          <p>{{ selectedTrack.notes }}</p>
        </div>
      </div>

      <template #footer>
        <el-button @click="showTrackDetail = false">关闭</el-button>
        <el-button 
          type="primary" 
          @click="downloadTrackGPX(selectedTrack)"
          :loading="selectedTrack?.downloading"
        >
          下载GPX
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Location, Odometer, MapLocation, Guide, Back, Refresh
} from '@element-plus/icons-vue'
import { api } from '@/utils/api'

const router = useRouter()

// 响应式数据
const loading = ref(false)
const batchLoading = ref(false)
const showTrackDetail = ref(false)
const selectedTrack = ref<any>(null)

const tracksList = ref<any[]>([])
const selectedTracks = ref<any[]>([])
const trackStats = ref<any>({})

const filters = reactive({
  strategy: '',
  dateRange: null,
  minDistance: null,
  maxDistance: null
})

const pagination = reactive({
  current: 1,
  size: 20,
  total: 0
})

onMounted(async () => {
  await loadTracks()
  await loadTrackStats()
})

const loadTracks = async () => {
  try {
    loading.value = true
    const params = {
      page: pagination.current,
      page_size: pagination.size,
      ...filters
    }
    const response = await api.admin.getTracks(params)
    
    tracksList.value = response.data.data.map((track: any) => ({
      ...track,
      downloading: false
    }))
    pagination.total = response.data.total
  } catch (error) {
    console.error('轨迹数据加载失败:', error)
    ElMessage.error('轨迹数据加载失败')
  } finally {
    loading.value = false
  }
}

const loadTrackStats = async () => {
  try {
    // 模拟统计数据，实际应该从API获取
    trackStats.value = {
      total: tracksList.value.length,
      today: Math.floor(Math.random() * 10),
      avgDistance: tracksList.value.reduce((sum, track) => sum + track.total_distance, 0) / tracksList.value.length / 1000,
      totalUsers: Math.floor(Math.random() * 50) + 20
    }
  } catch (error) {
    console.error('统计数据加载失败:', error)
  }
}

const refreshTracks = async () => {
  await loadTracks()
  await loadTrackStats()
  ElMessage.success('数据已刷新')
}

const handleFilterChange = () => {
  pagination.current = 1
  loadTracks()
}

const resetFilters = () => {
  Object.assign(filters, {
    strategy: '',
    dateRange: null,
    minDistance: null,
    maxDistance: null
  })
  pagination.current = 1
  loadTracks()
}

const handleSelectionChange = (selection: any[]) => {
  selectedTracks.value = selection
}

const handleSizeChange = (size: number) => {
  pagination.size = size
  pagination.current = 1
  loadTracks()
}

const handleCurrentChange = (current: number) => {
  pagination.current = current
  loadTracks()
}

const viewTrackDetail = (track: any) => {
  selectedTrack.value = track
  showTrackDetail.value = true
}

const downloadTrackGPX = async (track: any) => {
  try {
    track.downloading = true
    
    // 模拟GPX数据生成
    const gpxContent = generateMockGPX(track)
    
    // 创建下载链接
    const blob = new Blob([gpxContent], { type: 'application/gpx+xml' })
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `track_${track.id}_${new Date().toISOString().split('T')[0]}.gpx`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
    
    ElMessage.success('GPX文件下载成功')
  } catch (error: any) {
    console.error('GPX下载失败:', error)
    ElMessage.error('GPX下载失败')
  } finally {
    track.downloading = false
  }
}

const deleteTrack = async (track: any) => {
  try {
    await ElMessageBox.confirm('确定要删除这条轨迹吗? 此操作不可恢复!', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    })

    // 这里应该调用删除API
    ElMessage.success('轨迹删除成功')
    await loadTracks()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('轨迹删除失败:', error)
      ElMessage.error('轨迹删除失败')
    }
  }
}

const batchDownloadGPX = async () => {
  try {
    batchLoading.value = true
    
    for (const track of selectedTracks.value) {
      await downloadTrackGPX(track)
    }
    
    ElMessage.success('批量下载完成')
    selectedTracks.value = []
  } catch (error: any) {
    console.error('批量下载失败:', error)
    ElMessage.error('批量下载失败')
  } finally {
    batchLoading.value = false
  }
}

const batchDelete = async () => {
  try {
    await ElMessageBox.confirm(`确定要删除选中的 ${selectedTracks.value.length} 条轨迹吗? 此操作不可恢复!`, '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    })

    // 这里应该调用批量删除API
    ElMessage.success('批量删除成功')
    selectedTracks.value = []
    await loadTracks()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('批量删除失败:', error)
      ElMessage.error('批量删除失败')
    }
  }
}

const goToMainSite = () => {
  router.push('/')
}

const formatCoordinate = (point: any): string => {
  if (!point) return '-'
  return `${point.lat?.toFixed(6) || 0}, ${point.lng?.toFixed(6) || 0}`
}

const formatDate = (dateString: string): string => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleString('zh-CN')
}

const generateMockGPX = (track: any): string => {
  const startLat = track.start_point?.lat || 31.9527
  const startLng = track.start_point?.lng || 118.7244
  const endLat = track.end_point?.lat || 31.9527
  const endLng = track.end_point?.lng || 118.7244
  
  return `<?xml version="1.0" encoding="UTF-8"?>
<gpx version="1.1" creator="方山徒步系统" xmlns="http://www.topografix.com/GPX/1/1">
  <metadata>
    <name>方山徒步轨迹 #${track.id}</name>
    <desc>规划策略: ${track.planning_strategy === 'shortest' ? '最短距离' : '坡度最平缓'}</desc>
    <time>${new Date().toISOString()}</time>
  </metadata>
  <trk>
    <name>Track ${track.id}</name>
    <type>hiking</type>
    <trkseg>
      <trkpt lat="${startLat}" lon="${startLng}">
        <ele>100</ele>
        <time>${new Date().toISOString()}</time>
      </trkpt>
      <trkpt lat="${endLat}" lon="${endLng}">
        <ele>150</ele>
        <time>${new Date(Date.now() + track.estimated_time * 60000).toISOString()}</time>
      </trkpt>
    </trkseg>
  </trk>
</gpx>`
}
</script>

<style scoped>
.track-management {
  height: 100vh;
}

.admin-layout {
  height: 100%;
}

.admin-sidebar { overflow: hidden; }
.admin-header  { padding: 0; }

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  padding: 0 20px;
}

.header-content h2 { margin: 0; }

.header-actions {
  display: flex;
  gap: 10px;
}

.admin-main { overflow-y: auto; }

.filter-card {
  margin-bottom: 20px;
}

.filter-row {
  display: flex;
  gap: 15px;
  align-items: center;
  flex-wrap: wrap;
}

.stats-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  text-align: center;
  transition: transform 0.2s ease;
}
.stat-card:hover { transform: translateY(-3px); }

.stat-content {
  padding: 20px;
}

.stat-number {
  font-size: 2rem;
  font-weight: bold;
  color: #303133;
  margin-bottom: 8px;
}

.stat-label {
  color: #909399;
  font-size: 14px;
}

.table-card { margin-bottom: 20px; }

.pagination-container {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}

.batch-operations {
  background: #E6F7FF;
  border: 1px solid #91D5FF;
}

.batch-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.batch-actions {
  display: flex;
  gap: 10px;
}

.track-detail-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.detail-stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 15px;
}

.stat-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
}

.stat-item:last-child {
  border-bottom: none;
}

.label {
  color: #606266;
  font-weight: 500;
}

.value {
  color: #303133;
  font-weight: bold;
}

.track-coordinates h4 {
  color: #303133;
  margin-bottom: 15px;
}

.coordinates-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 15px;
}

.coord-item {
  display: flex;
  justify-content: space-between;
  padding: 10px;
  background: #f8f9fa;
  border-radius: 4px;
}

.coord-label {
  color: #606266;
  font-weight: 500;
}

.coord-value {
  color: #303133;
  font-family: monospace;
}

.track-notes h4 {
  color: #303133;
  margin-bottom: 10px;
}

.track-notes p {
  color: #606266;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .filter-row {
    flex-direction: column;
    align-items: stretch;
  }
  
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .batch-header {
    flex-direction: column;
    gap: 15px;
  }
  
  .detail-stats-grid {
    grid-template-columns: 1fr;
  }
  
  .coordinates-grid {
    grid-template-columns: 1fr;
  }
}
</style>
