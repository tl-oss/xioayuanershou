<template>
  <div class="publish-page">
    <Header />
    
    <main class="main-content">
      <div class="container">
        <div class="publish-card">
          <h1 class="page-title">发布商品</h1>
          
          <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
            <el-form-item label="商品标题" prop="title">
              <el-input v-model="form.title" placeholder="请输入商品标题（最多50字）" maxlength="50" show-word-limit />
            </el-form-item>

            <el-form-item label="商品分类" prop="category_id">
              <el-select v-model="form.category_id" placeholder="请选择分类" style="width: 200px">
                <el-option v-for="cat in categories" :key="cat.id" :label="cat.name" :value="cat.id" />
              </el-select>
            </el-form-item>

            <el-form-item label="商品价格" prop="price">
              <el-input-number v-model="form.price" :min="0" :precision="2" placeholder="售价" />
              <span style="margin: 0 16px; color: #999;">原价：</span>
              <el-input-number v-model="form.original_price" :min="0" :precision="2" placeholder="原价（选填）" />
            </el-form-item>

            <el-form-item label="商品成色" prop="condition">
              <el-radio-group v-model="form.condition">
                <el-radio value="new">全新</el-radio>
                <el-radio value="like_new">99新</el-radio>
                <el-radio value="good">9成新</el-radio>
                <el-radio value="fair">8成新</el-radio>
                <el-radio value="poor">较旧</el-radio>
              </el-radio-group>
            </el-form-item>

            <el-form-item label="商品图片">
              <div class="image-uploader">
                <div v-for="(img, idx) in form.images" :key="idx" class="image-item">
                  <img :src="img">
                  <el-button type="danger" size="small" circle @click="removeImage(idx)">
                    <el-icon><Close /></el-icon>
                  </el-button>
                </div>
                <div v-if="form.images.length < 6" class="upload-placeholder" @click="triggerUpload">
                  <el-icon v-if="!uploading"><Plus /></el-icon>
                  <el-icon v-else class="is-loading"><Loading /></el-icon>
                  <span>{{ uploading ? '上传中...' : '添加图片' }}</span>
                  <input ref="fileInput" type="file" accept="image/png,image/jpeg,image/gif,image/webp" @change="handleImageUpload" multiple style="display: none;">
                </div>
              </div>
              <div class="tip">最多上传6张图片，支持 jpg/png/gif/webp 格式</div>
            </el-form-item>

            <el-form-item label="商品描述" prop="description">
              <el-input v-model="form.description" type="textarea" :rows="6" placeholder="请详细描述商品的使用情况、购买时间、瑕疵等信息" />
            </el-form-item>

            <el-form-item label="交易地点">
              <el-input v-model="form.location" placeholder="如：1号宿舍楼、图书馆门口等" />
            </el-form-item>

            <el-form-item label="联系方式" prop="contact_info">
              <el-input v-model="form.contact_info" placeholder="微信号/手机号/QQ号等，方便买家联系" />
            </el-form-item>

            <el-form-item>
              <el-button type="primary" size="large" :loading="loading" @click="handleSubmit">
                发布商品
              </el-button>
              <el-button size="large" @click="$router.back()">
                取消
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import api from '../api'
import Header from '../components/Header.vue'

const router = useRouter()
const formRef = ref(null)
const fileInput = ref(null)
const loading = ref(false)
const uploading = ref(false)
const categories = ref([])
const form = reactive({
  title: '',
  category_id: null,
  price: 0,
  original_price: null,
  condition: 'good',
  images: [],
  description: '',
  location: '',
  contact_info: ''
})

const rules = {
  title: [{ required: true, message: '请输入商品标题', trigger: 'blur' }],
  category_id: [{ required: true, message: '请选择商品分类', trigger: 'change' }],
  price: [{ required: true, message: '请输入商品价格', trigger: 'blur' }],
  description: [{ required: true, message: '请输入商品描述', trigger: 'blur' }],
  contact_info: [{ required: true, message: '请输入联系方式', trigger: 'blur' }]
}

const fetchCategories = async () => {
  try {
    const res = await api.categories.list()
    if (res.success) {
      categories.value = res.data
    }
  } catch (e) {}
}

const triggerUpload = () => {
  fileInput.value.click()
}

const handleImageUpload = async (e) => {
  const files = e.target.files
  if (form.images.length + files.length > 6) {
    ElMessage.warning('最多上传6张图片')
    return
  }
  
  uploading.value = true
  for (let file of files) {
    try {
      const res = await api.upload.image(file)
      if (res.success) {
        form.images.push(res.url)
      } else {
        ElMessage.error(res.message || '图片上传失败')
      }
    } catch (err) {
      ElMessage.error('图片上传失败')
    }
  }
  uploading.value = false
  e.target.value = ''
}

const removeImage = (idx) => {
  form.images.splice(idx, 1)
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      loading.value = true
      try {
        const res = await api.products.create(form)
        if (res.success) {
          ElMessage.success('发布成功')
          router.push('/profile')
        } else {
          ElMessage.error(res.message || '发布失败')
        }
      } catch (e) {
        ElMessage.error('发布失败，请先登录')
        router.push('/login')
      } finally {
        loading.value = false
      }
    }
  })
}

onMounted(() => {
  fetchCategories()
})
</script>

<style scoped>
.main-content {
  padding: 24px 0;
}

.publish-card {
  max-width: 800px;
  margin: 0 auto;
  background: white;
  border-radius: 12px;
  padding: 40px;
}

.page-title {
  font-size: 24px;
  margin-bottom: 32px;
  text-align: center;
  color: #333;
}

.image-uploader {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.image-item {
  position: relative;
  width: 120px;
  height: 120px;
  border-radius: 8px;
  overflow: hidden;
}

.image-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-item .el-button {
  position: absolute;
  top: 4px;
  right: 4px;
}

.upload-placeholder {
  width: 120px;
  height: 120px;
  border: 2px dashed #dcdfe6;
  border-radius: 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  color: #999;
  transition: all 0.2s;
}

.upload-placeholder:hover {
  border-color: #409eff;
  color: #409eff;
}

.upload-placeholder .el-icon {
  font-size: 28px;
  margin-bottom: 4px;
}

.tip {
  font-size: 12px;
  color: #999;
  margin-top: 8px;
}
</style>
