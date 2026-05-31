<template>
  <div class="payment-page">
    <Header />

    <main class="main-content">
      <div class="container">
        <el-breadcrumb class="breadcrumb" separator="/">
          <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
          <el-breadcrumb-item :to="{ path: `/product/${productId}` }">商品详情</el-breadcrumb-item>
          <el-breadcrumb-item>收银台</el-breadcrumb-item>
        </el-breadcrumb>

        <div v-if="product" class="payment-wrapper">
          <div class="order-summary">
            <h2 class="section-title">订单信息</h2>
            <div class="summary-card">
              <div class="product-brief">
                <div class="product-thumb">
                  <img :src="product.images && product.images[0] ? product.images[0] : 'https://via.placeholder.com/120x90'" @error="e => e.target.src = 'https://via.placeholder.com/120x90'">
                </div>
                <div class="product-detail">
                  <h3>{{ product.title }}</h3>
                  <p class="product-condition">{{ product.condition_text }}</p>
                  <p class="product-seller">卖家：{{ product.seller_name }}</p>
                </div>
                <div class="product-price-col">
                  <p class="price">¥{{ product.price }}</p>
                  <p class="original" v-if="product.original_price">原价 ¥{{ product.original_price }}</p>
                </div>
              </div>
            </div>
          </div>

          <div class="payment-section">
            <h2 class="section-title">选择支付方式</h2>
            <div class="payment-methods">
              <div
                class="method-card"
                :class="{ active: paymentMethod === 'wechat' }"
                @click="paymentMethod = 'wechat'"
              >
                <div class="method-icon wechat-icon">
                  <svg viewBox="0 0 24 24" width="32" height="32" fill="currentColor">
                    <path d="M8.691 2.188C3.891 2.188 0 5.476 0 9.53c0 2.212 1.17 4.203 3.002 5.55a.59.59 0 0 1 .213.665l-.39 1.48c-.019.07-.048.141-.048.213 0 .163.13.295.29.295a.326.326 0 0 0 .167-.054l1.903-1.114a.864.864 0 0 1 .717-.098 10.16 10.16 0 0 0 2.837.403c.276 0 .543-.027.811-.05a6.25 6.25 0 0 1-.248-1.753c0-3.694 3.387-6.69 7.565-6.69.267 0 .526.02.788.042C16.879 4.787 13.147 2.188 8.691 2.188zm-2.85 4.56a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2zm5.7 0a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2zm4.3 4.378c-3.608 0-6.535 2.508-6.535 5.603 0 3.095 2.927 5.605 6.535 5.605.735 0 1.444-.107 2.107-.3a.722.722 0 0 1 .598.082l1.45.85a.272.272 0 0 0 .14.045.246.246 0 0 0 .242-.246c0-.06-.024-.12-.04-.178l-.298-1.13a.492.492 0 0 1 .177-.554C22.098 19.51 23 17.855 23 16.729c0-3.095-2.927-5.603-6.535-5.603h-.624zm-2.61 3.196a.9.9 0 1 1 0 1.8.9.9 0 0 1 0-1.8zm5.4 0a.9.9 0 1 1 0 1.8.9.9 0 0 1 0-1.8z"/>
                  </svg>
                </div>
                <div class="method-info">
                  <span class="method-name">微信支付</span>
                  <span class="method-desc">推荐使用微信扫码支付</span>
                </div>
                <div class="method-check">
                  <el-icon v-if="paymentMethod === 'wechat'" style="color: #07c160; font-size: 24px;"><CircleCheckFilled /></el-icon>
                  <el-icon v-else style="color: #dcdfe6; font-size: 24px;"><CircleCheck /></el-icon>
                </div>
              </div>

              <div
                class="method-card"
                :class="{ active: paymentMethod === 'alipay' }"
                @click="paymentMethod = 'alipay'"
              >
                <div class="method-icon alipay-icon">
                  <svg viewBox="0 0 24 24" width="32" height="32" fill="currentColor">
                    <path d="M21.422 15.358c-1.585-.697-5.834-2.377-6.457-2.67a18.5 18.5 0 0 0 1.714-4.16H13.2V7.164h4.27V6.027H13.2V3.5h-2.29s.032.253-.012.527v1.997H6.63v1.138h4.268v1.366H7.56v1.074h7.425a15.46 15.46 0 0 1-1.11 2.594c-2.17-.76-4.63-1.268-6.178-.385-2.087 1.19-2.556 3.723-1.054 5.354 1.502 1.632 4.244 1.62 6.048.226.852-.66 1.62-1.72 2.275-2.95 2.246 1.077 7.086 3.027 7.086 3.027L21.422 15.358zM8.04 17.75c-1.426.637-3.096.215-3.47-1.058-.374-1.272.437-2.626 1.863-3.062 1.248-.382 2.82.013 4.363.754-.785 1.52-1.534 2.882-2.756 3.366z"/>
                  </svg>
                </div>
                <div class="method-info">
                  <span class="method-name">支付宝</span>
                  <span class="method-desc">使用支付宝扫码支付</span>
                </div>
                <div class="method-check">
                  <el-icon v-if="paymentMethod === 'alipay'" style="color: #1677ff; font-size: 24px;"><CircleCheckFilled /></el-icon>
                  <el-icon v-else style="color: #dcdfe6; font-size: 24px;"><CircleCheck /></el-icon>
                </div>
              </div>
            </div>
          </div>

          <div class="pay-action">
            <div class="pay-amount">
              <span class="label">应付金额：</span>
              <span class="amount">¥{{ product.price }}</span>
            </div>
            <el-button type="primary" size="large" :loading="creating" @click="handleCreateOrder" style="width: 240px; height: 50px; font-size: 18px;">
              确认支付
            </el-button>
          </div>
        </div>

        <el-dialog v-model="showPayDialog" title="扫码支付" width="440px" :close-on-click-modal="false" :show-close="true" @close="handleDialogClose">
          <div class="qr-pay-container">
            <div class="pay-method-badge" :class="paymentMethod">
              <svg v-if="paymentMethod === 'wechat'" viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
                <path d="M8.691 2.188C3.891 2.188 0 5.476 0 9.53c0 2.212 1.17 4.203 3.002 5.55a.59.59 0 0 1 .213.665l-.39 1.48c-.019.07-.048.141-.048.213 0 .163.13.295.29.295a.326.326 0 0 0 .167-.054l1.903-1.114a.864.864 0 0 1 .717-.098 10.16 10.16 0 0 0 2.837.403c.276 0 .543-.027.811-.05a6.25 6.25 0 0 1-.248-1.753c0-3.694 3.387-6.69 7.565-6.69.267 0 .526.02.788.042C16.879 4.787 13.147 2.188 8.691 2.188z"/>
              </svg>
              <svg v-else viewBox="0 0 24 24" width="20" height="20" fill="currentColor">
                <path d="M21.422 15.358c-1.585-.697-5.834-2.377-6.457-2.67a18.5 18.5 0 0 0 1.714-4.16H13.2V7.164h4.27V6.027H13.2V3.5h-2.29s.032.253-.012.527v1.997H6.63v1.138h4.268v1.366H7.56v1.074h7.425a15.46 15.46 0 0 1-1.11 2.594c-2.17-.76-4.63-1.268-6.178-.385-2.087 1.19-2.556 3.723-1.054 5.354 1.502 1.632 4.244 1.62 6.048.226.852-.66 1.62-1.72 2.275-2.95 2.246 1.077 7.086 3.027 7.086 3.027L21.422 15.358z"/>
              </svg>
              {{ paymentMethod === 'wechat' ? '微信支付' : '支付宝' }}
            </div>
            <div class="qr-box">
              <canvas ref="qrCanvas" width="200" height="200"></canvas>
            </div>
            <p class="pay-amount-text">支付金额：<strong>¥{{ product?.price }}</strong></p>
            <p class="pay-tip">请使用{{ paymentMethod === 'wechat' ? '微信' : '支付宝' }}扫描二维码完成支付</p>
            <p class="pay-sandbox-tip">（演示模式：点击下方按钮模拟支付成功）</p>
            <el-button type="success" size="large" :loading="paying" @click="handleSimulatePay" style="width: 100%; margin-top: 16px;">
              模拟支付成功
            </el-button>
          </div>
        </el-dialog>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../api'
