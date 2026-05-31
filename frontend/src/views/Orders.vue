<template>
  <div class="orders-page">
    <Header />

    <main class="main-content">
      <div class="container">
        <h1 class="page-title">我的订单</h1>

        <el-tabs v-model="activeRole" class="role-tabs">
          <el-tab-pane label="我买到的" name="buyer" />
          <el-tab-pane label="我卖出的" name="seller" />
        </el-tabs>

        <el-tabs v-model="activeStatus" class="status-tabs">
          <el-tab-pane label="全部" name="all" />
          <el-tab-pane label="待支付" name="pending" />
          <el-tab-pane label="已支付" name="paid" />
          <el-tab-pane label="已完成" name="completed" />
          <el-tab-pane label="已取消" name="cancelled" />
        </el-tabs>

        <div class="orders-list" v-if="orders.length > 0">
          <div v-for="order in orders" :key="order.id" class="order-card">
            <div class="order-header">
              <span class="order-no">订单号：{{ order.order_no }}</span>
              <span class="order-time">{{ formatDate(order.created_at) }}</span>
              <el-tag :type="getStatusType(order.status)" size="small">{{ getStatusText(order.status) }}</el-tag>
            </div>
            <div class="order-body" @click="$router.push(`/product/${order.product_id}`)">
              <div class="order-thumb">
                <img :src="order.product_images && order.product_images[0] ? order.product_images[0] : 'https://via.placeholder.com/100x75'" @error="e => e.target.src = 'https://via.placeholder.com/100x75'">
              </div>
              <div class="order-info">
                <h3>{{ order.product_title }}</h3>
                <p class="order-price">¥{{ order.price }}</p>
                <p class="order-counterpart">
                  {{ activeRole === 'buyer' ? '卖家' : '买家' }}：{{ activeRole === 'buyer' ? order.seller_name : order.buyer_name }}
                </p>
              </div>
            </div>
            <div class="order-footer">
              <span class="pay-method" v-if="order.payment_method">
                {{ order.payment_method === 'wechat' ? '微信支付' : '支付宝' }}
              </span>
              <div class="order-actions">
                <el-button v-if="order.status === 'pending' && activeRole === 'buyer'" type="primary" size="small" @click.stop="handlePay(order)">
                  立即支付
                </el-button>
                <el-button v-if="order.status === 'pending' && activeRole === 'buyer'" size="small" @click.stop="handleCancel(order)">
                  取消订单
                </el-button>
                <el-button v-if="order.status === 'paid' && activeRole === 'seller'" type="success" size="small" @click.stop="handleConfirm(order)">
                  确认完成
                </el-button>
                <el-button v-if="order.status === 'paid' && activeRole === 'buyer'" size="small" @click.stop="handleCancel(order)">
                  申请退款
                </el-button>
              </div>
            </div>
          </div>
        </div>

        <el-empty v-else description="暂无订单" />
      </div>
    </main>

    <el-dialog v-model="showPayDialog" title="扫码支付" width="440px" :close-on-click-modal="false">
      <div class="qr-pay-container">
        <div class="pay-method-badge" :class="currentOrder?.payment_method">
          {{ currentOrder?.payment_method === 'wechat' ? '微信支付' : '支付宝' }}
        </div>
        <div class="qr-box">
          <canvas ref="qrCanvas" width="200" height="200"></canvas>
        </div>
        <p class="pay-amount-text">支付金额：<strong>¥{{ currentOrder?.price }}</strong></p>
        <p class="pay-sandbox-tip">（演示模式：点击下方按钮模拟支付成功）</p>
        <el-button type="success" size="large" :loading="paying" @click="handleSimulatePay" style="width: 100%; margin-top: 16px;">
          模拟支付成功
        </el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'
import Header from '../components/Header.vue'

const router = useRouter()
const orders = ref([])
const activeRole = ref('buyer')
const activeStatus = ref('all')
const showPayDialog = ref(false)
const currentOrder = ref(null)
const paying = ref(false)
const qrCanvas = ref(null)

const statusMap = {
  pending: '待支付',
  paid: '已支付',
  completed: '已完成',
  cancelled: '已取消'
}

const getStatusType = (status) => {
  const map = { pending: 'warning', paid: 'primary', completed: 'success', cancelled: 'info' }
  return map[status] || 'info'
}

const getStatusText = (status) => statusMap[status] || status

const formatDate = (date) => {
  if (!date) return ''
  return new Date(date).toLocaleString('zh-CN')
}

const fetchOrders = async () => {
  try {
    const params = { role: activeRole.value }
    if (activeStatus.value !== 'all') {
      params.status = activeStatus.value
    }
    const res = await api.orders.my(params)
    if (res.success) {
      orders.value = res.data
    }
  } catch (e) {}
}

