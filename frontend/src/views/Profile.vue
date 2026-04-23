<template>
  <div class="profile-page">
    <div class="profile-container">

      <!-- 左侧用户卡片 -->
      <aside class="profile-sidebar">
        <div class="avatar-card">
          <div class="avatar-wrap">
            <el-avatar :size="80" :style="{ background: 'linear-gradient(135deg,#667eea,#764ba2)', fontSize: '32px' }">
              {{ displayName.charAt(0) }}
            </el-avatar>
            <div class="avatar-badge" v-if="userStore.isAdmin">管理员</div>
          </div>
          <h3 class="user-display-name">{{ displayName }}</h3>
          <p class="user-username">@{{ userStore.user?.username }}</p>
          <p class="user-email" v-if="userStore.user?.email">
            <el-icon><Message /></el-icon> {{ userStore.user.email }}
          </p>
          <div class="join-date">
            <el-icon><Calendar /></el-icon>
            加入于 {{ joinDate }}
          </div>
        </div>

        <nav class="side-nav">
          <div
            v-for="item in navItems"
            :key="item.key"
            class="side-nav-item"
            :class="{ active: activeTab === item.key }"
            @click="activeTab = item.key"
          >
            <el-icon><component :is="item.icon" /></el-icon>
            {{ item.label }}
          </div>
        </nav>
      </aside>

      <!-- 右侧内容区 -->
      <main class="profile-main">

        <!-- 基本信息 -->
        <section v-if="activeTab === 'info'" class="tab-section">
          <div class="section-head">
            <h2>基本信息</h2>
            <el-button v-if="!editMode" @click="editMode = true" type="primary" plain>
              <el-icon><Edit /></el-icon> 编辑
            </el-button>
          </div>
          <el-form :model="profileForm" label-width="90px" class="profile-form">
            <el-form-item label="用户名">
              <el-input v-model="profileForm.username" disabled />
            </el-form-item>
            <el-form-item label="昵称">
              <el-input v-model="profileForm.nickname" :disabled="!editMode" placeholder="设置昵称" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="profileForm.email" :disabled="!editMode" placeholder="绑定邮箱" />
            </el-form-item>
            <el-form-item v-if="editMode">
              <el-button type="primary" @click="saveProfile" :loading="saving">保存修改</el-button>
              <el-button @click="cancelEdit">取消</el-button>
            </el-form-item>
          </el-form>
        </section>

        <!-- 修改密码 -->
        <section v-if="activeTab === 'password'" class="tab-section">
          <div class="section-head"><h2>修改密码</h2></div>
          <el-form :model="pwdForm" :rules="pwdRules" ref="pwdFormRef" label-width="110px" class="profile-form">
            <el-form-item label="当前密码" prop="old_password">
              <el-input v-model="pwdForm.old_password" type="password" show-password placeholder="输入当前密码" />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input v-model="pwdForm.new_password" type="password" show-password placeholder="至少6位" />
            </el-form-item>
            <el-form-item label="确认新密码" prop="confirm">
              <el-input v-model="pwdForm.confirm" type="password" show-password placeholder="再次输入新密码" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="changePassword" :loading="changingPwd">确认修改</el-button>
            </el-form-item>
          </el-form>
        </section>

        <!-- 我的轨迹 -->
        <section v-if="activeTab === 'tracks'" class="tab-section">
          <div class="section-head">
            <h2>我的规划轨迹</h2>
            <el-button type="primary" @click="$router.push('/planning')">
              <el-icon><Plus /></el-icon> 新建规划
            </el-button>
          </div>
          <div v-if="tracks.length === 0" class="empty-state">
            <el-empty description="暂无规划轨迹，前往路径规划页面开始您的第一次规划">
              <el-button type="primary" @click="$router.push('/planning')">去规划</el-button>
            </el-empty>
          </div>
          <div v-else class="tracks-grid">
            <div class="track-card" v-for="t in tracks" :key="t.id">
              <div class="track-header">
                <div class="track-strategy" :class="t.strategy">
                  {{ t.strategy === 'shortest' ? '最短距离' : '坡度最缓' }}
                </div>
                <span class="track-date">{{ formatDate(t.created_at) }}</span>
              </div>
              <div class="track-info">
                <div class="track-point">
                  <span class="point-label start">起</span>
                  <span>{{ t.start_name || `${t.start_lng?.toFixed(4)}, ${t.start_lat?.toFixed(4)}` }}</span>
                </div>
                <el-icon class="arrow-down"><ArrowDown /></el-icon>
                <div class="track-point">
                  <span class="point-label end">终</span>
                  <span>{{ t.end_name || `${t.end_lng?.toFixed(4)}, ${t.end_lat?.toFixed(4)}` }}</span>
                </div>
              </div>
              <div class="track-meta">
                <span v-if="t.distance"><el-icon><Odometer /></el-icon> {{ (t.distance/1000).toFixed(1) }} km</span>
                <span v-if="t.duration"><el-icon><Timer /></el-icon> {{ t.duration }} 分钟</span>
              </div>
            </div>
          </div>
        </section>

      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { apiClient } from '@/utils/api'