import Header from '../components/Header.vue'

const route = useRoute()
const router = useRouter()
const productId = route.params.id
const product = ref(null)
const paymentMethod = ref('wechat')
const creating = ref(false)
const paying = ref(false)
const showPayDialog = ref(false)
const currentOrder = ref(null)
const qrCanvas = ref(null)

const fetchProduct = async () => {
  try {
    const res = await api.products.detail(productId)
    if (res.success) {
      product.value = res.data
      if (res.data.status !== 'on_sale') {
        ElMessage.warning('该商品已下架或已售出')
        router.push(`/product/${productId}`)
      }
    }
  } catch (e) {
    ElMessage.error('商品不存在')
    router.push('/')
  }
}

const drawQRCode = () => {
  nextTick(() => {
    const canvas = qrCanvas.value
    if (!canvas) return
    const ctx = canvas.getContext('2d')
    const size = 200
    const cellSize = 8
    const count = Math.floor(size / cellSize)

    ctx.fillStyle = '#ffffff'
    ctx.fillRect(0, 0, size, size)

    const primaryColor = paymentMethod.value === 'wechat' ? '#07c160' : '#1677ff'
    ctx.fillStyle = primaryColor

    const seed = productId * 7 + (paymentMethod.value === 'alipay' ? 3 : 0)
    for (let y = 0; y < count; y++) {
      for (let x = 0; x < count; x++) {
        const val = Math.sin(seed * 127.1 + x * 311.7 + y * 183.3) * 43758.5453
        if ((val - Math.floor(val)) > 0.55) {
          ctx.fillRect(x * cellSize, y * cellSize, cellSize - 1, cellSize - 1)
        }
      }
    }

    const positions = [
      [0, 0],
      [count - 7, 0],
      [0, count - 7]
    ]
    for (const [px, py] of positions) {
      ctx.fillStyle = '#ffffff'
      ctx.fillRect(px * cellSize - 1, py * cellSize - 1, 7 * cellSize + 2, 7 * cellSize + 2)
      ctx.fillStyle = primaryColor
      ctx.fillRect(px * cellSize, py * cellSize, 7 * cellSize, 7 * cellSize)
      ctx.fillStyle = '#ffffff'
      ctx.fillRect((px + 1) * cellSize, (py + 1) * cellSize, 5 * cellSize, 5 * cellSize)
      ctx.fillStyle = primaryColor
      ctx.fillRect((px + 2) * cellSize, (py + 2) * cellSize, 3 * cellSize, 3 * cellSize)
    }

    ctx.fillStyle = '#ffffff'
    const centerX = size / 2 - 2 * cellSize
    const centerY = size / 2 - 2 * cellSize
    ctx.fillRect(centerX - 2, centerY - 2, 4 * cellSize + 4, 4 * cellSize + 4)

    ctx.fillStyle = primaryColor
    ctx.font = `bold ${cellSize * 2}px Arial`
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText('¥', size / 2, size / 2)
  })
}

