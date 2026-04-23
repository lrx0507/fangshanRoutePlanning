<template>
  <div class="pois-page">
    <div class="page-hero">
      <div class="page-hero-inner">
        <h1 class="hero-title">兴趣点</h1>
        <p class="hero-sub">浏览方山景区内的各类兴趣点，包括入口、观景台、休息区等</p>
      </div>
    </div>
    <div class="page-body">

    <el-card class="filter-card">
      <div class="filter-bar">
        <el-input
          v-model="searchText"
          placeholder="搜索POI名称"
          style="width: 300px"
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>

        <el-select
          v-model="selectedType"
          placeholder="选择类型"
          clearable
          style="width: 150px"
          @change="handleTypeFilter"
        >
          <el-option
            v-for="type in poiTypes"
            :key="type.type"
            :label="type.display_name"
            :value="type.type"
          />
        </el-select>

        <el-button @click="resetFilters">重置筛选</el-button>
      </div>
    </el-card>

    <div class="pois-grid">
      <el-card
        v-for="poi in filteredPOIs"
        :key="poi.id"
        class="poi-card"
        :body-style="{ padding: '20px' }"
      >
        <div class="poi-header">
          <div class="poi-title">
            <h3>{{ poi.name }}</h3>
            <el-tag :type="getTypeVariant(poi.type)">
              {{ getTypeName(poi.type) }}
            </el-tag>
          </div>
          <el-rate
            v-model="poi.rating"
            disabled
            show-score
            text-color="#ff9900"
          />
        </div>

        <div class="poi-content">
          <div class="poi-info">
            <div class="info-item">
              <el-icon><MapLocation /></el-icon>
              <span>{{ poi.lat?.toFixed(6) }}, {{ poi.lng?.toFixed(6) }}</span>
            </div>
            <div class="info-item" v-if="poi.elevation">
              <el-icon><Top /></el-icon>
              <span>海拔 {{ poi.elevation.toFixed(1) }}m</span>
            </div>
            <div class="info-item" v-if="poi.distance">
              <el-icon><Odometer /></el-icon>
              <span>距离 {{ poi.distance }}m</span>
            </div>
          </div>

          <p class="poi-description" v-if="poi.description">
            {{ poi.description }}
          </p>

          <div class="poi-facilities" v-if="poi.facilities">
            <h4>设施信息</h4>
            <div class="facilities-tags">
              <el-tag
                v-for="facility in parseFacilities(poi.facilities)"
                :key="facility"
                size="small"
                type="info"
              >
                {{ facility }}
              </el-tag>
            </div>
          </div>
        </div>

        <div class="poi-actions">
          <el-button type="primary" @click="planRouteFromHere(poi)">
            <el-icon><Guide /></el-icon>
            规划路线
          </el-button>
          <el-button @click="viewOnMap(poi)">
            <el-icon><View /></el-icon>
            地图查看
          </el-button>
        </div>
      </el-card>
    </div>

    <div v-if="filteredPOIs.length === 0" class="empty-state">
      <el-empty description="暂无符合条件的POI" />
    </div>

    <!-- 分页 -->
    <div class="pagination-container" v-if="totalPOIs > pageSize">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[12, 24, 48]"
        :total="totalPOIs"
        layout="total, sizes, prev, pager, next, jumper"
      />
    </div>
    </div><!-- /page-body -->
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import {
  Search, MapLocation, Top, Odometer, Guide, View
} from '@element-plus/icons-vue'
import { api } from '@/utils/api'

const router = useRouter()

// 响应式数据
const searchText = ref('')
const selectedType = ref('')
const currentPage = ref(1)
const pageSize = ref(12)
const poisList = ref<any[]>([])
const poiTypes = ref<any[]>([])
const loading = ref(false)

// 计算属性
const filteredPOIs = computed(() => {
  let result = poisList.value

  if (searchText.value) {
    result = result.filter(poi =>
      poi.name.toLowerCase().includes(searchText.value.toLowerCase())
    )
  }

  if (selectedType.value) {
    result = result.filter(poi => poi.type === selectedType.value)
  }

  const start = (currentPage.value - 1) * pageSize.value
  return result.slice(start, start + pageSize.value)
})

const totalPOIs = computed(() => {
  let result = poisList.value

  if (searchText.value) {
    result = result.filter(poi =>
      poi.name.toLowerCase().includes(searchText.value.toLowerCase())
    )
  }

  if (selectedType.value) {
    result = result.filter(poi => poi.type === selectedType.value)
  }

  return result.length
})

onMounted(async () => {
  await loadPOIs()
  await loadPOITypes()
})

