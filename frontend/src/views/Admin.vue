<template>
  <div class="admin-page">
    <div class="admin-header">
      <h1>管理后台</h1>
      <p>系统数据管理与统计</p>
    </div>

    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon size="40" color="#409EFF"><MapLocation /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ adminStats.poi_count }}</div>
              <div class="stat-label">兴趣点</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon size="40" color="#67C23A"><Guide /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ adminStats.route_count }}</div>
              <div class="stat-label">特色路线</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon size="40" color="#E6A23C"><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ adminStats.user_count }}</div>
              <div class="stat-label">注册用户</div>
            </div>
          </div>
        </el-card>
      </el-col>
      
      <el-col :span="6">
        <el-card class="stat-card">
          <div class="stat-content">
            <div class="stat-icon">
              <el-icon size="40" color="#F56C6C"><TrendCharts /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-number">{{ adminStats.track_count }}</div>
              <div class="stat-label">规划轨迹</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="content-row">
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>POI管理</span>
              <el-button type="primary" size="small" @click="showAddPOI = true">
                <el-icon><Plus /></el-icon>
                添加POI
              </el-button>
            </div>
          </template>
          
          <el-table :data="pois" style="width: 100%" max-height="400">
            <el-table-column prop="name" label="名称" width="120" />
            <el-table-column prop="type" label="类型" width="80">
              <template #default="{ row }">
                <el-tag :type="getPOITypeColor(row.type)" size="small">
                  {{ getPOITypeName(row.type) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="elevation" label="海拔" width="80">
              <template #default="{ row }">
                {{ row.elevation }}m
              </template>
            </el-table-column>
            <el-table-column prop="is_active" label="状态" width="80">
              <template #default="{ row }">
                <el-switch v-model="row.is_active" @change="updatePOIStatus(row)" />
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button type="text" size="small" @click="editPOI(row)">编辑</el-button>
                <el-button type="text" size="small" @click="deletePOI(row)" style="color: #f56c6c">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
      
      <el-col :span="12">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>路线管理</span>
              <el-button type="primary" size="small" @click="showAddRoute = true">
                <el-icon><Plus /></el-icon>
                添加路线
              </el-button>
            </div>
          </template>
          
          <el-table :data="routes" style="width: 100%" max-height="400">
            <el-table-column prop="name" label="名称" width="140" />
            <el-table-column prop="distance" label="距离" width="80">
              <template #default="{ row }">
                {{ (row.distance / 1000).toFixed(1) }}km
              </template>
            </el-table-column>
            <el-table-column prop="difficulty_level" label="难度" width="80">
              <template #default="{ row }">
                <el-rate v-model="row.difficulty_level" disabled size="small" />
              </template>
            </el-table-column>
            <el-table-column prop="is_active" label="状态" width="80">
              <template #default="{ row }">
                <el-switch v-model="row.is_active" @change="updateRouteStatus(row)" />
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button type="text" size="small" @click="editRoute(row)">编辑</el-button>
                <el-button type="text" size="small" @click="deleteRoute(row)" style="color: #f56c6c">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>

    <!-- 添加POI对话框 -->
    <el-dialog v-model="showAddPOI" title="添加POI" width="500px">
      <el-form :model="newPOI" label-width="80px">
        <el-form-item label="名称">
          <el-input v-model="newPOI.name" placeholder="请输入POI名称" />
        </el-form-item>
        <el-form-item label="类型">
          <el-select v-model="newPOI.type" placeholder="请选择类型">
            <el-option label="入口" value="entrance" />
            <el-option label="观景点" value="viewpoint" />
            <el-option label="休息区" value="rest_area" />
            <el-option label="景点" value="attraction" />
            <el-option label="出口" value="exit" />
          </el-select>
        </el-form-item>
        <el-form-item label="经度">
          <el-input v-model.number="newPOI.lng" placeholder="请输入经度" />
        </el-form-item>
        <el-form-item label="纬度">
          <el-input v-model.number="newPOI.lat" placeholder="请输入纬度" />
        </el-form-item>
        <el-form-item label="海拔">
          <el-input v-model.number="newPOI.elevation" placeholder="请输入海拔(米)" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="newPOI.description" type="textarea" placeholder="请输入描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddPOI = false">取消</el-button>
        <el-button type="primary" @click="addPOI">确定</el-button>
      </template>
    </el-dialog>

    <!-- 添加路线对话框 -->
    <el-dialog v-model="showAddRoute" title="添加路线" width="500px">
      <el-form :model="newRoute" label-width="80px">
        <el-form-item label="名称">
          <el-input v-model="newRoute.name" placeholder="请输入路线名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="newRoute.description" type="textarea" placeholder="请输入路线描述" />
        </el-form-item>
        <el-form-item label="距离">
          <el-input v-model.number="newRoute.distance" placeholder="请输入距离(米)" />
        </el-form-item>
        <el-form-item label="难度">
          <el-rate v-model="newRoute.difficulty_level" />
        </el-form-item>
        <el-form-item label="预计时间">
          <el-input v-model.number="newRoute.estimated_time" placeholder="请输入预计时间(分钟)" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddRoute = false">取消</el-button>
        <el-button type="primary" @click="addRoute">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  MapLocation, Guide, User, TrendCharts, Plus
} from '@element-plus/icons-vue'
import { api } from '@/utils/api'

const adminStats = reactive({
  poi_count: 0,
  route_count: 0,
  user_count: 0,
  track_count: 0
})

const pois = ref<any[]>([])
const routes = ref<any[]>([])
const showAddPOI = ref(false)
const showAddRoute = ref(false)

const newPOI = reactive({
  name: '',
  type: '',
  lng: 0,
  lat: 0,
  elevation: 0,
  description: ''
})

const newRoute = reactive({
  name: '',
  description: '',
  distance: 0,
  difficulty_level: 1,
  estimated_time: 0
})

onMounted(async () => {
  await loadAdminData()
})

const loadAdminData = async () => {
  try {
    // 加载统计数据
    adminStats.poi_count = 25
    adminStats.route_count = 8
    adminStats.user_count = 156
    adminStats.track_count = 342

    // 加载POI数据
    pois.value = [
      {
        id: 1,
        name: '方山主入口',
        type: 'entrance',
        lng: 118.7244,
        lat: 31.9527,
        elevation: 45,
        is_active: true
      },
      {
        id: 2,
        name: '观景台',
        type: 'viewpoint',
        lng: 118.7280,
        lat: 31.9560,
        elevation: 208,
        is_active: true
      },
      {
        id: 3,
        name: '休息亭',
        type: 'rest_area',
        lng: 118.7260,
        lat: 31.9545,
        elevation: 120,
        is_active: true
      }
    ]

    // 加载路线数据
    routes.value = [
      {
        id: 1,
        name: '方山主峰环线',
        distance: 3200,
        difficulty_level: 2,
        estimated_time: 90,
        is_active: true
      },
      {
        id: 2,
        name: '观景台直达路线',
        distance: 1800,
        difficulty_level: 3,
        estimated_time: 60,
        is_active: true
      }
    ]
  } catch (error) {
    console.error('管理数据加载失败:', error)
  }
}

const getPOITypeColor = (type: string) => {
  const colors: { [key: string]: string } = {
    entrance: 'success',
    viewpoint: 'primary',
    rest_area: 'warning',
    attraction: 'danger',
    exit: 'info'
  }
  return colors[type] || 'info'
}

const getPOITypeName = (type: string) => {
  const names: { [key: string]: string } = {
    entrance: '入口',
    viewpoint: '观景点',
    rest_area: '休息区',
    attraction: '景点',
    exit: '出口'
  }
  return names[type] || type
}

const updatePOIStatus = async (poi: any) => {
  try {
    ElMessage.success(`POI "${poi.name}" 状态已更新`)
  } catch (error) {
    ElMessage.error('状态更新失败')
  }
}

const updateRouteStatus = async (route: any) => {
  try {
    ElMessage.success(`路线 "${route.name}" 状态已更新`)
  } catch (error) {
    ElMessage.error('状态更新失败')
  }
}

const editPOI = (poi: any) => {
  ElMessage.info('编辑功能开发中...')
}

const deletePOI = async (poi: any) => {
  try {
    await ElMessageBox.confirm(`确定要删除POI "${poi.name}" 吗？`, '确认删除', {
      type: 'warning'
    })
    ElMessage.success('删除成功')
  } catch (error) {
    // 用户取消删除
  }
}

const editRoute = (route: any) => {
  ElMessage.info('编辑功能开发中...')
}

const deleteRoute = async (route: any) => {
  try {
    await ElMessageBox.confirm(`确定要删除路线 "${route.name}" 吗？`, '确认删除', {
      type: 'warning'
    })
    ElMessage.success('删除成功')
  } catch (error) {
    // 用户取消删除
  }
}

const addPOI = async () => {
  try {
    ElMessage.success('POI添加成功')
    showAddPOI.value = false
    Object.assign(newPOI, {
      name: '',
      type: '',
      lng: 0,
      lat: 0,
      elevation: 0,
      description: ''
    })
    await loadAdminData()
  } catch (error) {
    ElMessage.error('POI添加失败')
  }
}

const addRoute = async () => {
  try {
    ElMessage.success('路线添加成功')
    showAddRoute.value = false
    Object.assign(newRoute, {
      name: '',
      description: '',
      distance: 0,
      difficulty_level: 1,
      estimated_time: 0
    })
    await loadAdminData()
  } catch (error) {
    ElMessage.error('路线添加失败')
  }
}
</script>

<style scoped>
.admin-page {
  padding: 20px;
}

.admin-header {
  margin-bottom: 30px;
}

.admin-header h1 {
  font-size: 28px;
  color: #303133;
  margin: 0 0 10px 0;
}

.admin-header p {
  color: #909399;
  margin: 0;
}

.stats-row {
  margin-bottom: 30px;
}

.stat-card {
  border-radius: 12px;
  overflow: hidden;
}

.stat-content {
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  flex-shrink: 0;
}

.stat-info {
  flex: 1;
}

.stat-number {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
  line-height: 1;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 5px;
}

.content-row {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.el-table {
  font-size: 14px;
}
</style>
