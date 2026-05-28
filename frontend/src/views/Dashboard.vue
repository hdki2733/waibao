<template>
  <div class="dashboard-wrapper">
    <div class="welcome-section">
      <h2 class="greeting">欢迎回到工作台，{{ userStore.userInfo?.real_name || userStore.userInfo?.username }}</h2>
      <p class="subtitle">在这里掌握您的外包订单动向</p>
    </div>

    <el-row :gutter="24" class="stats-row">
      <el-col :span="8" v-for="(stat, index) in stats" :key="index">
        <el-card shadow="hover" class="stat-card" :class="'gradient-' + (index + 1)" @click="navigateTo(stat.route)" style="cursor: pointer;">
          <div class="card-content">
            <div class="card-icon">
              <el-icon :size="40"><component :is="stat.icon" /></el-icon>
            </div>
            <div class="card-text">
              <div class="card-title">{{ stat.title }}</div>
              <div class="card-num">{{ stat.value }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <div class="recent-activity">
      <h3>最近动态</h3>
      <div v-if="activities.length > 0" class="activity-list">
        <div v-for="(activity, idx) in activities" :key="idx" class="activity-item">
          <div class="activity-time">{{ activity.time }}</div>
          <div class="activity-content">
            <strong>{{ activity.user }}</strong> {{ activity.action }} <span class="activity-target">{{ activity.target }}</span>
          </div>
        </div>
      </div>
      <el-empty v-else description="暂无近期动态" :image-size="100"></el-empty>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../store/user'
import { Document, List, Check, Money, Warning } from '@element-plus/icons-vue'
import request from '../utils/request'

const router = useRouter()
const userStore = useUserStore()
const loading = ref(false)

const ordersList = ref([])

const fetchOrders = async () => {
  try {
    loading.value = true
    const res = await request.get('/orders/')
    ordersList.value = res
  } catch (error) {
    console.error(error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchOrders()
})

const stats = computed(() => {
  if (userStore.userInfo?.role === 'technician') {
    return [
      { 
        title: '新订单/待接单', 
        value: ordersList.value.filter(o => o.status === 'pending').length, 
        icon: 'Document', 
        route: '/orders?status=pending' 
      },
      { 
        title: '我接的订单', 
        value: ordersList.value.filter(o => o.status === 'assigned' || o.status === 'in_progress').length, 
        icon: 'List', 
        route: '/orders?status=assigned' 
      },
      { 
        title: '已完成订单', 
        value: ordersList.value.filter(o => o.status === 'completed' || o.status === 'submitted').length, 
        icon: 'Check', 
        route: '/orders?status=completed' 
      }
    ]
  }
  
  return [
    { 
      title: '待分配订单', 
      value: ordersList.value.filter(o => o.status === 'pending').length, 
      icon: 'Warning', 
      route: '/orders?status=pending' 
    },
    { 
      title: '进行中订单', 
      value: ordersList.value.filter(o => o.status === 'assigned' || o.status === 'in_progress').length, 
      icon: 'Document', 
      route: '/orders?status=assigned' 
    },
    { 
      title: '已完成/可结算', 
      value: ordersList.value.filter(o => o.status === 'completed' || o.status === 'submitted').length, 
      icon: 'Check', 
      route: '/orders?status=completed' 
    },
    { 
      title: '今日总交易额', 
      value: ordersList.value.filter(o => o.status === 'completed').reduce((acc, curr) => acc + (curr.final_price || 0), 0), 
      icon: 'Money', 
      route: '/orders' 
    }
  ]
})

const activities = computed(() => {
  // Real activities can be derived from order logs if an endpoint existed,
  // but for now we can dynamically generate recent activities based on the orders list
  const recentOrders = [...ordersList.value].sort((a, b) => b.id - a.id).slice(0, 5)
  if (userStore.userInfo?.role === 'technician') {
    return recentOrders.map(o => {
      if (o.status === 'pending') {
        return { time: '最近', content: `系统发布了新需求：${o.title}`, type: 'primary' }
      } else if (o.status === 'assigned') {
        return { time: '最近', content: `您已成功接单：${o.title}`, type: 'success' }
      }
      return { time: '最近', content: `订单状态更新：${o.title} (${o.status})`, type: 'info' }
    })
  } else {
    return recentOrders.map(o => {
      if (o.status === 'pending') {
        return { time: '最近', content: `新需求等待派发：${o.title}`, type: 'warning' }
      } else if (o.status === 'completed') {
        return { time: '最近', content: `订单已交付，等待打款：${o.title}`, type: 'success' }
      }
      return { time: '最近', content: `订单流转：${o.title} (${o.status})`, type: 'info' }
    })
  }
})

const navigateTo = (route) => {
  if (route) {
    router.push(route)
  }
}
</script>

<style scoped>
.dashboard-wrapper {
  padding: 10px;
}

.welcome-section {
  margin-bottom: 30px;
}

.greeting {
  font-size: 28px;
  font-weight: 600;
  color: #2c3e50;
  margin: 0 0 8px 0;
}

.subtitle {
  color: #7f8c8d;
  font-size: 16px;
  margin: 0;
}

.stats-row {
  margin-bottom: 40px;
}

.stat-card {
  border: none;
  border-radius: 16px;
  color: white;
  transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0,0,0,0.1);
}

.card-content {
  display: flex;
  align-items: center;
  padding: 10px;
}

.card-icon {
  background: rgba(255,255,255,0.2);
  border-radius: 12px;
  padding: 15px;
  margin-right: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.card-title {
  font-size: 14px;
  opacity: 0.9;
  margin-bottom: 5px;
}

.card-num {
  font-size: 32px;
  font-weight: bold;
}

.gradient-1 {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.gradient-2 {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.gradient-3 {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.recent-activity {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.recent-activity h3 {
  margin-top: 0;
  color: #34495e;
  margin-bottom: 20px;
}

.activity-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.activity-item {
  display: flex;
  align-items: center;
  padding-bottom: 15px;
  border-bottom: 1px solid #f0f2f5;
}

.activity-item:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.activity-time {
  min-width: 80px;
  color: #95a5a6;
  font-size: 13px;
}

.activity-content {
  flex: 1;
  color: #2c3e50;
  font-size: 14px;
}

.activity-target {
  color: #3498db;
  font-weight: 500;
}
</style>