import { ElMessage } from 'element-plus'
import {
  Edit, Message, Calendar, User, Lock, MapLocation, Plus,
  ArrowDown, Odometer, Timer
} from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref('info')
const editMode = ref(false)
const saving = ref(false)
const changingPwd = ref(false)
const pwdFormRef = ref()
const tracks = ref<any[]>([])

const navItems = [
  { key: 'info', label: '基本信息', icon: 'User' },
  { key: 'password', label: '修改密码', icon: 'Lock' },
  { key: 'tracks', label: '我的轨迹', icon: 'MapLocation' },
]

const profileForm = reactive({
  username: userStore.user?.username || '',
  nickname: userStore.user?.nickname || '',
  email: userStore.user?.email || '',
})

const pwdForm = reactive({ old_password: '', new_password: '', confirm: '' })

const pwdRules = {
  old_password: [{ required: true, message: '请输入当前密码', trigger: 'blur' }],
  new_password: [{ required: true, min: 6, message: '新密码至少6位', trigger: 'blur' }],
  confirm: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    {
      validator: (_: any, value: string, cb: any) => {
        value !== pwdForm.new_password ? cb(new Error('两次密码不一致')) : cb()
      },
      trigger: 'blur'
    }
  ]
}

const displayName = computed(() => userStore.user?.nickname || userStore.user?.username || 'User')
const joinDate = computed(() => {
  const d = userStore.user?.created_at
  return d ? new Date(d).toLocaleDateString('zh-CN', { year: 'numeric', month: 'long' }) : '未知'
})

const saveProfile = async () => {
  saving.value = true
  try {
    await apiClient.put('/auth/profile', {
      nickname: profileForm.nickname,
      email: profileForm.email,
    })
    await userStore.getCurrentUser()
    editMode.value = false
    ElMessage.success('保存成功')
  } catch {
    ElMessage.error('保存失败，请重试')
  } finally {
    saving.value = false
  }
}

const cancelEdit = () => {
  profileForm.nickname = userStore.user?.nickname || ''
  profileForm.email = userStore.user?.email || ''
  editMode.value = false
}

const changePassword = async () => {
  await pwdFormRef.value?.validate()
  changingPwd.value = true
  try {
    await apiClient.post('/auth/change-password', {
      old_password: pwdForm.old_password,
      new_password: pwdForm.new_password,
    })
    ElMessage.success('密码修改成功')
    Object.assign(pwdForm, { old_password: '', new_password: '', confirm: '' })
  } catch {
    ElMessage.error('密码修改失败，请检查当前密码是否正确')
  } finally {
    changingPwd.value = false
  }
}

const formatDate = (d: string) => d ? new Date(d).toLocaleDateString('zh-CN') : ''

onMounted(async () => {
  if (!userStore.isLoggedIn) {
    router.push('/login')
    return
  }
  profileForm.username = userStore.user?.username || ''
  profileForm.nickname = userStore.user?.nickname || ''
  profileForm.email = userStore.user?.email || ''
  try {
    const res = await apiClient.get('/auth/tracks')
    tracks.value = res.data?.data || []
  } catch {
    tracks.value = []
  }
})
</script>

