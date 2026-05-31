<template>
  <div class="admin-categories">
    <h1 class="page-title">分类管理</h1>
    
    <div class="toolbar">
      <el-button type="primary" @click="showAddDialog = true">
        <el-icon><Plus /></el-icon>
        添加分类
      </el-button>
    </div>

    <el-table :data="categories" border style="width: 100%; margin-top: 16px;">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="icon" label="图标" width="80">
        <template #default="{ row }">
          <span style="font-size: 24px;">{{ row.icon }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="name" label="分类名称" width="150" />
      <el-table-column prop="description" label="描述" min-width="200" />
      <el-table-column prop="sort_order" label="排序" width="100" />
      <el-table-column prop="created_at" label="创建时间" width="180">
        <template #default="{ row }">
          {{ formatDate(row.created_at) }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button size="small" @click="handleEdit(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="showAddDialog" title="添加分类" width="500px">
      <el-form :model="addForm" label-width="80px">
        <el-form-item label="分类名称">
          <el-input v-model="addForm.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="图标">
          <el-input v-model="addForm.icon" placeholder="如: 📱, 📚 等emoji" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="addForm.description" type="textarea" :rows="3" placeholder="分类描述" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="addForm.sort_order" :min="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleAdd">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="showEditDialog" title="编辑分类" width="500px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="分类名称">
          <el-input v-model="editForm.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="图标">
          <el-input v-model="editForm.icon" placeholder="如: 📱, 📚 等emoji" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="editForm.description" type="textarea" :rows="3" placeholder="分类描述" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="editForm.sort_order" :min="0" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleEditSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import api from '../../api'

const categories = ref([])
const showAddDialog = ref(false)
const showEditDialog = ref(false)
const saving = ref(false)
const editingId = ref(null)

const addForm = reactive({
  name: '',
  icon: '',
  description: '',
  sort_order: 0
})

const editForm = reactive({
  name: '',
  icon: '',
  description: '',
  sort_order: 0
})

const fetchCategories = async () => {
  try {
    const res = await api.admin.categories()
    if (res.success) {
      categories.value = res.data
    }
  } catch (e) {}
}

const handleAdd = async () => {
  if (!addForm.name) {
    ElMessage.warning('请输入分类名称')
    return
  }
  saving.value = true
  try {
    const res = await api.admin.createCategory(addForm)
    if (res.success) {
      ElMessage.success('添加成功')
      showAddDialog.value = false
      Object.assign(addForm, { name: '', icon: '', description: '', sort_order: 0 })
      fetchCategories()
    } else {
      ElMessage.error(res.message || '添加失败')
    }
  } catch (e) {
    ElMessage.error('添加失败')
  }
  saving.value = false
}

const handleEdit = (row) => {
  editingId.value = row.id
  Object.assign(editForm, {
    name: row.name,
    icon: row.icon,
    description: row.description,
    sort_order: row.sort_order
  })
  showEditDialog.value = true
}

const handleEditSave = async () => {
  if (!editForm.name) {
    ElMessage.warning('请输入分类名称')
    return
  }
  saving.value = true
  try {
    const res = await api.admin.updateCategory(editingId.value, editForm)
    if (res.success) {
      ElMessage.success('保存成功')
      showEditDialog.value = false
      fetchCategories()
    } else {
      ElMessage.error(res.message || '保存失败')
    }
  } catch (e) {
    ElMessage.error('保存失败')
  }
  saving.value = false
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除分类 "${row.name}" 吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    const res = await api.admin.deleteCategory(row.id)
    if (res.success) {
      ElMessage.success('删除成功')
      fetchCategories()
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
  fetchCategories()
})
</script>

<style scoped>
.page-title {
  font-size: 24px;
  margin-bottom: 20px;
  color: #333;
}
</style>