watch(showPayDialog, (val) => {
  if (val) {
    drawQRCode()
  }
})

watch(paymentMethod, () => {
  if (showPayDialog.value) {
    drawQRCode()
  }
})

const handleCreateOrder = async () => {
  creating.value = true
  try {
    const res = await api.orders.create({
      product_id: parseInt(productId),
      payment_method: paymentMethod.value
    })
    if (res.success) {
      currentOrder.value = res.data
      showPayDialog.value = true
    } else {
      ElMessage.error(res.message || '创建订单失败')
    }
  } catch (e) {
    ElMessage.error('请先登录')
    router.push('/login')
  }
  creating.value = false
}

const handleSimulatePay = async () => {
  if (!currentOrder.value) return
  paying.value = true
  try {
    const res = await api.orders.pay(currentOrder.value.id)
    if (res.success) {
      ElMessage.success('支付成功！')
      showPayDialog.value = false
      router.push('/orders')
    } else {
      ElMessage.error(res.message || '支付失败')
    }
  } catch (e) {
    ElMessage.error('支付失败')
  }
  paying.value = false
}

const handleDialogClose = () => {
  if (currentOrder.value) {
    ElMessage.info('订单已创建，可在"我的订单"中继续支付')
    router.push('/orders')
  }
}

onMounted(() => {
  fetchProduct()
})
</script>

