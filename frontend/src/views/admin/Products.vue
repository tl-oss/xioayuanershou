<template>
  <div class="admin-products">
    <h1 class="page-title">商品管理</h1>
    
    <div class="toolbar">
      <el-input
        v-model="searchKeyword"
        placeholder="搜索商品/卖家"
        style="width: 300px"
        @keyup.enter="fetchProducts"
      >
        <template #append>
          <el-button @click="fetchProducts">
            <el-icon><Search /></el-icon>
          </el-button>
        </template>
      </el-input>
      <el-select v-model="statusFilter" placeholder="状态筛选" style="width: 150px" @change="fetchProducts">
        <el-option label="全部" value="" />
        <el-option label="出售中" value="on_sale" />
        <el-option label="已售出" value="sold" />
        <el-option label="已下架" value="off_shelf" />
      </el-select>
    </div>

    <el-table :data="products" border style="width: 100%; margin-top: 16px;">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="title" label="商品标题" min-width="200" show-overflow-tooltip />
      <el-table-column prop="price" label="价格" width="100">
        <template #default="{ row }">
          <span style="color: #f56c6c; font-weight: bold;">¥{{ row.price }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="category_name" label="分类" width="100" />
      <el-table-column prop="seller_name" label="卖家" width="100" />
      <el-table-column prop="view_count" label="浏览量" width="100" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="getStatusType(row.status)">
            {{ getStatusText(row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="发布时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push(`/product/${row.id}`)">查看</el-button>
          <el-button
            size="small"
            :type="row.status === 'on_sale' ? 'warning' : 'success'"
            @click="toggleStatus(row)"
          >
            {{ row.status === 'on_sale' ? '下架' : '上架' }}
          </el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="currentPage"
      :page-size="pageSize"
      :total="total"
      layout="total, prev, pager, next"
      style="margin-top: 20px; justify-content: flex-end;"
      @current-change="fetchProducts"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../../api'

const products = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const searchKeyword = ref('')
const statusFilter = ref('')

const statusMap = {
  on_sale: '出售中',
  sold: '已售出',
  off_shelf: '已下架',
  pending: '审核中'
}

const getStatusType = (status) => {
  const map = {
    on_sale: 'success',
    sold: 'info',
    off_shelf: 'danger',
    pending: 'warning'
  }
  return map[status] || 'info'
}

const getStatusText = (status) => statusMap[status] || status

const fetchProducts = async () => {
  try {
    const res = await api.admin.products({
      page: currentPage.value,
      per_page: pageSize.value,
      keyword: searchKeyword.value,
      status: statusFilter.value
    })
    if (res.success) {
      products.value = res.data
      total.value = res.total
    }
  } catch (e) {}
}

const toggleStatus = async (row) => {
  try {
    const newStatus = row.status === 'on_sale' ? 'off_shelf' : 'on_sale'
    const res = await api.products.update(row.id, { status: newStatus })
    if (res.success) {
      ElMessage.success('操作成功')
      fetchProducts()
    } else {
      ElMessage.error(res.message || '操作失败')
    }
  } catch (e) {}
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除商品 "${row.title}" 吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    const res = await api.products.delete(row.id)
    if (res.success) {
      ElMessage.success('删除成功')
      fetchProducts()
    } else {
      ElMessage.error(res.message || '删除失败')
    }
  } catch (e) {}
}

const formatDate = (date) => {
  if (!date) return ''
  return new Date(date).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchProducts()
})
</script>

<style scoped>
.page-title {
  font-size: 24px;
  margin-bottom: 20px;
  color: #333;
}

.toolbar {
  display: flex;
  gap: 16px;
}
</style>
