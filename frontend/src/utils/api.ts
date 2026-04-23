import axios from 'axios'
import { ElMessage } from 'element-plus'

// 创建API客户端实例
export const apiClient = axios.create({
  baseURL: '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 防抖：同类错误 3 秒内只弹一次
let _lastNetworkErrTime = 0
let _lastServerErrMsg = ''
let _lastServerErrTime = 0
const showNetworkError = () => {
  const now = Date.now()
  if (now - _lastNetworkErrTime < 3000) return
  _lastNetworkErrTime = now
  ElMessage({ type: 'warning', message: '后端服务未连接，部分功能使用本地数据', duration: 3000, showClose: true })
}
const showServerError = (msg: string) => {
  const now = Date.now()
  if (msg === _lastServerErrMsg && now - _lastServerErrTime < 3000) return
  _lastServerErrMsg = msg; _lastServerErrTime = now
  ElMessage.error(msg)
}

// 请求拦截器 - 添加认证token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器 - 处理错误
apiClient.interceptors.response.use(
  (response) => {
    return response
  },
  (error) => {
    if (error.response) {
      const { status, data } = error.response
      
      switch (status) {
        case 401:
          showServerError('认证失败，请重新登录')
          localStorage.removeItem('access_token')
          window.location.href = '/login'
          break
        case 403:
          showServerError('权限不足')
          break
        case 404:
          // 404 由各业务组件自行处理，不全局弹出
          break
        case 500:
          showServerError(data?.detail || '服务器内部错误')
          break
        default:
          showServerError(data?.detail || '请求失败')
      }
    } else if (error.request) {
      showNetworkError()
    } else {
      showServerError('请求配置错误')
    }
    
    return Promise.reject(error)
  }
)

// API接口封装
export const api = {
  // 路径规划相关
  planning: {
    planPath: (data: any) => apiClient.post('/planning/plan-path', data),
    nearestPOIs: (data: any) => apiClient.post('/planning/nearest-pois', data),
    exportGPX: (data: any) => apiClient.post('/planning/export-gpx', data, {
      responseType: 'blob'
    }),
    elevationProfile: (data: any) => apiClient.post('/planning/elevation-profile', data),
    slopeColors: () => apiClient.get('/planning/slope-colors')
  },

  // POI相关
  poi: {
    getList: (params?: any) => apiClient.get('/pois', { params }),
    getTypes: () => apiClient.get('/pois/types'),
    getDetail: (id: number) => apiClient.get(`/pois/${id}`),
    getNearby: (lng: number, lat: number, params?: any) => 
      apiClient.get(`/pois/nearby/${lng}/${lat}`, { params })
  },

  // 路线相关
  routes: {
    getFeatured: (params?: any) => apiClient.get('/routes/featured', { params }),
    getDetail: (id: number) => apiClient.get(`/routes/${id}`),
    exportGPX: (id: number) => apiClient.get(`/routes/${id}/export-gpx`, {
      responseType: 'blob'
    })
  },

  // 认证相关
  auth: {
    login: (data: FormData) => apiClient.post('/auth/login', data),
    register: (data: any) => apiClient.post('/auth/register', data),
    getCurrentUser: () => apiClient.get('/auth/me'),
    logout: () => apiClient.post('/auth/logout')
  },

  // 管理员相关
  admin: {
    getDashboard: () => apiClient.get('/admin/dashboard'),
    createPOI: (data: any) => apiClient.post('/admin/pois', data),
    updatePOI: (id: number, data: any) => apiClient.put(`/admin/pois/${id}`, data),
    deletePOI: (id: number) => apiClient.delete(`/admin/pois/${id}`),
    getTracks: (params?: any) => apiClient.get('/admin/tracks', { params }),
    getSystemInfo: () => apiClient.get('/admin/system-info')
  }
}
