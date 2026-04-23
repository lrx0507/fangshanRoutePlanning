<template>
  <div class="planning-page">
    <!-- 悬浮迷你导航条 -->
    <div class="float-nav">
      <div class="float-nav-brand" @click="router.push('/')">
        <svg width="20" height="20" viewBox="0 0 32 32"><path d="M16 2L28 26H4L16 2Z" fill="#667eea"/></svg>
        <span>方山徒步</span>
      </div>
      <div class="float-nav-links">
        <span @click="router.push('/')">首页</span>
        <span class="active">路径规划</span>
        <span @click="router.push('/routes')">特色路线</span>
        <span @click="router.push('/pois')">兴趣点</span>
      </div>
      <div class="float-nav-user" v-if="userStore.isLoggedIn" @click="router.push('/profile')">
        <el-avatar :size="28" :style="{ background: 'linear-gradient(135deg,#667eea,#764ba2)', fontSize:'12px' }">
          {{ userStore.user?.nickname?.charAt(0) || 'U' }}
        </el-avatar>
      </div>
      <el-button v-else size="small" @click="router.push('/login')" class="float-login-btn">登录</el-button>
    </div>

    <!-- 全屏地图 -->
    <div class="map-full">
      <MapView />
    </div>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import MapView from '@/components/MapView.vue'

const router = useRouter()
const userStore = useUserStore()
</script>

<style scoped>
.planning-page {
  position: fixed;
  inset: 0;
  width: 100vw;
  height: 100vh;
}

.float-nav {
  position: absolute;
  top: 12px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 500;
  display: flex;
  align-items: center;
  gap: 20px;
  background: rgba(255,255,255,0.92);
  backdrop-filter: blur(20px);
  border: 1px solid rgba(255,255,255,0.8);
  border-radius: 50px;
  padding: 6px 20px;
  box-shadow: 0 8px 32px rgba(0,0,0,0.15);
}

.float-nav-brand {
  display: flex; align-items: center; gap: 6px;
  cursor: pointer; font-weight: 700; font-size: 14px; color: #1a1a2e;
  padding-right: 16px;
  border-right: 1px solid #eee;
}

.float-nav-links {
  display: flex; gap: 4px;
}

.float-nav-links span {
  padding: 6px 14px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 500;
  color: #555;
  cursor: pointer;
  transition: all 0.2s;
}
.float-nav-links span:hover { background: rgba(102,126,234,0.1); color: #667eea; }
.float-nav-links span.active { background: linear-gradient(135deg, #667eea, #764ba2); color: white; }

.float-nav-user { cursor: pointer; margin-left: 8px; padding-left: 16px; border-left: 1px solid #eee; }

.float-login-btn {
  background: linear-gradient(135deg, #667eea, #764ba2) !important;
  color: white !important;
  border: none !important;
  border-radius: 20px !important;
  font-size: 12px !important;
  margin-left: 8px;
  padding-left: 16px;
  border-left: 1px solid #eee;
}

.map-full {
  width: 100%;
  height: 100%;
}
</style>
