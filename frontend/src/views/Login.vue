<template>
  <div class="login-page">
    <!-- 左侧视觉区 -->
    <div class="login-visual">
      <div class="visual-bg">
        <div class="vis-circle v1"></div>
        <div class="vis-circle v2"></div>
        <div class="vis-circle v3"></div>
      </div>
      <div class="visual-content">
        <div class="vis-logo">
          <svg width="48" height="48" viewBox="0 0 32 32">
            <path d="M16 2L28 26H4L16 2Z" fill="white"/>
            <path d="M10 26L16 14L22 26" fill="rgba(255,255,255,0.3)"/>
          </svg>
        </div>
        <h2>方山徒步</h2>
        <h3>路径规划系统</h3>
        <p>基于 WebGIS 技术，为您提供智能化徒步路径规划、<br/>坡度可视化和 GPX 轨迹导出功能</p>
        <div class="vis-features">
          <div class="vis-feat" v-for="f in visFeat" :key="f">
            <span class="vis-dot"></span>{{ f }}
          </div>
        </div>
      </div>
    </div>

    <!-- 右侧表单区 -->
    <div class="login-form-side">
      <div class="form-wrap">
        <!-- Tab 切换 -->
        <div class="form-tabs">
          <button :class="{ active: activeTab === 'login' }" @click="activeTab = 'login'">登录</button>
          <button :class="{ active: activeTab === 'register' }" @click="activeTab = 'register'">注册</button>
        </div>

        <!-- 登录表单 -->
        <div v-if="activeTab === 'login'">
          <p class="form-hint">欢迎回来，登录您的账户</p>
          <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules">
            <el-form-item prop="username">
              <el-input v-model="loginForm.username" placeholder="输入用户名" size="large" prefix-icon="User" />
            </el-form-item>
            <el-form-item prop="password">
              <el-input v-model="loginForm.password" type="password" placeholder="输入密码" size="large" prefix-icon="Lock" show-password @keyup.enter="handleLogin" />
            </el-form-item>
            <el-button type="primary" size="large" class="submit-btn" :loading="loginLoading" @click="handleLogin">
              登录
            </el-button>
          </el-form>
          <div class="back-home" @click="router.push('/')"><el-icon><ArrowLeft /></el-icon> 返回首页</div>
        </div>

        <!-- 注册表单 -->
        <div v-else>
          <p class="form-hint">创建新账户，开始徒步之旅</p>
          <el-form ref="registerFormRef" :model="registerForm" :rules="registerRules">
            <el-form-item prop="username">
              <el-input v-model="registerForm.username" placeholder="用户名（至少 3 位）" size="large" prefix-icon="User" />
            </el-form-item>
            <el-form-item prop="password">
              <el-input v-model="registerForm.password" type="password" placeholder="密码（至少 6 位）" size="large" prefix-icon="Lock" show-password />
            </el-form-item>
            <el-form-item prop="confirmPassword">
              <el-input v-model="registerForm.confirmPassword" type="password" placeholder="确认密码" size="large" prefix-icon="Lock" show-password />
            </el-form-item>
            <el-form-item prop="email">
              <el-input v-model="registerForm.email" placeholder="邮筱（可选）" size="large" prefix-icon="Message" />
            </el-form-item>
            <el-form-item prop="nickname">
              <el-input v-model="registerForm.nickname" placeholder="昵称（可选）" size="large" prefix-icon="Suitcase" />
            </el-form-item>
            <el-button type="primary" size="large" class="submit-btn" :loading="registerLoading" @click="handleRegister">
              创建账户
            </el-button>
          </el-form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'

const router = useRouter()
const userStore = useUserStore()

const activeTab = ref('login')
const loginFormRef = ref()
const registerFormRef = ref()
const loginLoading = ref(false)
const registerLoading = ref(false)

const visFeat = [
  '最短距离路径规划',
  '坡度最平缓策略',
  '高程剖面图可视化',
  'GPX 轨迹一键导出',
  '25+ 兴趣点覆盖',
]

const loginForm = reactive({
  username: '',
  password: ''
})

const registerForm = reactive({
  username: '',
  password: '',
  confirmPassword: '',
  email: '',
  nickname: ''
})

const validateConfirmPassword = (rule: any, value: string, callback: Function) => {
  if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在3到20个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 50, message: '密码长度在6到50个字符', trigger: 'blur' }
  ]
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 20, message: '用户名长度在3到20个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 50, message: '密码长度在6到50个字符', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ],
  email: [
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return

  try {
    await loginFormRef.value.validate()
  } catch (error) {
    return
  }

  loginLoading.value = true

  try {
    const result = await userStore.login(loginForm.username, loginForm.password)
    
    if (result.success) {
      ElMessage.success('登录成功')
      
      // 获取重定向路径
      const redirect = router.currentRoute.value.query.redirect as string
      router.push(redirect || '/')
    } else {
      ElMessage.error(result.message || '登录失败')
    }
  } catch (error: any) {
    console.error('登录错误:', error)
    ElMessage.error('登录失败，请检查网络连接')
  } finally {
    loginLoading.value = false
  }
}

