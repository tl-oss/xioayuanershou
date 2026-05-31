<template>
  <div class="product-detail">
    <Header />
    
    <main class="main-content">
      <div class="container">
        <el-breadcrumb class="breadcrumb" separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: '/products' }">商品</el-breadcrumb-item>
          <el-breadcrumb-item>{{ product?.title }}</el-breadcrumb-item>
        </el-breadcrumb>

        <div v-if="product" class="product-wrapper">
          <div class="product-gallery">
            <div class="main-image">
              <img :src="product.images[currentImage] || product.images[0] || 'https://via.placeholder.com/600x400'" :alt="product.title" @error="e => e.target.src = 'https://via.placeholder.com/600x400'">
            </div>
            <div class="thumbnails" v-if="product.images.length > 1">
              <div 
                v-for="(img, idx) in product.images" 
                :key="idx"
                class="thumbnail"
                :class="{ active: currentImage === idx }"
                @click="currentImage = idx"
              >
                <img :src="img">
              </div>
            </div>
          </div>

          <div class="product-info">
            <h1 class="product-title">{{ product.title }}</h1>
            <div class="product-price">
              <span class="current-price">¥{{ product.price }}</span>
              <span class="original-price" v-if="product.original_price">原价 ¥{{ product.original_price }}</span>
              <span class="discount" v-if="product.original_price">
                {{ Math.round((1 - product.price / product.original_price) * 100) }}%OFF
              </span>
            </div>

            <div class="product-meta">
              <div class="meta-item">
                <span class="meta-label">成色：</span>
                <el-tag type="primary">{{ product.condition_text }}</el-tag>
              </div>
              <div class="meta-item">
                <span class="meta-label">分类：</span>
                <span>{{ product.category_name }}</span>
              </div>
              <div class="meta-item">
                <span class="meta-label">浏览：</span>
                <span>{{ product.view_count }}次</span>
              </div>
              <div class="meta-item">
                <span class="meta-label">发布时间：</span>
                <span>{{ formatDate(product.created_at) }}</span>
              </div>
              <div class="meta-item">
                <span class="meta-label">交易地点：</span>
                <span>{{ product.location || '校园内' }}</span>
              </div>
            </div>

            <div class="product-actions">
              <el-button type="primary" size="large" @click="toggleFavorite">
                <el-icon><Star /></el-icon>
                {{ isFavorite ? '已收藏' : '收藏商品' }}
              </el-button>
              <el-button type="warning" size="large" @click="showContactDialog = true">
                <el-icon><Message /></el-icon>
                联系卖家
              </el-button>
              <el-button v-if="product.status === 'on_sale'" type="danger" size="large" @click="handleBuy">
                <el-icon><ShoppingCart /></el-icon>
                立即购买
              </el-button>
              <el-tag v-else type="info" size="large" style="margin-left: 16px;">该商品已售出</el-tag>
            </div>

            <div class="seller-card">
              <div class="seller-info">
                <el-avatar :src="product.seller_avatar" size="56" />
                <div class="seller-detail">
                  <div class="seller-name">{{ product.seller_name }}</div>
                  <div class="seller-college">{{ product.seller_college || '暂无学院信息' }}</div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div class="product-description" v-if="product">
          <h3 class="section-title">商品描述</h3>
          <div class="description-content">
            {{ product.description || '暂无描述' }}
          </div>
        </div>

        <div class="product-reviews" v-if="product">
          <div class="reviews-header">
            <h3 class="section-title">用户评价 <span class="review-count">({{ reviewTotal }}条)</span></h3>
            <div class="review-summary" v-if="reviewTotal > 0">
              <span class="avg-rating">{{ avgRating }}</span>
              <el-rate :model-value="avgRating" disabled show-score disabled-void-color="#e9e9eb" />
            </div>
          </div>

          <div class="review-list" v-if="reviews.length > 0">
            <div v-for="review in reviews" :key="review.id" class="review-item">
              <div class="review-user">
                <el-avatar :src="review.avatar" size="40" />
                <div class="review-user-info">
                  <span class="review-username">{{ review.username }}</span>
                  <span class="review-college" v-if="review.college">{{ review.college }}</span>
                </div>
              </div>
              <div class="review-body">
                <el-rate :model-value="review.rating" disabled size="small" disabled-void-color="#e9e9eb" />
                <p class="review-content">{{ review.content }}</p>
                <span class="review-time">{{ formatDate(review.created_at) }}</span>
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无评价" :image-size="80" />

          <div class="review-pagination" v-if="reviewTotalPages > 1">
            <el-pagination
              v-model:current-page="reviewPage"
              :page-size="10"
              :total="reviewTotal"
              layout="prev, pager, next"
              @current-change="fetchReviews"
            />
          </div>

          <div class="review-form-card">
            <h4 class="form-title">发表评价</h4>
            <div class="rating-row">
              <span class="rating-label">评分：</span>
              <el-rate v-model="reviewForm.rating" :colors="['#99A9BF', '#F7BA2A', '#FF9900']" />
            </div>
            <el-input
              v-model="reviewForm.content"
              type="textarea"
              :rows="3"
              placeholder="分享你对这个商品的看法..."
              maxlength="500"
              show-word-limit
            />
            <el-button type="primary" :loading="submittingReview" @click="handleSubmitReview" style="margin-top: 12px;">
              发表评价
            </el-button>
          </div>
        </div>
      </div>
    </main>

    <el-dialog v-model="showContactDialog" title="联系卖家" width="500px">
      <div class="contact-info">
        <p><strong>联系方式：</strong>{{ product?.contact_info || '暂无' }}</p>
      </div>
      <template #footer>
        <el-button @click="showContactDialog = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'