<style scoped>
.main-content {
  padding: 24px 0;
}

.breadcrumb {
  margin-bottom: 24px;
}

.payment-wrapper {
  max-width: 800px;
  margin: 0 auto;
}

.section-title {
  font-size: 18px;
  margin-bottom: 20px;
  color: #333;
}

.summary-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
}

.product-brief {
  display: flex;
  gap: 16px;
  align-items: center;
}

.product-thumb {
  width: 120px;
  height: 90px;
  border-radius: 8px;
  overflow: hidden;
  flex-shrink: 0;
}

.product-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-detail {
  flex: 1;
}

.product-detail h3 {
  font-size: 16px;
  margin: 0 0 8px;
  color: #333;
}

.product-condition {
  font-size: 13px;
  color: #999;
  margin: 0 0 4px;
}

.product-seller {
  font-size: 13px;
  color: #999;
  margin: 0;
}

.product-price-col {
  text-align: right;
}

.product-price-col .price {
  font-size: 24px;
  font-weight: bold;
  color: #f56c6c;
  margin: 0;
}

.product-price-col .original {
  font-size: 13px;
  color: #999;
  text-decoration: line-through;
  margin: 4px 0 0;
}

.payment-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
}

.payment-methods {
  display: flex;
  gap: 16px;
}

.method-card {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  border: 2px solid #e4e7ed;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.method-card:hover {
  border-color: #c0c4cc;
}

.method-card.active {
  border-color: #409eff;
  background: #f0f7ff;
}

.method-icon {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.wechat-icon {
  background: #e8f8ee;
  color: #07c160;
}

.alipay-icon {
  background: #e8f0ff;
  color: #1677ff;
}

.method-info {
  flex: 1;
}

.method-name {
  display: block;
  font-size: 16px;
  font-weight: bold;
  color: #333;
  margin-bottom: 4px;
}

.method-desc {
  display: block;
  font-size: 12px;
  color: #999;
}

.method-check {
  flex-shrink: 0;
}

.pay-action {
  background: white;
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.pay-amount {
  display: flex;
  align-items: baseline;
  gap: 8px;
}

.pay-amount .label {
  font-size: 16px;
  color: #666;
}

.pay-amount .amount {
  font-size: 32px;
  font-weight: bold;
  color: #f56c6c;
}

.qr-pay-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px 0;
}

.pay-method-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: bold;
  margin-bottom: 20px;
}

.pay-method-badge.wechat {
  background: #e8f8ee;
  color: #07c160;
}

.pay-method-badge.alipay {
  background: #e8f0ff;
  color: #1677ff;
}

.qr-box {
  width: 220px;
  height: 220px;
  border: 2px solid #eee;
  border-radius: 12px;
  padding: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
}

.pay-amount-text {
  font-size: 16px;
  color: #333;
  margin: 0 0 8px;
}

.pay-amount-text strong {
  font-size: 24px;
  color: #f56c6c;
}

.pay-tip {
  font-size: 14px;
  color: #666;
  margin: 0 0 4px;
}

.pay-sandbox-tip {
  font-size: 12px;
  color: #e6a23c;
  margin: 0 0 16px;
}
</style>
