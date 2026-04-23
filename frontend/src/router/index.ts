import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/SimpleHome.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/planning',
    name: 'Planning',
    component: () => import('@/views/PlanningFixed.vue'),
    meta: { title: '路径规划' }
  },
  {
    path: '/routes',
    name: 'Routes',
    component: () => import('@/views/Routes.vue'),
    meta: { title: '特色路线' }
  },
  {
    path: '/pois',
    name: 'POIs',
    component: () => import('@/views/POIs.vue'),
    meta: { title: 'POI管理' }
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', guest: true }
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('@/views/Profile.vue'),
    meta: { title: '个人中心', requiresAuth: true }
  },
  {
    path: '/admin',
    name: 'Admin',
    component: () => import('@/views/admin/Dashboard.vue'),
    meta: { title: '管理后台', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/pois',
    name: 'AdminPOIs',
    component: () => import('@/views/admin/POIManagement.vue'),
    meta: { title: 'POI管理', requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/admin/tracks',
    name: 'AdminTracks',
    component: () => import('@/views/admin/TrackManagement.vue'),
    meta: { title: '轨迹管理', requiresAuth: true, requiresAdmin: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 南京方山徒步系统` : '南京方山徒步系统'
  
  // 检查认证
  if (to.meta.requiresAuth && !userStore.isAuthenticated) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }
  
  // 检查管理员权限
  if (to.meta.requiresAdmin) {
    if (!userStore.isAuthenticated || !userStore.isAdmin) {
      next({ name: 'Home' })
      return
    }
  }
  
  // 已登录用户访问登录页，重定向到首页
  if (to.meta.guest && userStore.isAuthenticated) {
    next({ name: 'Home' })
    return
  }
  
  next()
})

export default router
