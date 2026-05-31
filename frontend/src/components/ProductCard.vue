<template>
  <div class="product-card" @click="$router.push(`/product/${product.id}`)">
    <div class="product-image">
      <img :src="product.images && product.images[0] ? product.images[0] : 'https://via.placeholder.com/300x200?text=No+Image'" :alt="product.title" @error="handleImgError">
      <div class="product-condition">{{ product.condition_text }}</div>
    </div>
    <div class="product-info">
      <h3 class="product-title">{{ product.title }}</h3>
      <div class="product-price">
        <span class="current-price">¥{{ product.price }}</span>
        <span class="original-price" v-if="product.original_price">¥{{ product.original_price }}</span>
      </div>
      <div class="product-meta">
        <span class="views">
          <el-icon><View /></el-icon> {{ product.view_count }}
        </span>
        <span class="location">{{ product.location || '校园内' }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  product: {
    type: Object,
    required: true
  }
})

const handleImgError = (e) => {
  e.target.src = 'https://via.placeholder.com/300x200?text=No+Image'
}
</script>

<style scoped>
.product-card {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.12);
}

.product-image {
  position: relative;
  width: 100%;
  height: 200px;
  overflow: hidden;
}

.product-image img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-condition {
  position: absolute;
  top: 10px;
  left: 10px;
  background: rgba(64, 158, 255, 0.9);
  color: white;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.product-info {
  padding: 12px;
}

.product-title {
  font-size: 14px;
  color: #333;
  margin: 0 0 8px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.product-price {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 8px;
}

.current-price {
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
}

.original-price {
  font-size: 12px;
  color: #999;
  text-decoration: line-through;
}

.product-meta {
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #999;
}

.views {
  display: flex;
  align-items: center;
  gap: 4px;
}
</style>