const drawQRCode = () => {
  nextTick(() => {
    const canvas = qrCanvas.value
    if (!canvas || !currentOrder.value) return
    const ctx = canvas.getContext('2d')
    const size = 200
    const cellSize = 8
    const count = Math.floor(size / cellSize)

    ctx.fillStyle = '#ffffff'
    ctx.fillRect(0, 0, size, size)

    const primaryColor = currentOrder.value.payment_method === 'wechat' ? '#07c160' : '#1677ff'
    ctx.fillStyle = primaryColor

    const seed = currentOrder.value.id * 13 + (currentOrder.value.payment_method === 'alipay' ? 7 : 0)
    for (let y = 0; y < count; y++) {
      for (let x = 0; x < count; x++) {
        const val = Math.sin(seed * 127.1 + x * 311.7 + y * 183.3) * 43758.5453
        if ((val - Math.floor(val)) > 0.55) {
          ctx.fillRect(x * cellSize, y * cellSize, cellSize - 1, cellSize - 1)
        }
      }
    }

    const positions = [[0, 0], [count - 7, 0], [0, count - 7]]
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
    ctx.fillRect(size / 2 - 2 * cellSize - 2, size / 2 - 2 * cellSize - 2, 4 * cellSize + 4, 4 * cellSize + 4)
    ctx.fillStyle = primaryColor
    ctx.font = `bold ${cellSize * 2}px Arial`
    ctx.textAlign = 'center'
    ctx.textBaseline = 'middle'
    ctx.fillText('¥', size / 2, size / 2)
  })
}

const handlePay = (order) => {
  currentOrder.value = order
  showPayDialog.value = true
  drawQRCode()
}

const handleSimulatePay = async () => {
  if (!currentOrder.value) return
  paying.value = true
  try {
    const res = await api.orders.pay(currentOrder.value.id)
    if (res.success) {
      ElMessage.success('支付成功！')
      showPayDialog.value = false
      fetchOrders()
    } else {
      ElMessage.error(res.message || '支付失败')
    }
  } catch (e) {
    ElMessage.error('支付失败')
  }
  paying.value = false
}

const handleCancel = async (order) => {
  try {
    await ElMessageBox.confirm('确定要取消该订单吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    const res = await api.orders.cancel(order.id)
    if (res.success) {
      ElMessage.success('订单已取消')
      fetchOrders()
    } else {
      ElMessage.error(res.message || '取消失败')
    }
  } catch (e) {}
}

const handleConfirm = async (order) => {
  try {
    await ElMessageBox.confirm('确认买家已收到商品？', '提示', {
      confirmButtonText: '确认完成',
      cancelButtonText: '取消',
      type: 'info'
    })
    const res = await api.orders.confirm(order.id)
    if (res.success) {
      ElMessage.success('已确认完成')
      fetchOrders()
    } else {
      ElMessage.error(res.message || '确认失败')
    }
  } catch (e) {}
}

watch([activeRole, activeStatus], () => {
  fetchOrders()
})

onMounted(() => {
  fetchOrders()
})
</script>

<style scoped>
.main-content {
  padding: 24px 0;
}

.page-title {
  font-size: 24px;
  margin-bottom: 20px;
  color: #333;
}

.role-tabs {
  margin-bottom: 8px;
}

.status-tabs {
  margin-bottom: 20px;
}

.orders-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.order-card {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
}

.order-header {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px 20px;
  background: #fafafa;
  border-bottom: 1px solid #f0f0f0;
}

.order-no {
  font-size: 13px;
  color: #999;
  flex: 1;
}

.order-time {
  font-size: 13px;
  color: #999;
}

.order-body {
  display: flex;
  gap: 16px;
  padding: 20px;
  cursor: pointer;
}

.order-thumb {
  width: 100px;
  height: 75px;
  border-radius: 6px;
  overflow: hidden;
  flex-shrink: 0;
}

.order-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.order-info {
  flex: 1;
}

.order-info h3 {
  font-size: 16px;
  margin: 0 0 8px;
  color: #333;
}

.order-price {
  font-size: 20px;
  font-weight: bold;
  color: #f56c6c;
  margin: 0 0 4px;
}

.order-counterpart {
  font-size: 13px;
  color: #999;
  margin: 0;
}

.order-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  border-top: 1px solid #f0f0f0;
}

.pay-method {
  font-size: 12px;
  color: #999;
}

.order-actions {
  display: flex;
  gap: 8px;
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

.pay-sandbox-tip {
  font-size: 12px;
  color: #e6a23c;
  margin: 0 0 16px;
}
</style>
