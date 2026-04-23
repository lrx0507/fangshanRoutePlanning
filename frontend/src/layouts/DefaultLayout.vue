<template>
  <div class="app-layout">
    <!-- 全局导航头部 -->
    <header class="app-header">
      <div class="header-content">
        <div class="header-left">
          <div class="logo" @click="$router.push('/')">
            <el-icon size="24" color="#409EFF"><Location /></el-icon>
            <span class="logo-text">方山徒步系统</span>
          </div>
        </div>
        
        <nav class="header-nav">
          <el-menu
            mode="horizontal"
            :default-active="activeMenu"
            class="header-menu"
            @select="handleMenuSelect"
          >
            <el-menu-item index="/">
              <el-icon><House /></el-icon>
              <span>首页</span>
            </el-menu-item>
            <el-menu-item index="/planning">
              <el-icon><MapLocation /></el-icon>
              <span>路径规划</span>
            </el-menu-item>
            <el-menu-item index="/routes">
              <el-icon><Guide /></el-icon>
              <span>特色路线</span>
            </el-menu-item>
            <el-menu-item index="/pois">
              <el-icon><Location /></el-icon>
              <span>兴趣点</span>
            </el-menu-item>
          </el-menu>
        </nav>
        
        <div class="header-right">
          <el-button type="text" @click="$router.push('/login')">
            <el-icon><User /></el-icon>
            登录
          </el-button>
        </div>
      </div>
    </header>

    <!-- 主要内容区域 -->
    <main class="app-main">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { House, MapLocation, Guide, Location, User } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()

const activeMenu = computed(() => route.path)

const handleMenuSelect = (index: string) => {
  router.push(index)
}
</script>

<style scoped>
.app-layout {
  height: 100vh;
  display: flex;
  flex-direction: column;
}

.app-header {
  background: white;
  border-bottom: 1px solid #ebeef5;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  z-index: 1000;
  position: relative;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 20px;
  height: 60px;
}

.header-left {
  display: flex;
  align-items: center;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.logo:hover {
  transform: scale(1.05);
}

.logo-text {
  font-size: 18px;
  font-weight: bold;
  color: #409EFF;
}

.header-nav {
  flex: 1;
  display: flex;
  justify-content: center;
}

.header-menu {
  border: none !important;
  background: transparent !important;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.app-main {
  flex: 1;
  overflow: hidden;
  height: calc(100vh - 60px);
  width: 100vw;
  margin: 0;
  padding: 0;
}

/* 全屏样式 - 移除所有不必要的padding和margin */
:deep(.el-menu-item) {
  border-radius: 8px !important;
  margin: 0 4px !important;
  transition: all 0.3s ease !important;
}

:deep(.el-menu-item:hover) {
  background: rgba(64, 158, 255, 0.1) !important;
}

:deep(.el-menu-item.is-active) {
  background: linear-gradient(135deg, #409EFF 0%, #1890ff 100%) !important;
  color: white !important;
}
</style>
