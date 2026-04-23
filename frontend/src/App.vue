<template>
  <div id="app">
    <!-- 地图/管理页全屏，其他页带全局导航 -->
    <template v-if="showNav">
      <GlobalNav />
      <main class="page-content">
        <router-view />
      </main>
    </template>
    <template v-else>
      <router-view />
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useUserStore } from './stores/user'
import GlobalNav from './components/GlobalNav.vue'

const route = useRoute()
const userStore = useUserStore()

const isMapPage = computed(() => route.path === '/planning')
const isAdminPage = computed(() => route.path.startsWith('/admin'))
const showNav = computed(() => !isMapPage.value && !isAdminPage.value)

onMounted(() => {
  userStore.initializeAuth()
})
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

html, body {
  height: 100%;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background: #f5f6fa;
  color: #1a1a2e;
  -webkit-font-smoothing: antialiased;
}

#app {
  min-height: 100vh;
}

.page-content {
  padding-top: 64px;
  min-height: calc(100vh - 64px);
}
</style>
