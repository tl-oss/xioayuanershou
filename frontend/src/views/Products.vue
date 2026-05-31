<template>
  <div class="products-page">
    <Header />
    
    <main class="main-content">
      <div class="container">
        <div class="page-layout">
          <aside class="filter-sidebar">
            <div class="filter-section">
              <h3 class="filter-title">分类</h3>
              <div class="filter-options">
                <div 
                  class="filter-option" 
                  :class="{ active: !selectedCategory }"
                  @click="selectedCategory = null; fetchProducts()"
                >
                  全部
                </div>
                <div 
                  v-for="cat in categories" 
                  :key="cat.id"
                  class="filter-option"
                  :class="{ active: selectedCategory === cat.id }"
                  @click="selectedCategory = cat.id; fetchProducts()"
                >
                  {{ cat.icon }} {{ cat.name }}
                </div>
              </div>
            </div>

            <div class="filter-section">
              <h3 class="filter-title">价格区间</h3>
              <div class="price-filter">
                <el-input v-model.number="minPrice" placeholder="最低" size="small" style="width: 80px" />
                <span class="price-sep">-</span>
                <el-input v-model.number="maxPrice" placeholder="最高" size="small" style="width: 80px" />
                <el-button size="small" type="primary" @click="fetchProducts()">确定</el-button>
              </div>
            </div>

            <div class="filter-section">
              <h3 class="filter-title">商品成色</h3>
              <div class="filter-options">
                <div 
                  class="filter-option" 
                  :class="{ active: !selectedCondition }"
                  @click="selectedCondition = null; fetchProducts()"
                >
                  全部
                </div>
                <div 
                  v-for="c in conditions" 
                  :key="c.value"
                  class="filter-option"
                  :class="{ active: selectedCondition === c.value }"
                  @click="selectedCondition = c.value; fetchProducts()"
                >
                  {{ c.label }}
                </div>
              </div>
            </div>
          </aside>

          <section class="products-content">
            <div class="content-header">
              <h2 class="content-title">
                {{ keyword ? `搜索: ${keyword}` : '全部商品' }}
                <span class="count">({{ total }}件)</span>
              </h2>
              <div class="sort-options">
                <span>排序：</span>
                <el-select v-model="sortBy" size="small" @change="fetchProducts()">
                  <el-option label="最新发布" value="newest" />
                  <el-option label="价格从低到高" value="price_asc" />
                  <el-option label="价格从高到低" value="price_desc" />
                  <el-option label="浏览最多" value="views" />
                </el-select>
              </div>
            </div>

            <div class="products-grid">
              <ProductCard v-for="product in products" :key="product.id" :product="product" />
            </div>

            <div class="pagination-wrapper" v-if="totalPages > 1">
              <el-pagination
                v-model:current-page="currentPage"
                :page-size="perPage"
                :total="total"
                layout="prev, pager, next"
                @current-change="fetchProducts"
              />
            </div>

            <div class="empty-state" v-if="products.length === 0 && !loading">
              <el-empty description="暂无商品" />
            </div>
          </section>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'
import Header from '../components/Header.vue'
import ProductCard from '../components/ProductCard.vue'

const route = useRoute()
const categories = ref([])
const products = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const perPage = ref(12)
const selectedCategory = ref(null)
const selectedCondition = ref(null)
const sortBy = ref('newest')
const minPrice = ref(null)
const maxPrice = ref(null)

const keyword = computed(() => route.query.keyword || '')
const totalPages = computed(() => Math.ceil(total.value / perPage.value))

const conditions = [
  { value: 'new', label: '全新' },
  { value: 'like_new', label: '99新' },
  { value: 'good', label: '9成新' },
  { value: 'fair', label: '8成新' },
  { value: 'poor', label: '较旧' }
]

const fetchCategories = async () => {
  try {
    const res = await api.categories.list()
    if (res.success) {
      categories.value = res.data
    }
  } catch (e) {}
}

const fetchProducts = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      per_page: perPage.value,
      sort: sortBy.value
    }
    if (selectedCategory.value) params.category_id = selectedCategory.value
    if (selectedCondition.value) params.condition = selectedCondition.value
    if (keyword.value) params.keyword = keyword.value
    if (minPrice.value) params.min_price = minPrice.value
    if (maxPrice.value) params.max_price = maxPrice.value

    const res = await api.products.list(params)
    if (res.success) {
      products.value = res.data
      total.value = res.total
    }
  } catch (e) {}
  loading.value = false
}

onMounted(() => {
  if (route.query.category_id) {
    selectedCategory.value = parseInt(route.query.category_id)
  }
  fetchCategories()
  fetchProducts()
})
</script>

<style scoped>
.main-content {
  padding: 24px 0;
}

.page-layout {
  display: flex;
  gap: 24px;
}

.filter-sidebar {
  width: 240px;
  flex-shrink: 0;
}

.filter-section {
  background: white;
  border-radius: 8px;
  padding: 20px;
  margin-bottom: 16px;
}

.filter-title {
  font-size: 16px;
  margin-bottom: 16px;
  color: #333;
}

.filter-options {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.filter-option {
  padding: 8px 12px;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.2s;
  color: #666;
}

.filter-option:hover {
  background: #f5f7fa;
}

.filter-option.active {
  background: #409eff;
  color: white;
}

.price-filter {
  display: flex;
  align-items: center;
  gap: 8px;
}

.price-sep {
  color: #999;
}

.products-content {
  flex: 1;
}

.content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.content-title {
  font-size: 20px;
  color: #333;
}

.content-title .count {
  font-size: 14px;
  color: #999;
  font-weight: normal;
}

.sort-options {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #666;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 32px;
}

.empty-state {
  padding: 60px 0;
}
</style>
