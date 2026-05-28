<template>
  <el-container class="layout-container">
    <el-header class="header">
      <div class="logo">OutsourceHub 管理平台</div>
      <div class="user-info">
        <span v-if="userStore.userInfo">欢迎, {{ userStore.userInfo.real_name || userStore.userInfo.username }} ({{ roleText }})</span>
        <el-button type="danger" size="small" @click="handleLogout" style="margin-left: 15px;">退出登录</el-button>
      </div>
    </el-header>
    <el-container>
      <el-aside width="200px" class="aside">
        <el-menu
          :default-active="$route.path"
          router
          class="el-menu-vertical"
        >
          <el-menu-item index="/dashboard">
            <el-icon><Menu /></el-icon>
            <span>工作台</span>
          </el-menu-item>
          <el-menu-item index="/orders">
            <el-icon><Document /></el-icon>
            <span>外包订单管理</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-main class="main">
        <router-view></router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'
import { Menu, Document } from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const roleText = computed(() => {
  const role = userStore.userInfo?.role
  if (role === 'admin') return '管理员'
  if (role === 'client') return '客户'
  if (role === 'technician') return '技术人员'
  return ''
})

const handleLogout = () => {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
}
.header {
  background-color: #333;
  color: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
}
.logo {
  font-size: 20px;
  font-weight: bold;
}
.aside {
  background-color: #f5f7fa;
  border-right: solid 1px #e6e6e6;
}
.el-menu-vertical {
  border-right: none;
}
.main {
  background-color: #fff;
  padding: 20px;
}
</style>
