<template>
  <div class="poi-management">
    <el-container class="admin-layout">
      <el-aside width="250px" class="admin-sidebar">
        <div class="admin-logo">
          <el-icon size="30" color="#a5b4fc"><MapLocation /></el-icon>
          <div class="admin-logo-text">
            <span class="admin-logo-title">管理后台</span>
            <span class="admin-logo-sub">方山徒步系统</span>
          </div>
        </div>
        <el-menu :default-active="$route.path" router class="admin-menu">
          <el-menu-item index="/admin">
            <el-icon><Odometer /></el-icon><span>仪表板</span>
          </el-menu-item>
          <el-menu-item index="/admin/pois">
            <el-icon><MapLocation /></el-icon><span>POI管理</span>
          </el-menu-item>
          <el-menu-item index="/admin/tracks">
            <el-icon><Guide /></el-icon><span>轨迹管理</span>
          </el-menu-item>
          <el-menu-item @click="$router.push('/')">
            <el-icon><Back /></el-icon><span>返回主站</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <el-container>
        <el-header class="admin-header">
          <div class="header-content">
            <h2>POI管理</h2>
            <el-button type="primary" @click="showCreateDialog = true">
              <el-icon><Plus /></el-icon>
              添加POI
            </el-button>
          </div>
        </el-header>

        <el-main class="admin-main">
          <!-- 筛选条件 -->
          <el-card class="filter-card">
            <div class="filter-row">
              <el-input
                v-model="filters.name"
                placeholder="搜索POI名称"
                style="width: 200px"
                @input="handleFilterChange"
              >
                <template #prefix>
                  <el-icon><Search /></el-icon>
                </template>
              </el-input>

              <el-select
                v-model="filters.type"
                placeholder="POI类型"
                clearable
                style="width: 150px"
                @change="handleFilterChange"
              >
                <el-option
                  v-for="type in poiTypes"
                  :key="type.type"
                  :label="type.display_name"
                  :value="type.type"
                />
              </el-select>

              <el-select
                v-model="filters.status"
                placeholder="状态"
                clearable
                style="width: 120px"
                @change="handleFilterChange"
              >
                <el-option label="启用" value="active" />
                <el-option label="禁用" value="inactive" />
              </el-select>

              <el-button @click="resetFilters">重置</el-button>
            </div>
          </el-card>

          <!-- POI列表 -->
          <el-card class="table-card">
            <el-table
              :data="paginatedPOIs"
              v-loading="loading"
              style="width: 100%"
              @selection-change="handleSelectionChange"
            >
              <el-table-column type="selection" width="55" />
              
              <el-table-column prop="id" label="ID" width="80" />
              
              <el-table-column prop="name" label="名称" width="150" />
              
              <el-table-column prop="type" label="类型" width="120">
                <template #default="scope">
                  <span class="type-text">{{ getPOITypeName(scope.row.type) }}</span>
                </template>
              </el-table-column>
              
              <el-table-column label="位置" width="180">
                <template #default="scope">
                  <span>{{ scope.row.lat?.toFixed(6) }}, {{ scope.row.lng?.toFixed(6) }}</span>
                </template>
              </el-table-column>
              
              <el-table-column prop="elevation" label="海拔(m)" width="100">
                <template #default="scope">
                  <span>{{ scope.row.elevation?.toFixed(1) || '-' }}</span>
                </template>
              </el-table-column>
              
              <el-table-column prop="is_active" label="状态" width="80">
                <template #default="scope">
                  <el-tag :type="scope.row.is_active ? 'success' : 'danger'">
                    {{ scope.row.is_active ? '启用' : '禁用' }}
                  </el-tag>
                </template>
              </el-table-column>
              
              <el-table-column label="创建时间" width="160">
                <template #default="scope">
                  <span>{{ formatDate(scope.row.created_at) }}</span>
                </template>
              </el-table-column>
              
              <el-table-column label="操作" width="200" fixed="right">
                <template #default="scope">
                  <el-button size="small" @click="editPOI(scope.row)">
                    编辑
                  </el-button>
                  <el-button 
                    size="small" 
                    :type="scope.row.is_active ? 'warning' : 'success'"
                    @click="togglePOIStatus(scope.row)"
                  >
                    {{ scope.row.is_active ? '禁用' : '启用' }}
                  </el-button>
                  <el-button 
                    size="small" 
                    type="danger"
                    @click="deletePOI(scope.row)"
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
                :total="filteredPOIs.length"
                layout="total, sizes, prev, pager, next, jumper"
                @size-change="handleSizeChange"
                @current-change="handleCurrentChange"
              />
            </div>
          </el-card>

          <!-- 批量操作 -->
          <el-card v-if="selectedPOIs.length > 0" class="batch-operations">
            <div class="batch-header">
              <span>已选择 {{ selectedPOIs.length }} 个POI</span>
              <div class="batch-actions">
                <el-button @click="batchEnable">批量启用</el-button>
                <el-button @click="batchDisable">批量禁用</el-button>
                <el-button type="danger" @click="batchDelete">批量删除</el-button>
              </div>
            </div>
          </el-card>
        </el-main>
      </el-container>
    </el-container>

    <!-- 创建/编辑POI对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      :title="editingPOI ? '编辑POI' : '创建POI'"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="poiFormRef"
        :model="poiForm"
        :rules="poiRules"
        label-width="100px"
      >
        <el-form-item label="名称" prop="name">
          <el-input v-model="poiForm.name" placeholder="请输入POI名称" />
        </el-form-item>

        <el-form-item label="类型" prop="type">
          <el-select v-model="poiForm.type" placeholder="选择POI类型">
            <el-option
              v-for="type in poiTypes"
              :key="type.type"
              :label="type.display_name"
              :value="type.type"
            />
          </el-select>
        </el-form-item>

        <div class="form-row">
          <el-form-item label="经度" prop="lng">
            <el-input-number
              v-model="poiForm.lng"
              :precision="6"
              :step="0.000001"
              :min="118.860"
              :max="118.890"
              style="width: 100%"
            />
          </el-form-item>

          <el-form-item label="纬度" prop="lat">
            <el-input-number
              v-model="poiForm.lat"
              :precision="6"
              :step="0.000001"
              :min="31.890"
              :max="31.908"
              style="width: 100%"
            />
          </el-form-item>
        </div>

        <el-form-item label="海拔(m)" prop="elevation">
          <el-input-number
            v-model="poiForm.elevation"
            :precision="1"
            :step="0.1"
            :min="0"
            :max="500"
            style="width: 100%"
          />
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input
            v-model="poiForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入POI描述"
          />
        </el-form-item>

        <el-form-item label="图片URL" prop="image_url">
          <el-input v-model="poiForm.image_url" placeholder="请输入图片URL(可选)" />
        </el-form-item>

        <el-form-item label="设施信息" prop="facilities">
          <el-input
            v-model="poiForm.facilities"
            type="textarea"
            :rows="2"
            placeholder="请输入设施信息(JSON格式,可选)"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="savePOI" :loading="saving">
          {{ editingPOI ? '更新' : '创建' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search } from '@element-plus/icons-vue'
import { api } from '@/utils/api'

// 响应式数据
const loading = ref(false)
const saving = ref(false)
const showCreateDialog = ref(false)
const editingPOI = ref<any>(null)
const poiFormRef = ref()

const poisList = ref<any[]>([])
const poiTypes = ref<any[]>([])
const selectedPOIs = ref<any[]>([])

const filters = reactive({
  name: '',
  type: '',
  status: ''
})

const pagination = reactive({
  current: 1,
  size: 20
})

const poiForm = reactive({
  name: '',
  type: '',
  lng: 118.7244,
  lat: 31.9527,
  elevation: null,
  description: '',
  image_url: '',
  facilities: '',
  scenic_area_id: 1
})

const poiRules = {
  name: [
    { required: true, message: '请输入POI名称', trigger: 'blur' },
    { min: 2, max: 50, message: '名称长度在2到50个字符', trigger: 'blur' }
  ],
  type: [
    { required: true, message: '请选择POI类型', trigger: 'change' }
  ],
  lng: [
    { required: true, message: '请输入经度', trigger: 'blur' }
  ],
  lat: [
    { required: true, message: '请输入纬度', trigger: 'blur' }
  ]
}

// 计算属性
const filteredPOIs = computed(() => {
  let result = poisList.value

  if (filters.name) {
    result = result.filter(poi => 
      poi.name.toLowerCase().includes(filters.name.toLowerCase())
    )
  }

  if (filters.type) {
    result = result.filter(poi => poi.type === filters.type)
  }

  if (filters.status) {
    const isActive = filters.status === 'active'
    result = result.filter(poi => poi.is_active === isActive)
  }

  return result
})

const paginatedPOIs = computed(() => {
  const start = (pagination.current - 1) * pagination.size
  const end = start + pagination.size
  return filteredPOIs.value.slice(start, end)
})

onMounted(async () => {
  await loadPOIs()
  await loadPOITypes()
})

const loadPOIs = async () => {
  try {
    loading.value = true
    const response = await api.poi.getList({ active_only: false, limit: 1000 })
    poisList.value = response.data.data
  } catch (error) {
    console.error('POI列表加载失败:', error)
    ElMessage.error('POI列表加载失败')
  } finally {
    loading.value = false
  }
}

const loadPOITypes = async () => {
  try {
    const response = await api.poi.getTypes()
    poiTypes.value = response.data.types
  } catch (error) {
    console.error('POI类型加载失败:', error)
  }
}

const handleFilterChange = () => {
  pagination.current = 1
}

const resetFilters = () => {
  Object.assign(filters, {
    name: '',
    type: '',
    status: ''
  })
  pagination.current = 1
}

const handleSelectionChange = (selection: any[]) => {
  selectedPOIs.value = selection
}

const handleSizeChange = (size: number) => {
  pagination.size = size
  pagination.current = 1
}

const handleCurrentChange = (current: number) => {
  pagination.current = current
}

const editPOI = (poi: any) => {
  editingPOI.value = poi
  Object.assign(poiForm, {
    name: poi.name,
    type: poi.type,
    lng: poi.lng,
    lat: poi.lat,
    elevation: poi.elevation,
    description: poi.description || '',
    image_url: poi.image_url || '',
    facilities: poi.facilities || '',
    scenic_area_id: poi.scenic_area_id || 1
  })
  showCreateDialog.value = true
}

const savePOI = async () => {
  if (!poiFormRef.value) return

  try {
    await poiFormRef.value.validate()
  } catch (error) {
    return
  }

  saving.value = true

  try {
    if (editingPOI.value) {
      // 更新POI
      await api.admin.updatePOI(editingPOI.value.id, poiForm)
      ElMessage.success('POI更新成功')
    } else {
      // 创建POI
      await api.admin.createPOI(poiForm)
      ElMessage.success('POI创建成功')
    }

    showCreateDialog.value = false
    resetForm()
    await loadPOIs()
  } catch (error: any) {
    console.error('POI保存失败:', error)
    ElMessage.error(error.response?.data?.detail || 'POI保存失败')
  } finally {
    saving.value = false
  }
}

const togglePOIStatus = async (poi: any) => {
  try {
    const action = poi.is_active ? '禁用' : '启用'
    await ElMessageBox.confirm(`确定要${action}这个POI吗?`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    await api.admin.updatePOI(poi.id, { is_active: !poi.is_active })
    ElMessage.success(`POI${action}成功`)
    await loadPOIs()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('POI状态更新失败:', error)
      ElMessage.error('POI状态更新失败')
    }
  }
}

const deletePOI = async (poi: any) => {
  try {
    await ElMessageBox.confirm('确定要删除这个POI吗? 此操作不可恢复!', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    })

    await api.admin.deletePOI(poi.id)
    ElMessage.success('POI删除成功')
    await loadPOIs()
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('POI删除失败:', error)
      ElMessage.error('POI删除失败')
    }
  }
}

