<template>
  <div class="login-wrapper">
    <div class="glass-container">
      <div class="login-box">
        <div class="header">
          <div class="logo-circle">
            <el-icon :size="28" color="#fff"><Promotion /></el-icon>
          </div>
          <h2 class="title">{{ isLogin ? '登录 OutsourceHub' : '加入 OutsourceHub' }}</h2>
          <p class="subtitle">{{ isLogin ? '请选择您的身份' : '创建一个新账户' }}</p>
          
          <div v-if="isLogin" class="role-tabs">
            <div 
              class="role-tab" 
              :class="{ active: loginRole === 'technician' }" 
              @click="loginRole = 'technician'"
            >
              技术人员入口
            </div>
            <div 
              class="role-tab" 
              :class="{ active: loginRole === 'admin' }" 
              @click="loginRole = 'admin'"
            >
              管理员入口
            </div>
          </div>
        </div>

        <el-form :model="form" :rules="rules" ref="formRef" class="modern-form" @keyup.enter="handleSubmit">
          <transition name="fade-slide" mode="out-in">
            <div :key="isLogin ? 'login' : 'register'">
              <el-form-item prop="username">
                <el-input v-model="form.username" placeholder="请输入用户名" :prefix-icon="User" class="modern-input"></el-input>
              </el-form-item>
              
              <el-form-item prop="password">
                <el-input v-model="form.password" type="password" placeholder="请输入密码" :prefix-icon="Lock" show-password class="modern-input"></el-input>
              </el-form-item>

              <!-- Registration extra fields -->
              <template v-if="!isLogin">
                <el-form-item prop="real_name">
                  <el-input v-model="form.real_name" placeholder="请输入真实姓名" :prefix-icon="Postcard" class="modern-input"></el-input>
                </el-form-item>
                
                <el-form-item prop="role">
                  <el-select v-model="form.role" placeholder="请选择您的角色" class="modern-select" style="width: 100%;">
                    <el-option label="技术人员 (接单赚钱)" value="technician"></el-option>
                    <el-option label="平台管理员 (系统管理)" value="admin"></el-option>
                  </el-select>
                </el-form-item>
              </template>
            </div>
          </transition>

          <el-form-item>
            <el-button type="primary" class="submit-btn" :loading="loading" @click="handleSubmit">
              {{ isLogin ? '登 录' : '注 册' }}
            </el-button>
          </el-form-item>
        </el-form>

        <div class="toggle-text">
          <span>{{ isLogin ? '还没有账户？' : '已有账户？' }}</span>
          <a href="#" @click.prevent="toggleMode">{{ isLogin ? '立即注册' : '返回登录' }}</a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'
import { ElMessage } from 'element-plus'
import { User, Lock, Postcard, Promotion } from '@element-plus/icons-vue'
import request from '../utils/request'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref(null)
const loading = ref(false)
const isLogin = ref(true)
const loginRole = ref('technician')

const form = reactive({
  username: '',
  password: '',
  real_name: '',
  role: 'technician'
})

const rules = computed(() => {
  const baseRules = {
    username: [
      { required: true, message: '请输入用户名', trigger: 'blur' },
      { min: 3, message: '用户名长度至少为 3 个字符', trigger: 'blur' }
    ],
    password: [
      { required: true, message: '请输入密码', trigger: 'blur' },
      { min: 6, message: '密码长度至少为 6 个字符', trigger: 'blur' }
    ]
  }
  if (!isLogin.value) {
    baseRules.real_name = [{ required: true, message: '请输入真实姓名', trigger: 'blur' }]
    baseRules.role = [{ required: true, message: '请选择角色', trigger: 'change' }]
  }
  return baseRules
})

const toggleMode = () => {
  isLogin.value = !isLogin.value
  formRef.value?.resetFields()
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        if (isLogin.value) {
          await userStore.login({ username: form.username, password: form.password })
          
          // Verify role matches selected tab
          if (userStore.userInfo?.role !== loginRole.value) {
            userStore.logout()
            ElMessage.error(`登录失败：该账号不是${loginRole.value === 'admin' ? '管理员' : '技术人员'}，请切换正确的入口或账号。`)
            return
          }
          
          ElMessage.success('登录成功')
          router.push('/')
        } else {
          // Register flow
          await request.post('/auth/register', {
            username: form.username,
            password: form.password,
            real_name: form.real_name,
            role: form.role
          })
          ElMessage.success('注册成功，请登录')
          isLogin.value = true
        }
      } catch (error) {
        // Interceptor handles error messages
      } finally {
        loading.value = false
      }
    }
  })
}
</script>

<style scoped>
.login-wrapper {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  background-size: cover;
  position: relative;
  overflow: hidden;
}

/* Add some dynamic background circles */
.login-wrapper::before,
.login-wrapper::after {
  content: '';
  position: absolute;
  width: 400px;
  height: 400px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.1);
  animation: float 10s infinite ease-in-out alternate;
}

.login-wrapper::before {
  top: -100px;
  left: -100px;
}

.login-wrapper::after {
  bottom: -150px;
  right: -50px;
  animation-duration: 15s;
  animation-delay: -5s;
}

@keyframes float {
  0% { transform: translate(0, 0) scale(1); }
  100% { transform: translate(30px, 50px) scale(1.1); }
}

.glass-container {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-radius: 20px;
  box-shadow: 0 15px 35px rgba(0,0,0,0.2);
  border: 1px solid rgba(255, 255, 255, 0.2);
  width: 100%;
  max-width: 420px;
  padding: 40px;
  z-index: 10;
  transition: all 0.3s ease;
}

.header {
  text-align: center;
  margin-bottom: 30px;
}

.logo-circle {
  width: 60px;
  height: 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  margin: 0 auto 15px;
  box-shadow: 0 5px 15px rgba(118, 75, 162, 0.3);
}

.title {
  margin: 0;
  color: #1a1a1a;
  font-size: 24px;
  font-weight: 700;
  font-family: 'Inter', sans-serif;
}

.subtitle {
  color: #666;
  font-size: 14px;
  margin-top: 8px;
  margin-bottom: 20px;
}

.role-tabs {
  display: flex;
  justify-content: center;
  background: #f0f2f5;
  border-radius: 8px;
  padding: 4px;
  margin-bottom: 20px;
}

.role-tab {
  flex: 1;
  padding: 8px 15px;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  color: #666;
  cursor: pointer;
  transition: all 0.3s ease;
}

.role-tab.active {
  background: white;
  color: #667eea;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.modern-form :deep(.el-input__wrapper) {
  border-radius: 10px;
  padding: 5px 15px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.05);
  transition: all 0.3s;
}

.modern-form :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 2px 15px rgba(102, 126, 234, 0.2);
}

.modern-form :deep(.el-input__inner) {
  height: 40px;
}

.submit-btn {
  width: 100%;
  height: 48px;
  border-radius: 10px;
  font-size: 16px;
  font-weight: bold;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
  transition: transform 0.2s, box-shadow 0.2s;
  margin-top: 10px;
}

.submit-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(118, 75, 162, 0.4);
}

.toggle-text {
  text-align: center;
  margin-top: 20px;
  font-size: 14px;
  color: #666;
}

.toggle-text a {
  color: #667eea;
  font-weight: 600;
  text-decoration: none;
  margin-left: 5px;
  transition: color 0.2s;
}

.toggle-text a:hover {
  color: #764ba2;
  text-decoration: underline;
}

/* Animations */
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s ease;
}
.fade-slide-enter-from {
  opacity: 0;
  transform: translateY(-20px);
}
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(20px);
}
</style>
