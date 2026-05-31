<template>
  <div class="favorites-page">
    <Header />
    
    <main class="main-content">
      <div class="container">
        <h1 class="page-title">我的收藏</h1>
        
        <div class="favorites-grid" v-if="favorites.length > 0">
          <div v-for="item in favorites" :key="item.id" class="favorite-item">
            <div class="product-cover" @click="$router.push(`/product/${item.product_id}`)">
              <img :src="item.images[0] || 'https://via.placeholder.com/200x150'">
            </div>
            <div class="product-info">
              <h3 class="product-title" @click="$router.push(`/product/${item.product_id}`)">{{ item.title }}</h3>
              <p class="product-price">¥{{ item.price }}</p>
              <p class="product-seller">卖家：{{ item.seller_name }}</p>
              <div class="product-actions">
                <el-button size="small" type="primary" @click="$router.push(`/product/${item.product_id}`)">查看详情</el-button>
                <el-button size="small" type="danger" @click="removeFavorite(item.product_id)">取消收藏</el-button>
              </div>
            </div>
          </div>
        </div>
        
        <el-empty v-else description="暂无收藏商品" />
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'
import Header from '../components/Header.vue'

const favorites = ref([])

const fetchFavorites = async () => {
  try {
    const res = await api.favorites.list()
    if (res.success) {
      favorites.value = res.data
    }
  } catch (e) {}
}

const removeFavorite = async (productId) => {
  try {
    const res = await api.favorites.toggle(productId)
    if (res.success) {
      ElMessage.success('已取消收藏')
      fetchFavorites()
    }
  } catch (e) {}
}

onMounted(() => {
  fetchFavorites()
})
</script>

<style scoped>
.main-content {
  padding: 24px 0;
}

.page-title {
  font-size: 24px;
  margin-bottom: 24px;
}

.favorites-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.favorite-item {
  display: flex;
  gap: 16px;
  padding: 16px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.product-cover {
  width: 160px;
  height: 120px;
  border-radius: 6px;
  overflow: hidden;
  flex-shrink: 0;
  cursor: pointer;
}

.product-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.product-title {
  font-size: 16px;
  margin: 0 0 8px;
  cursor: pointer;
  color: #333;
}

.product-title:hover {
  color: #409eff;
}

.product-price {
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
  margin: 0 0 4px;
}

.product-seller {
  font-size: 14px;
  color: #999;
  margin: 0 0 8px;
}

.product-actions {
  display: flex;
  gap: 8px;
}
</style>