<style scoped>
.profile-page {
  min-height: calc(100vh - 64px);
  background: #f5f6fa;
  padding: 32px 24px;
}

.profile-container {
  max-width: 1100px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 260px 1fr;
  gap: 24px;
  align-items: start;
}

/* Sidebar */
.avatar-card {
  background: white;
  border-radius: 20px;
  padding: 32px 24px;
  text-align: center;
  box-shadow: 0 4px 20px rgba(0,0,0,0.06);
  margin-bottom: 16px;
}

.avatar-wrap { position: relative; display: inline-block; margin-bottom: 16px; }
.avatar-badge {
  position: absolute; bottom: -4px; right: -4px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white; font-size: 10px;
  padding: 2px 6px; border-radius: 10px;
}

.user-display-name { font-size: 18px; font-weight: 700; color: #1a1a2e; margin-bottom: 4px; }
.user-username { color: #888; font-size: 13px; margin-bottom: 8px; }
.user-email { color: #555; font-size: 13px; display: flex; align-items: center; justify-content: center; gap: 4px; margin-bottom: 8px; }
.join-date { color: #aaa; font-size: 12px; display: flex; align-items: center; justify-content: center; gap: 4px; }

.side-nav {
  background: white;
  border-radius: 20px;
  padding: 12px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.06);
}

.side-nav-item {
  display: flex; align-items: center; gap: 10px;
  padding: 12px 16px;
  border-radius: 12px;
  cursor: pointer;
  color: #555;
  font-size: 14px;
  font-weight: 500;
  transition: all 0.2s ease;
}
.side-nav-item:hover { background: rgba(102,126,234,0.08); color: #667eea; }
.side-nav-item.active { background: linear-gradient(135deg, #667eea, #764ba2); color: white; }

/* Main content */
.profile-main {
  background: white;
  border-radius: 20px;
  padding: 32px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.06);
  min-height: 400px;
}

.section-head {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 28px;
  padding-bottom: 16px;
  border-bottom: 2px solid #f0f0f0;
}
.section-head h2 { font-size: 20px; font-weight: 700; color: #1a1a2e; }

.profile-form { max-width: 500px; }
:deep(.el-input__wrapper) { border-radius: 10px !important; }

/* Tracks */
.tracks-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
.track-card {
  border: 1px solid #f0f0f0;
  border-radius: 16px;
  padding: 20px;
  transition: all 0.2s ease;
}
.track-card:hover { box-shadow: 0 8px 24px rgba(0,0,0,0.08); border-color: #667eea; }
.track-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.track-strategy {
  padding: 3px 10px; border-radius: 20px; font-size: 12px; font-weight: 600;
}
.track-strategy.shortest { background: rgba(34,197,94,0.15); color: #15803d; }
.track-strategy.gentlest { background: rgba(102,126,234,0.15); color: #4338ca; }
.track-date { font-size: 12px; color: #aaa; }
.track-info { margin-bottom: 12px; }
.track-point { display: flex; align-items: center; gap: 8px; font-size: 13px; color: #333; padding: 4px 0; }
.point-label {
  width: 20px; height: 20px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 11px; font-weight: 700; color: white; flex-shrink: 0;
}
.point-label.start { background: #667eea; }
.point-label.end { background: #764ba2; }
.arrow-down { color: #ccc; margin-left: 6px; }
.track-meta { display: flex; gap: 16px; font-size: 12px; color: #888; }
.track-meta span { display: flex; align-items: center; gap: 4px; }

.empty-state { padding: 60px 0; }

@media (max-width: 768px) {
  .profile-container { grid-template-columns: 1fr; }
  .profile-sidebar { display: flex; gap: 16px; flex-wrap: wrap; }
  .avatar-card { flex: 1; min-width: 220px; }
  .side-nav { flex: 1; min-width: 220px; display: flex; flex-wrap: wrap; gap: 4px; padding: 8px; }
  .side-nav-item { padding: 8px 12px; }
}
</style>
