<template>
  <div class="dashboard">
    <h1 class="page-title">数据概览</h1>
    
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon user">
          <el-icon><User /></el-icon>
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.user_count }}</p>
          <p class="stat-label">用户总数</p>
        </div>
        <div class="stat-trend up">
          <span>+{{ stats.today_users }}</span>
          <small>今日新增</small>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon product">
          <el-icon><Goods /></el-icon>
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.product_count }}</p>
          <p class="stat-label">商品总数</p>
        </div>
        <div class="stat-trend up">
          <span>+{{ stats.today_products }}</span>
          <small>今日新增</small>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon category">
          <el-icon><Menu /></el-icon>
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.category_count }}</p>
          <p class="stat-label">分类数量</p>
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon message">
          <el-icon><Message /></el-icon>
        </div>
        <div class="stat-info">
          <p class="stat-value">{{ stats.message_count }}</p>
          <p class="stat-label">消息总数</p>
        </div>
      </div>
    </div>

    <div class="quick-actions">
      <h2 class="section-title">快捷操作</h2>
      <div class="action-buttons">
        <el-button type="primary" size="large" @click="$router.push('/admin/users')">
          <el-icon><User /></el-icon>
          管理用户
        </el-button>
        <el-button type="success" size="large" @click="$router.push('/admin/products')">
          <el-icon><Goods /></el-icon>
          管理商品
        </el-button>
        <el-button type="warning" size="large" @click="$router.push('/admin/categories')">
          <el-icon><Menu /></el-icon>
          管理分类
        </el-button>
        <el-button type="info" size="large" @click="$router.push('/admin/messages')">
          <el-icon><Message /></el-icon>
          查看消息
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'

const stats = ref({
  user_count: 0,
  product_count: 0,
  category_count: 0,
  message_count: 0,
  today_products: 0,
  today_users: 0
})

const fetchStats = async () => {
  try {
    const res = await api.admin.stats()
    if (res.success) {
      stats.value = res.data
    }
  } catch (e) {}
}

onMounted(() => {
  fetchStats()
})
</script>

<style scoped>
.page-title {
  font-size: 24px;
  margin-bottom: 24px;
  color: #333;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 32px;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.08);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
  color: white;
  flex-shrink: 0;
}

.stat-icon.user {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.stat-icon.product {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
}

.stat-icon.category {
  background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
}

.stat-icon.message {
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
}

.stat-info {
  flex: 1;
}

.stat-value {
  font-size: 32px;
  font-weight: bold;
  color: #333;
  margin: 0 0 4px;
}

.stat-label {
  color: #999;
  margin: 0;
  font-size: 14px;
}

.stat-trend {
  text-align: right;
}

.stat-trend span {
  display: block;
  font-size: 18px;
  font-weight: bold;
  color: #67c23a;
}

.stat-trend small {
  color: #999;
  font-size: 12px;
}

.quick-actions {
  background: white;
  border-radius: 12px;
  padding: 24px;
}

.section-title {
  font-size: 18px;
  margin: 0 0 20px;
  color: #333;
}

.action-buttons {
  display: flex;
  gap: 16px;
}

.action-buttons .el-button {
  padding: 20px 32px;
  font-size: 16px;
}
</style>
