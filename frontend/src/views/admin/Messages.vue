<template>
  <div class="admin-messages">
    <h1 class="page-title">消息管理</h1>
    
    <el-table :data="messages" border style="width: 100%; margin-top: 16px;">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="sender_name" label="发送者" width="120" />
      <el-table-column prop="receiver_name" label="接收者" width="120" />
      <el-table-column prop="product_title" label="关联商品" min-width="150" show-overflow-tooltip />
      <el-table-column prop="content" label="消息内容" min-width="200" show-overflow-tooltip />
      <el-table-column prop="is_read" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_read ? 'info' : 'success'">
            {{ row.is_read ? '已读' : '未读' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="发送时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
    </el-table>

    <el-pagination
      v-model:current-page="currentPage"
      :page-size="pageSize"
      :total="total"
      layout="total, prev, pager, next"
      style="margin-top: 20px; justify-content: flex-end;"
      @current-change="fetchMessages"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'

const messages = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)

const fetchMessages = async () => {
  try {
    const res = await api.admin.messages({
      page: currentPage.value,
      per_page: pageSize.value
    })
    if (res.success) {
      messages.value = res.data
      total.value = res.total
    }
  } catch (e) {}
}

const formatDate = (date) => {
  if (!date) return ''
  return new Date(date).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchMessages()
})
</script>

<style scoped>
.page-title {
  font-size: 24px;
  margin-bottom: 20px;
  color: #333;
}
</style>
