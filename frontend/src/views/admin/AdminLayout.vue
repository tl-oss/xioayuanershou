<template>
  <div class="admin-layout">
    <aside class="admin-sidebar">
      <div class="admin-logo">
        <el-icon><Setting /></el-icon>
        <span>管理后台</span>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="admin-menu"
        router
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409eff"
      >
        <el-menu-item index="/admin/dashboard">
          <el-icon><DataAnalysis /></el-icon>
          <span>数据概览</span>
        </el-menu-item>
        <el-menu-item index="/admin/users">
          <el-icon><User /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/products">
          <el-icon><Goods /></el-icon>
          <span>商品管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/categories">
          <el-icon><Menu /></el-icon>
          <span>分类管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/messages">
          <el-icon><Message /></el-icon>
          <span>消息管理</span>
        </el-menu-item>
      </el-menu>
    </aside>
    
    <div class="admin-main">
      <header class="admin-header">
        <div class="header-left">
          <el-button @click="$router.push('/')" text>
            <el-icon><Back /></el-icon>
            返回首页
          </el-button>
        </div>
        <div class="header-right">
          <span class="admin-welcome">欢迎，{{ user?.username }}</span>
          <el-button type="danger" size="small" @click="handleLogout">退出</el-button>
        </div>
      </header>
      
      <main class="admin-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../../api'

const route = useRoute()
const router = useRouter()
const user = ref(null)

const activeMenu = computed(() => route.path)

const fetchUser = async () => {
  try {
    const res = await api.auth.current()
    if (res.success) {
      user.value = res.user
      if (res.user.role !== 'admin') {
        ElMessage.error('无权限访问')
        router.push('/')
      }
    } else {
      router.push('/login')
    }
  } catch (e) {
    router.push('/login')
  }
}

const handleLogout = async () => {
  await api.auth.logout()
  ElMessage.success('已退出登录')
  router.push('/login')
}

onMounted(() => {
  fetchUser()
})
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
}

.admin-sidebar {
  width: 220px;
  background: #304156;
  flex-shrink: 0;
}

.admin-logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: white;
  font-size: 18px;
  font-weight: bold;
  border-bottom: 1px solid #1f2d3d;
}

.admin-menu {
  border-right: none;
}

.admin-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #f0f2f5;
}

.admin-header {
  height: 60px;
  background: white;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08);
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.admin-welcome {
  color: #666;
}

.admin-content {
  flex: 1;
  padding: 24px;
  overflow-y: auto;
}
</style>