import Header from '../components/Header.vue'

const route = useRoute()
const router = useRouter()
const product = ref(null)
const currentImage = ref(0)
const isFavorite = ref(false)
const showContactDialog = ref(false)

const reviews = ref([])
const reviewTotal = ref(0)
const reviewPage = ref(1)
const reviewTotalPages = ref(0)
const avgRating = ref(0)
const submittingReview = ref(false)
const reviewForm = reactive({
  rating: 5,
  content: ''
})

const formatDate = (date) => {
  if (!date) return ''
  return new Date(date).toLocaleDateString('zh-CN')
}

const fetchProduct = async () => {
  try {
    const res = await api.products.detail(route.params.id)
    if (res.success) {
      product.value = res.data
    }
  } catch (e) {}
}

const fetchReviews = async () => {
  try {
    const res = await api.products.reviews(route.params.id, { page: reviewPage.value })
    if (res.success) {
      reviews.value = res.data
      reviewTotal.value = res.total
      avgRating.value = res.avg_rating
      reviewTotalPages.value = res.total_pages
    }
  } catch (e) {}
}

const checkFavorite = async () => {
  try {
    const res = await api.favorites.check(route.params.id)
    if (res.success) {
      isFavorite.value = res.is_favorite
    }
  } catch (e) {}
}

const toggleFavorite = async () => {
  try {
    const res = await api.favorites.toggle(route.params.id)
    if (res.success) {
      isFavorite.value = res.is_favorite
      ElMessage.success(res.message)
    }
  } catch (e) {
    ElMessage.error('请先登录')
  }
}

const handleBuy = async () => {
  try {
    await ElMessageBox.confirm(
      `确定要购买「${product.value.title}」吗？价格 ¥${product.value.price}`,
      '确认购买',
      {
        confirmButtonText: '确定购买',
        cancelButtonText: '再想想',
        type: 'info'
      }
    )
    router.push(`/payment/${route.params.id}`)
  } catch (e) {}
}

const handleSubmitReview = async () => {
  if (!reviewForm.content.trim()) {
    ElMessage.warning('请输入评价内容')
    return
  }
  submittingReview.value = true
  try {
    const res = await api.products.createReview(route.params.id, {
      rating: reviewForm.rating,
      content: reviewForm.content.trim()
    })
    if (res.success) {
      ElMessage.success('评价成功')
      reviewForm.rating = 5
      reviewForm.content = ''
      reviewPage.value = 1
      fetchReviews()
    } else {
      ElMessage.error(res.message || '评价失败')
    }
  } catch (e) {
    ElMessage.error('请先登录')
  }
  submittingReview.value = false
}

