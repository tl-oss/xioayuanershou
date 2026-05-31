<template>
  <div class="profile-page">
    <Header />
    
    <main class="main-content">
      <div class="container">
        <div class="profile-layout">
          <aside class="sidebar">
            <div class="user-card">
              <el-avatar :src="user?.avatar" size="80" />
              <h3 class="username">{{ user?.username }}</h3>
              <p class="role" v-if="user?.role === 'admin'">管理员</p>
              <p class="college">{{ user?.college || '暂无学院信息' }}</p>
            </div>
            <el-menu
              :default-active="activeMenu"
              class="side-menu"
              @select="handleMenuSelect"
            >
              <el-menu-item index="products">
                <el-icon><Goods /></el-icon>
                <span>我的商品</span>
              </el-menu-item>
              <el-menu-item index="orders">
                <el-icon><ShoppingCart /></el-icon>
                <span>我的订单</span>
              </el-menu-item>
              <el-menu-item index="info">
                <el-icon><User /></el-icon>
                <span>个人信息</span>
              </el-menu-item>
            </el-menu>
          </aside>

          <section class="content">
            <div v-if="activeMenu === 'products'" class="products-section">
              <div class="section-header">
                <h2>我的商品</h2>
                <el-button type="primary" @click="$router.push('/publish')">
                  <el-icon><Plus /></el-icon> 发布新商品
                </el-button>
              </div>
              
              <el-tabs v-model="productTab" class="product-tabs">
                <el-tab-pane label="出售中" name="on_sale" />
                <el-tab-pane label="已售出" name="sold" />
                <el-tab-pane label="已下架" name="off_shelf" />
              </el-tabs>

              <div class="products-grid" v-if="myProducts.length > 0">
                <div v-for="product in myProducts" :key="product.id" class="product-item">
                  <div class="product-cover" @click="$router.push(`/product/${product.id}`)">
                    <img :src="product.images[0] || 'https://via.placeholder.com/200x150'">
                  </div>
                  <div class="product-info">
                    <h4 class="product-title">{{ product.title }}</h4>
                    <p class="product-price">¥{{ product.price }}</p>
                    <div class="product-actions">
                      <el-button size="small" @click="handleEdit(product)">编辑</el-button>
                      <el-button size="small" type="danger" @click="handleDelete(product)">删除</el-button>
                    </div>
                  </div>
                </div>
              </div>
              <el-empty v-else description="暂无商品" />
            </div>

            <div v-if="activeMenu === 'info'" class="info-section">
              <h2>个人信息</h2>
              <el-form :model="profileForm" label-width="100px" style="max-width: 500px;">
                <el-form-item label="用户名">
                  <el-input v-model="profileForm.username" disabled />
                </el-form-item>
                <el-form-item label="邮箱">
                  <el-input v-model="profileForm.email" />
                </el-form-item>
                <el-form-item label="手机号">
                  <el-input v-model="profileForm.phone" />
                </el-form-item>
                <el-form-item label="学院">
                  <el-input v-model="profileForm.college" />
                </el-form-item>
                <el-form-item label="学号">
                  <el-input v-model="profileForm.student_id" disabled />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :loading="saving" @click="saveProfile">保存修改</el-button>
                </el-form-item>
              </el-form>
            </div>

            <div v-if="activeMenu === 'orders'" class="orders-section">
              <div class="section-header">
                <h2>我的订单</h2>
                <el-button type="primary" size="small" @click="$router.push('/orders')">查看全部订单</el-button>
              </div>
              <el-empty v-if="recentOrders.length === 0" description="暂无订单" />
              <div v-else class="orders-quick-list">
                <div v-for="order in recentOrders" :key="order.id" class="order-quick-item" @click="$router.push(`/product/${order.product_id}`)">
                  <div class="order-thumb">
                    <img :src="order.product_images && order.product_images[0] ? order.product_images[0] : 'https://via.placeholder.com/80x60'" @error="e => e.target.src = 'https://via.placeholder.com/80x60'">
                  </div>
                  <div class="order-quick-info">
                    <h4>{{ order.product_title }}</h4>
                    <p>¥{{ order.price }}</p>
                  </div>
                  <el-tag :type="order.status === 'pending' ? 'warning' : order.status === 'paid' ? 'primary' : order.status === 'completed' ? 'success' : 'info'" size="small">
                    {{ { pending: '待支付', paid: '已支付', completed: '已完成', cancelled: '已取消' }[order.status] }}
                  </el-tag>
                </div>
              </div>
            </div>
          </section>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../api'
