<template>
  <div class="home">
    <Header />
    
    <section class="banner">
      <div class="container">
        <div class="banner-content">
          <h1>校园二手跳蚤市场</h1>
          <p>让闲置物品流动起来，省钱又环保</p>
          <el-button type="primary" size="large" @click="$router.push('/publish')">
            立即发布商品
          </el-button>
        </div>
      </div>
    </section>

    <section class="categories-section">
      <div class="container">
        <h2 class="section-title">热门分类</h2>
        <div class="category-grid">
          <div 
            v-for="cat in categories" 
            :key="cat.id" 
            class="category-item"
            @click="$router.push(`/products?category_id=${cat.id}`)"
          >
            <span class="category-icon">{{ cat.icon }}</span>
            <span class="category-name">{{ cat.name }}</span>
          </div>
        </div>
      </div>
    </section>

    <section class="products-section">
      <div class="container">
        <div class="section-header">
          <h2 class="section-title">最新上架</h2>
          <el-button text @click="$router.push('/products')">查看更多 →</el-button>
        </div>
        <div class="products-grid">
          <ProductCard v-for="product in products" :key="product.id" :product="product" />
        </div>
      </div>
    </section>

    <footer class="footer">
      <div class="container">
        <p>© 2026 校园二手跳蚤市场 - 让闲置更有价值</p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'
import Header from '../components/Header.vue'
import ProductCard from '../components/ProductCard.vue'

const categories = ref([])
const products = ref([])

const fetchCategories = async () => {
  try {
    const res = await api.categories.list()
    if (res.success) {
      categories.value = res.data
    }
  } catch (e) {}
}

const fetchProducts = async () => {
  try {
    const res = await api.products.list({ per_page: 8 })
    if (res.success) {
      products.value = res.data
    }
  } catch (e) {}
}

onMounted(() => {
  fetchCategories()
  fetchProducts()
})
</script>

<style scoped>
.banner {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 80px 0;
  text-align: center;
}

.banner-content h1 {
  font-size: 48px;
  margin-bottom: 16px;
}

.banner-content p {
  font-size: 20px;
  margin-bottom: 32px;
  opacity: 0.9;
}

.categories-section {
  padding: 40px 0;
  background: white;
}

.section-title {
  font-size: 24px;
  margin-bottom: 24px;
  color: #333;
}

.category-grid {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 20px;
}

.category-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  background: #f5f7fa;
}

.category-item:hover {
  background: #409eff;
  color: white;
  transform: translateY(-4px);
}

.category-icon {
  font-size: 36px;
  margin-bottom: 8px;
}

.category-name {
  font-size: 14px;
}

.products-section {
  padding: 40px 0;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.footer {
  background: #333;
  color: #999;
  padding: 30px 0;
  text-align: center;
  margin-top: 40px;
}
</style>
