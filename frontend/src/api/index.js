import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  timeout: 10000,
  withCredentials: true
})

api.interceptors.response.use(
  response => response.data,
  error => {
    return Promise.reject(error)
  }
)

export default {
  auth: {
    register: (data) => api.post('/auth/register', data),
    login: (data) => api.post('/auth/login', data),
    logout: () => api.post('/auth/logout'),
    current: () => api.get('/auth/current')
  },
  categories: {
    list: () => api.get('/categories')
  },
  products: {
    list: (params) => api.get('/products', { params }),
    detail: (id) => api.get(`/products/${id}`),
    create: (data) => api.post('/products', data),
    update: (id, data) => api.put(`/products/${id}`, data),
    delete: (id) => api.delete(`/products/${id}`),
    my: (params) => api.get('/user/products', { params }),
    reviews: (id, params) => api.get(`/products/${id}/reviews`, { params }),
    createReview: (id, data) => api.post(`/products/${id}/reviews`, data)
  },
  upload: {
    image: (file) => {
      const formData = new FormData()
      formData.append('file', file)
      return api.post('/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      })
    }
  },
  orders: {
    create: (data) => api.post('/orders', data),
    detail: (id) => api.get(`/orders/${id}`),
    pay: (id) => api.post(`/orders/${id}/pay`),
    cancel: (id) => api.post(`/orders/${id}/cancel`),
    confirm: (id) => api.post(`/orders/${id}/confirm`),
    my: (params) => api.get('/user/orders', { params })
  },
  user: {
    profile: () => api.get('/user/profile'),
    updateProfile: (data) => api.put('/user/profile', data)
  },
  favorites: {
    list: () => api.get('/favorites'),
    toggle: (id) => api.post(`/favorites/${id}`),
    check: (id) => api.get(`/favorites/${id}/check`)
  },
  messages: {
    list: (params) => api.get('/messages', { params }),
    send: (data) => api.post('/messages', data)
  },
  admin: {
    stats: () => api.get('/admin/stats'),
    users: (params) => api.get('/admin/users', { params }),
    updateUserStatus: (id, data) => api.put(`/admin/users/${id}/status`, data),
    products: (params) => api.get('/admin/products', { params }),
    categories: () => api.get('/admin/categories'),
    createCategory: (data) => api.post('/admin/categories', data),
    updateCategory: (id, data) => api.put(`/admin/categories/${id}`, data),
    deleteCategory: (id) => api.delete(`/admin/categories/${id}`),
    messages: (params) => api.get('/admin/messages', { params })
  }
}