import Header from '../components/Header.vue'

const router = useRouter()
const user = ref(null)
const activeMenu = ref('products')
const productTab = ref('on_sale')
const myProducts = ref([])
const recentOrders = ref([])
const saving = ref(false)
const profileForm = reactive({
  username: '',
  email: '',
  phone: '',
  college: '',
  student_id: ''
})

const fetchUser = async () => {
  try {
    const res = await api.auth.current()
    if (res.success) {
      user.value = res.user
      Object.assign(profileForm, res.user)
    } else {
      router.push('/login')
    }
  } catch (e) {
    router.push('/login')
  }
}

const fetchMyProducts = async () => {
  try {
    const status = productTab.value === 'on_sale' ? null : productTab.value
    const res = await api.products.my({ status })
    if (res.success) {
      myProducts.value = res.data
    }
  } catch (e) {}
}

const saveProfile = async () => {
  saving.value = true
  try {
    const res = await api.user.updateProfile(profileForm)
    if (res.success) {
      ElMessage.success('保存成功')
    } else {
      ElMessage.error(res.message || '保存失败')
    }
  } catch (e) {
    ElMessage.error('保存失败')
  }
  saving.value = false
}

const handleEdit = (product) => {
  ElMessage.info('编辑功能开发中')
}

const handleDelete = async (product) => {
  try {
    await ElMessageBox.confirm('确定要删除这个商品吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    const res = await api.products.delete(product.id)
    if (res.success) {
      ElMessage.success('删除成功')
      fetchMyProducts()
    } else {
      ElMessage.error(res.message || '删除失败')
    }
  } catch (e) {}
}

const handleMenuSelect = (key) => {
  activeMenu.value = key
  if (key === 'orders') {
    fetchRecentOrders()
  }
}

const fetchRecentOrders = async () => {
  try {
    const res = await api.orders.my({ role: 'buyer' })
    if (res.success) {
      recentOrders.value = res.data.slice(0, 5)
    }
  } catch (e) {}
}

watch(productTab, () => {
  fetchMyProducts()
})

onMounted(() => {
  fetchUser()
  fetchMyProducts()
})
</script>

<style scoped>
.main-content {
  padding: 24px 0;
}

.profile-layout {
  display: flex;
  gap: 24px;
}

.sidebar {
  width: 240px;
  flex-shrink: 0;
}

.user-card {
  background: white;
  border-radius: 8px;
  padding: 24px;
  text-align: center;
  margin-bottom: 16px;
}

.username {
  font-size: 18px;
  margin: 12px 0 4px;
}

.role {
  color: #f56c6c;
  font-size: 12px;
  margin-bottom: 4px;
}

.college {
  color: #999;
  font-size: 14px;
}

.side-menu {
  border-right: none;
  background: white;
  border-radius: 8px;
}

.content {
  flex: 1;
  background: white;
  border-radius: 8px;
  padding: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h2 {
  font-size: 20px;
  margin: 0;
}

.product-tabs {
  margin-bottom: 20px;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.product-item {
  display: flex;
  gap: 12px;
  padding: 12px;
  border: 1px solid #eee;
  border-radius: 8px;
  transition: all 0.2s;
}

.product-item:hover {
  border-color: #409eff;
}

.product-cover {
  width: 100px;
  height: 75px;
  border-radius: 4px;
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
  font-size: 14px;
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.product-price {
  color: #f56c6c;
  font-weight: bold;
  margin: 4px 0;
}

.info-section h2 {
  font-size: 20px;
  margin-bottom: 24px;
}

.orders-quick-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.order-quick-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border: 1px solid #eee;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.order-quick-item:hover {
  border-color: #409eff;
}

.order-thumb {
  width: 60px;
  height: 45px;
  border-radius: 4px;
  overflow: hidden;
  flex-shrink: 0;
}

.order-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.order-quick-info {
  flex: 1;
}

.order-quick-info h4 {
  font-size: 14px;
  margin: 0 0 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.order-quick-info p {
  font-size: 14px;
  color: #f56c6c;
  font-weight: bold;
  margin: 0;
}
</style>
