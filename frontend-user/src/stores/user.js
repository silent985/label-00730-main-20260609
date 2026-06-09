import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi, setAuthToken } from '../api'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(null)
  
  const isLoggedIn = computed(() => !!token.value && !!user.value)
  
  // 初始化
  const init = () => {
    // 如果已经有 token，不需要重新加载
    if (token.value && user.value) {
      return
    }
    const savedToken = localStorage.getItem('token')
    const savedUser = localStorage.getItem('user')
    if (savedToken && savedUser) {
      try {
        token.value = savedToken
        user.value = JSON.parse(savedUser)
        // 确保 axios 也有这个 token
        setAuthToken(savedToken)
      } catch (e) {
        // JSON 解析失败，清除无效数据
        setAuthToken(null)
        localStorage.removeItem('user')
      }
    }
  }
  
  // 登录
  const login = async (username, password) => {
    const res = await authApi.login({ username, password })
    token.value = res.access_token
    user.value = res.user
    setAuthToken(res.access_token)
    localStorage.setItem('user', JSON.stringify(res.user))
    return res
  }
  
  // 注册
  const register = async (data) => {
    const res = await authApi.register(data)
    token.value = res.access_token
    user.value = res.user
    setAuthToken(res.access_token)
    localStorage.setItem('user', JSON.stringify(res.user))
    return res
  }
  
  // 退出登录
  const logout = () => {
    token.value = null
    user.value = null
    setAuthToken(null)
    localStorage.removeItem('user')
  }
  
  // 刷新用户信息
  const refreshUser = async () => {
    if (!token.value) return
    try {
      const res = await authApi.getMe()
      user.value = res
      localStorage.setItem('user', JSON.stringify(res))
    } catch (e) {
      logout()
    }
  }
  
  return {
    user,
    token,
    isLoggedIn,
    init,
    login,
    register,
    logout,
    refreshUser
  }
})