const handleRegister = async () => {
  if (!registerFormRef.value) return

  try {
    await registerFormRef.value.validate()
  } catch (error) {
    return
  }

  registerLoading.value = true

  try {
    const result = await userStore.register({
      username: registerForm.username,
      password: registerForm.password,
      email: registerForm.email || undefined,
      nickname: registerForm.nickname || undefined
    })

    if (result.success) {
      ElMessage.success('注册成功，请登录')
      loginForm.username = registerForm.username
      activeTab.value = 'login'
      
      Object.assign(registerForm, {
        username: '',
        password: '',
        confirmPassword: '',
        email: '',
        nickname: ''
      })
    } else {
      ElMessage.error(result.message || '注册失败')
    }
  } catch (error: any) {
    console.error('注册错误:', error)
    ElMessage.error('注册失败，请检查网络连接')
  } finally {
    registerLoading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
}

/* Left visual panel */
.login-visual {
  flex: 1;
  position: relative;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  padding: 60px 40px;
}

.visual-bg { position: absolute; inset: 0; }
.vis-circle {
  position: absolute;
  border-radius: 50%;
  opacity: 0.12;
}
.v1 { width: 500px; height: 500px; background: #667eea; top: -150px; right: -100px; animation: spin1 10s ease-in-out infinite; }
.v2 { width: 350px; height: 350px; background: #764ba2; bottom: -100px; left: -50px; animation: spin1 14s ease-in-out infinite reverse; }
.v3 { width: 250px; height: 250px; background: #f59e0b; top: 40%; left: 30%; animation: spin1 8s ease-in-out infinite; }
@keyframes spin1 { 0%,100% { transform: scale(1) rotate(0deg); } 50% { transform: scale(1.1) rotate(10deg); } }

.visual-content { position: relative; z-index: 1; color: white; max-width: 440px; }

.vis-logo {
  width: 72px; height: 72px;
  background: rgba(255,255,255,0.1);
  border-radius: 20px;
  display: flex; align-items: center; justify-content: center;
  margin-bottom: 24px;
  border: 1px solid rgba(255,255,255,0.15);
}

.visual-content h2 { font-size: 2.8rem; font-weight: 800; margin: 0 0 6px; }
.visual-content h3 {
  font-size: 1.4rem; font-weight: 400; margin: 0 0 20px;
  background: linear-gradient(90deg, #a5b4fc, #fcd34d);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.visual-content p { color: rgba(255,255,255,0.7); line-height: 1.7; margin-bottom: 32px; font-size: 15px; }

.vis-features { display: flex; flex-direction: column; gap: 12px; }
.vis-feat { display: flex; align-items: center; gap: 10px; color: rgba(255,255,255,0.85); font-size: 14px; }
.vis-dot { width: 8px; height: 8px; border-radius: 50%; background: linear-gradient(135deg, #667eea, #f59e0b); flex-shrink: 0; }

/* Right form panel */
.login-form-side {
  width: 480px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  padding: 40px;
}

.form-wrap { width: 100%; max-width: 360px; }

.form-tabs {
  display: flex;
  background: #f5f6fa;
  border-radius: 14px;
  padding: 4px;
  margin-bottom: 32px;
}
.form-tabs button {
  flex: 1;
  border: none;
  background: transparent;
  padding: 10px;
  border-radius: 10px;
  font-size: 15px;
  font-weight: 600;
  color: #888;
  cursor: pointer;
  transition: all 0.2s;
}
.form-tabs button.active {
  background: white;
  color: #667eea;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.form-hint { color: #999; font-size: 14px; margin-bottom: 24px; }

:deep(.el-input__wrapper) { border-radius: 12px !important; }
:deep(.el-form-item) { margin-bottom: 16px; }

.submit-btn {
  width: 100% !important;
  background: linear-gradient(135deg, #667eea, #764ba2) !important;
  border: none !important;
  border-radius: 12px !important;
  font-size: 15px !important;
  font-weight: 600 !important;
  height: 46px !important;
  margin-top: 8px;
  box-shadow: 0 6px 20px rgba(102,126,234,0.35) !important;
  transition: all 0.3s ease !important;
}
.submit-btn:hover { transform: translateY(-1px) !important; box-shadow: 0 10px 28px rgba(102,126,234,0.45) !important; }

.back-home {
  display: flex; align-items: center; gap: 4px;
  margin-top: 20px;
  color: #aaa; font-size: 13px;
  cursor: pointer; justify-content: center;
  transition: color 0.2s;
}
.back-home:hover { color: #667eea; }

@media (max-width: 820px) {
  .login-visual { display: none; }
  .login-form-side { width: 100%; }
}
</style>
