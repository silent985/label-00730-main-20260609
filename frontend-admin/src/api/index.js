import axios from 'axios'

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || '/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 设置认证 token
export const setAuthToken = (token) => {
  if (token) {
    api.defaults.headers.common['Authorization'] = `Bearer ${token}`
    localStorage.setItem('admin_token', token)
  } else {
    delete api.defaults.headers.common['Authorization']
    localStorage.removeItem('admin_token')
  }
}

// 初始化时从 localStorage 恢复 token
const savedToken = localStorage.getItem('admin_token')
if (savedToken) {
  api.defaults.headers.common['Authorization'] = `Bearer ${savedToken}`
}

// 请求拦截器 - 确保每次请求都携带最新的 token
api.interceptors.request.use(
  (config) => {
    // 从 localStorage 读取作为备份
    const token = localStorage.getItem('admin_token')
    if (token && !config.headers['Authorization']) {
      config.headers['Authorization'] = `Bearer ${token}`
    }
    console.log('Request:', config.url, 'Auth:', config.headers['Authorization'] ? 'Yes' : 'No')
    return config
  },
  (error) => Promise.reject(error)
)

// 响应拦截器
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    // 只有在非登录接口返回401/403时才清除token并跳转
    const isLoginRequest = error.config?.url?.includes('/auth/login')
    if (!isLoginRequest && (error.response?.status === 401 || error.response?.status === 403)) {
      delete api.defaults.headers.common['Authorization']
      localStorage.removeItem('admin_token')
      localStorage.removeItem('admin_user')
      setTimeout(() => {
        window.location.href = '/login'
      }, 100)
    }
    return Promise.reject(error.response?.data || error)
  }
)

// 认证
export const authApi = {
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me')
}

// 统计
export const statsApi = {
  getStats: () => api.get('/admin/stats')
}

// 用户管理
export const userApi = {
  getUsers: (params) => api.get('/admin/users', { params }),
  updateUser: (id, data) => api.put(`/admin/users/${id}`, data),
  deleteUser: (id) => api.delete(`/admin/users/${id}`)
}

// 游戏管理
export const gameApi = {
  getGames: (params) => api.get('/admin/games', { params }),
  createGame: (data) => api.post('/admin/games', data),
  updateGame: (id, data) => api.put(`/admin/games/${id}`, data),
  deleteGame: (id) => api.delete(`/admin/games/${id}`),
  uploadImage: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/admin/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}

// 订单管理
export const orderApi = {
  getOrders: (params) => api.get('/admin/orders', { params }),
  updateOrder: (id, data) => api.put(`/admin/orders/${id}`, data),
  cancelOrder: (id) => api.post(`/admin/orders/${id}/cancel`)
}

// 日志
export const logApi = {
  getLogs: (params) => api.get('/admin/logs', { params })
}

export default api