const batchEnable = async () => {
  try {
    await ElMessageBox.confirm(`确定要启用选中的 ${selectedPOIs.value.length} 个POI吗?`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'info'
    })

    for (const poi of selectedPOIs.value) {
      if (!poi.is_active) {
        await api.admin.updatePOI(poi.id, { is_active: true })
      }
    }

    ElMessage.success('批量启用成功')
    await loadPOIs()
    selectedPOIs.value = []
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('批量启用失败:', error)
      ElMessage.error('批量启用失败')
    }
  }
}

const batchDisable = async () => {
  try {
    await ElMessageBox.confirm(`确定要禁用选中的 ${selectedPOIs.value.length} 个POI吗?`, '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })

    for (const poi of selectedPOIs.value) {
      if (poi.is_active) {
        await api.admin.updatePOI(poi.id, { is_active: false })
      }
    }

    ElMessage.success('批量禁用成功')
    await loadPOIs()
    selectedPOIs.value = []
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('批量禁用失败:', error)
      ElMessage.error('批量禁用失败')
    }
  }
}

const batchDelete = async () => {
  try {
    await ElMessageBox.confirm(`确定要删除选中的 ${selectedPOIs.value.length} 个POI吗? 此操作不可恢复!`, '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'error'
    })

    for (const poi of selectedPOIs.value) {
      await api.admin.deletePOI(poi.id)
    }

    ElMessage.success('批量删除成功')
    await loadPOIs()
    selectedPOIs.value = []
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('批量删除失败:', error)
      ElMessage.error('批量删除失败')
    }
  }
}

