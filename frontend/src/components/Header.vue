<template>
  <header class="header">
    <div class="container">
      <div class="header-content">
        <div class="logo" @click="$router.push('/')">
          <span class="logo-icon">🛒</span>
          <span class="logo-text">校园跳蚤市场</span>
        </div>
        
        <div class="search-bar">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索商品..."
            @keyup.enter="handleSearch"
          >
            <template #append>
              <el-button @click="handleSearch">
                <el-icon><Search /></el-icon>
              </el-button>
            </template>
          </el-input>
        </div>

        <div class="nav-menu">
          <el-button @click="$router.push('/')" :type="$route.path === '/' ? 'primary' : 'text'">首页</el-button>
          <el-button @click="$router.push('/products')" :type="$route.path === '/products' ? 'primary' : 'text'">商品</el-button>
          <template v-if="user">
            <el-button type="success" @click="$router.push('/publish')">
              <el-icon><Plus /></el-icon> 发布
            </el-button>
            <el-dropdown @command="handleCommand">
              <el-button>
                <el-icon><User /></el-icon> {{ user.username }}
                <el-icon><ArrowDown /></el-icon>
              </el-button>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                  <el-dropdown-item command="orders">我的订单</el-dropdown-item>
                  <el-dropdown-item command="favorites">我的收藏</el-dropdown-item>
                  <el-dropdown-item command="messages">消息中心</el-dropdown-item>
                  <el-dropdown-item command="admin" v-if="user.role === 'admin'">管理后台</el-dropdown-item>
                  <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <el-button @click="$router.push('/login')">登录</el-button>
            <el-button type="primary" @click="$router.push('/register')">注册</el-button>
          </template>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../api'

const router = useRouter()
const route = useRoute()
const user = ref(null)
const searchKeyword = ref('')

const fetchCurrentUser = async () => {
  try {
    const res = await api.auth.current()
    if (res.success) {
      user.value = res.user
    }
  } catch (e) {}
}

const handleSearch = () => {
  if (searchKeyword.value.trim()) {
    router.push(`/products?keyword=${encodeURIComponent(searchKeyword.value)}`)
  } else {
    router.push('/products')
  }
}

const handleCommand = async (command) => {
  if (command === 'logout') {
    await api.auth.logout()
    user.value = null
    ElMessage.success('已退出登录')
    router.push('/')
  } else if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'orders') {
    router.push('/orders')
  } else if (command === 'favorites') {
    router.push('/favorites')
  } else if (command === 'messages') {
    router.push('/messages')
  } else if (command === 'admin') {
    router.push('/admin')
  }
}

onMounted(() => {
  fetchCurrentUser()
})
</script>

<style scoped>
.header {
  background: white;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  position: sticky;
  top: 0;
  z-index: 100;
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  height: 64px;
  gap: 30px;
}

.logo {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  font-size: 20px;
  font-weight: bold;
  color: #409eff;
}

.logo-icon {
  font-size: 28px;
}

.search-bar {
  flex: 1;
  max-width: 500px;
}

.nav-menu {
  display: flex;
  align-items: center;
  gap: 10px;
}
</style>
