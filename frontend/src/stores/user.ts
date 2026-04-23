import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { apiClient } from '@/utils/api'

interface User {
  id: number
  username: string
  nickname?: string
  email?: string
  user_type: 'user' | 'admin'
  is_active: boolean
  created_at: string
}

export const useUserStore = defineStore('user', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(null)
  const isAuthenticated = ref(false)

  const initializeAuth = () => {
    const savedToken = localStorage.getItem('access_token')
    if (savedToken) {
      token.value = savedToken
      isAuthenticated.value = true
      // 获取用户信息
      getCurrentUser()
    }
  }

  const login = async (username: string, password: string) => {
    try {
      const formData = new FormData()
      formData.append('username', username)
      formData.append('password', password)

      const response = await apiClient.post('/auth/login', formData, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded'
        }
      })

      const { access_token, user_type, username: userName } = response.data
      
      token.value = access_token
      isAuthenticated.value = true
      
      localStorage.setItem('access_token', access_token)
      
      // 获取完整用户信息
      await getCurrentUser()
      
      return { success: true, user_type }
    } catch (error: any) {
      console.error('登录失败:', error)
      return { 
        success: false, 
        message: error.response?.data?.detail || '登录失败' 
      }
    }
  }

  const logout = () => {
    user.value = null
    token.value = null
    isAuthenticated.value = false
    localStorage.removeItem('access_token')
  }

  const getCurrentUser = async () => {
    try {
      const response = await apiClient.get('/auth/me')
      user.value = response.data
      return response.data
    } catch (error) {
      console.error('获取用户信息失败:', error)
      logout()
      return null
    }
  }

  const register = async (userData: {
    username: string
    password: string
    email?: string
    nickname?: string
  }) => {
    try {
      const response = await apiClient.post('/auth/register', userData)
      return { success: true, data: response.data }
    } catch (error: any) {
      console.error('注册失败:', error)
      return { 
        success: false, 
        message: error.response?.data?.detail || '注册失败' 
      }
    }
  }

  const isLoggedIn = computed(() => isAuthenticated.value)
  const isAdmin = computed(() => user.value?.user_type === 'admin')

  return {
    user,
    token, 
    isAuthenticated,
    isLoggedIn,
    isAdmin,
    initializeAuth,
    login,
    logout,
    getCurrentUser,
    register
  }
})