const resetForm = () => {
  editingPOI.value = null
  Object.assign(poiForm, {
    name: '',
    type: '',
    lng: 118.7244,
    lat: 31.9527,
    elevation: null,
    description: '',
    image_url: '',
    facilities: '',
    scenic_area_id: 1
  })
  poiFormRef.value?.resetFields()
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

const getPOITypeColor = (type: string): string => {
  const colors: { [key: string]: string } = {
    entrance: '#4CAF50',
    viewpoint: '#2196F3',
    rest_area: '#FF9800',
    attraction: '#9C27B0',
    exit: '#F44336'
  }
  return colors[type] || '#607D8B'
}

const formatDate = (dateString: string): string => {
  if (!dateString) return '-'
  return new Date(dateString).toLocaleString('zh-CN')
}
</script>

<style scoped>
.poi-management {
  height: 100vh;
}

.admin-layout {
  height: 100%;
}

.admin-sidebar { overflow: hidden; }

.admin-header { padding: 0; }

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 100%;
  padding: 0 20px;
}

.header-content h2 { margin: 0; }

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

.table-card {
  margin-bottom: 20px;
}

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

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

@media (max-width: 768px) {
  .filter-row {
    flex-direction: column;
    align-items: stretch;
  }
  
  .batch-header {
    flex-direction: column;
    gap: 15px;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
}
</style>
