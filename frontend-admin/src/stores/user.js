import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi, setAuthToken } from '../api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(null)
  
  const isLoggedIn = computed(() => !!token.value && !!user.value)
  const isAdmin = computed(() => user.value?.role === 'admin')
  
  const init = () => {
    // 如果已经有 token，不需要重新加载
    if (token.value && user.value) {
      return
    }
    const savedToken = localStorage.getItem('admin_token')
    const savedUser = localStorage.getItem('admin_user')
    if (savedToken && savedUser) {
      try {
        token.value = savedToken
        user.value = JSON.parse(savedUser)
        // 确保 axios 也有这个 token
        setAuthToken(savedToken)
      } catch (e) {
        // JSON 解析失败，清除无效数据
        setAuthToken(null)
        localStorage.removeItem('admin_user')
      }
    }
  }
  
  const login = async (username, password) => {
    const res = await authApi.login({ username, password })
    
    // 验证是否为管理员
    if (res.user.role !== 'admin') {
      throw { detail: '权限不足，需要管理员账户' }
    }
    
    // 保存 token 到 axios 和 localStorage
    token.value = res.access_token
    user.value = res.user
    setAuthToken(res.access_token)
    localStorage.setItem('admin_user', JSON.stringify(res.user))
    
    return res
  }
  
  const logout = () => {
    token.value = null
    user.value = null
    setAuthToken(null)
    localStorage.removeItem('admin_user')
  }
  
  return {
    user,
    token,
    isLoggedIn,
    isAdmin,
    init,
    login,
    logout
  }
})