onMounted(() => {
  fetchProduct()
  checkFavorite()
  fetchReviews()
})
</script>

<style scoped>
.main-content {
  padding: 24px 0;
}

.breadcrumb {
  margin-bottom: 24px;
}

.product-wrapper {
  display: flex;
  gap: 40px;
  background: white;
  border-radius: 12px;
  padding: 32px;
  margin-bottom: 24px;
}

.product-gallery {
  width: 500px;
  flex-shrink: 0;
}

.main-image {
  width: 100%;
  height: 400px;
  border-radius: 8px;
  overflow: hidden;
  background: #f5f7fa;
}

.main-image img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.thumbnails {
  display: flex;
  gap: 12px;
  margin-top: 16px;
}

.thumbnail {
  width: 80px;
  height: 80px;
  border-radius: 4px;
  overflow: hidden;
  cursor: pointer;
  border: 2px solid transparent;
}

.thumbnail.active {
  border-color: #409eff;
}

.thumbnail img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-info {
  flex: 1;
}

.product-title {
  font-size: 24px;
  margin-bottom: 16px;
  color: #333;
  line-height: 1.4;
}

.product-price {
  display: flex;
  align-items: baseline;
  gap: 12px;
  margin-bottom: 24px;
  padding: 20px;
  background: #fff7f7;
  border-radius: 8px;
}

.current-price {
  font-size: 36px;
  font-weight: bold;
  color: #f56c6c;
}

.original-price {
  font-size: 14px;
  color: #999;
  text-decoration: line-through;
}

.discount {
  background: #f56c6c;
  color: white;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
}

.product-meta {
  margin-bottom: 24px;
}

.meta-item {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
  color: #666;
}

.meta-label {
  width: 80px;
  color: #999;
}

.product-actions {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
}

.seller-card {
  border: 1px solid #eee;
  border-radius: 8px;
  padding: 20px;
}

.seller-info {
  display: flex;
  align-items: center;
  gap: 16px;
}

.seller-detail {
  flex: 1;
}

.seller-name {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 4px;
}

.seller-college {
  font-size: 14px;
  color: #999;
}

.product-description {
  background: white;
  border-radius: 12px;
  padding: 32px;
  margin-bottom: 24px;
}

.section-title {
  font-size: 18px;
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #eee;
}

.description-content {
  line-height: 1.8;
  color: #666;
  white-space: pre-wrap;
}

.contact-info {
  padding: 20px 0;
  font-size: 16px;
}

.product-reviews {
  background: white;
  border-radius: 12px;
  padding: 32px;
}

.reviews-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.reviews-header .section-title {
  margin-bottom: 0;
  border-bottom: none;
  padding-bottom: 0;
}

.review-count {
  font-size: 14px;
  color: #999;
  font-weight: normal;
}

.review-summary {
  display: flex;
  align-items: center;
  gap: 8px;
}

.avg-rating {
  font-size: 28px;
  font-weight: bold;
  color: #FF9900;
}

.review-list {
  margin-top: 20px;
}

.review-item {
  display: flex;
  gap: 16px;
  padding: 20px 0;
  border-bottom: 1px solid #f0f0f0;
}

.review-item:last-child {
  border-bottom: none;
}

.review-user {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 80px;
  flex-shrink: 0;
}

.review-user-info {
  margin-top: 8px;
  text-align: center;
}

.review-username {
  display: block;
  font-size: 13px;
  font-weight: bold;
  color: #333;
}

.review-college {
  display: block;
  font-size: 11px;
  color: #999;
  margin-top: 2px;
}

.review-body {
  flex: 1;
}

.review-content {
  margin: 8px 0;
  line-height: 1.6;
  color: #333;
  font-size: 14px;
}

.review-time {
  font-size: 12px;
  color: #c0c4cc;
}

.review-pagination {
  display: flex;
  justify-content: center;
  margin: 20px 0;
}

.review-form-card {
  margin-top: 24px;
  padding: 24px;
  background: #fafafa;
  border-radius: 12px;
}

.form-title {
  font-size: 16px;
  margin: 0 0 16px;
  color: #333;
}

.rating-row {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.rating-label {
  font-size: 14px;
  color: #666;
  margin-right: 8px;
}
</style>