const loadPOIs = async () => {
  loading.value = true
  try {
    const params: any = {
      limit: 1000,
      offset: 0
    }
    
    if (selectedType.value) {
      params.poi_type = selectedType.value
    }
    
    if (searchText.value) {
      params.keyword = searchText.value
    }
    
    const response = await api.poi.getList(params)
    if (response.data?.data?.length) {
      poisList.value = response.data.data
      return
    }
    console.log('API无数据，使用示例数据')
    poisList.value = [
      {
        id: 1,
        name: '方山主入口',
        type: 'entrance',
        description: '方山景区主要入口，设有停车场和游客服务中心',
        lng: 118.7244,
        lat: 31.9527,
        elevation: 45,
        is_active: true
      },
      {
        id: 2,
        name: '观景台',
        type: 'viewpoint',
        description: '方山最佳观景点，可俯瞰整个江宁区景色',
        lng: 118.7280,
        lat: 31.9560,
        elevation: 208,
        is_active: true
      },
      {
        id: 3,
        name: '休息亭',
        type: 'rest_area',
        description: '半山腰休息点，提供座椅和遮阳设施',
        lng: 118.7260,
        lat: 31.9545,
        elevation: 120,
        is_active: true
      },
      {
        id: 4,
        name: '定林寺',
        type: 'attraction',
        description: '历史悠久的古寺，方山重要文化景点',
        lng: 118.7220,
        lat: 31.9510,
        elevation: 80,
        is_active: true
      }
    ]
  } finally {
    loading.value = false
  }
}

const loadPOITypes = async () => {
  try {
    const res = await api.poi.getTypes()
    if (res.data?.data?.length) {
      poiTypes.value = res.data.data
      return
    }
    poiTypes.value = [
      { type: 'entrance',  display_name: '入口' },
      { type: 'viewpoint', display_name: '观景点' },
      { type: 'rest_area', display_name: '休息区' },
      { type: 'attraction',display_name: '景点' },
      { type: 'exit',      display_name: '出口' }
    ]
  } catch (error) {
    console.error('POI类型加载失败:', error)
  }
}

const handleSearch = () => {
  currentPage.value = 1
}

const handleTypeFilter = () => {
  currentPage.value = 1
}

const resetFilters = () => {
  searchText.value = ''
  selectedType.value = ''
  currentPage.value = 1
}

const planRouteFromHere = (poi: any) => {
  // 跳转到路径规划页面，并预设终点
  router.push({
    name: 'Planning',
    query: { endPOI: poi.id }
  })
}

const viewOnMap = (poi: any) => {
  // 跳转到地图页面并定位到POI
  router.push({
    name: 'Planning',
    query: { 
      lat: poi.lat,
      lng: poi.lng,
      zoom: 17,
      focusPoiId: poi.id
    }
  })
}

const getTypeName = (type: string) => {
  const names: { [key: string]: string } = {
    entrance: '入口',
    viewpoint: '观景点',
    rest_area: '休息区',
    attraction: '景点',
    exit: '出口'
  }
  return names[type] || type
}

const getTypeVariant = (type: string): 'primary' | 'success' | 'warning' | 'danger' | 'info' | undefined => {
  const variants: Record<string, 'primary' | 'success' | 'warning' | 'danger' | 'info'> = {
    entrance: 'success',
    viewpoint: 'primary',
    rest_area: 'warning',
    attraction: 'danger',
    exit: 'info'
  }
  return variants[type]
}

const parseFacilities = (facilities: string) => {
  try {
    const parsed = JSON.parse(facilities)
    return Array.isArray(parsed) ? parsed : [facilities]
  } catch {
    return [facilities]
  }
}
</script>

<style scoped>
.pois-page {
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

.pois-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.poi-card {
  border: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.poi-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
}

.poi-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 15px;
}

.poi-title {
  flex: 1;
}

.poi-title h3 {
  margin: 0 0 8px 0;
  color: #303133;
  font-size: 1.2rem;
}

.poi-content {
  margin-bottom: 20px;
}

.poi-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 15px;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #606266;
  font-size: 14px;
}

.poi-description {
  color: #606266;
  line-height: 1.6;
  margin-bottom: 15px;
}

.poi-facilities h4 {
  color: #303133;
  margin-bottom: 10px;
  font-size: 14px;
}

.facilities-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.poi-actions {
  display: flex;
  gap: 10px;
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

@media (max-width: 768px) {
  .pois-grid {
    grid-template-columns: 1fr;
  }
  
  .filter-bar {
    flex-direction: column;
    align-items: stretch;
  }
  
  .poi-header {
    flex-direction: column;
    gap: 10px;
  }
  
  .poi-actions {
    flex-direction: column;
  }
}
</style>
