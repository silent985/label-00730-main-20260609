<template>
  <div class="min-h-[80vh] flex items-center justify-center px-4">
    <div class="w-full max-w-md">
      <!-- 登录卡片 -->
      <div class="glass-card p-8">
        <!-- 标题 -->
        <div class="text-center mb-8">
          <div class="w-16 h-16 mx-auto mb-4 bg-gradient-to-br from-cyan-400 to-blue-600 rounded-xl flex items-center justify-center">
            <svg class="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 5v2m0 4v2m0 4v2M5 5a2 2 0 00-2 2v3a2 2 0 110 4v3a2 2 0 002 2h14a2 2 0 002-2v-3a2 2 0 110-4V7a2 2 0 00-2-2H5z" />
            </svg>
          </div>
          <h1 class="text-2xl font-bold text-white">欢迎回来</h1>
          <p class="text-slate-400 mt-2">登录您的游戏商城账户</p>
        </div>

        <!-- 登录表单 -->
        <form @submit.prevent="handleLogin" class="space-y-6">
          <div>
            <label class="block text-sm font-medium text-slate-300 mb-2">用户名</label>
            <input 
              v-model="form.username"
              type="text" 
              placeholder="请输入用户名"
              class="input-cyber"
              required
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-slate-300 mb-2">密码</label>
            <input 
              v-model="form.password"
              type="password" 
              placeholder="请输入密码"
              class="input-cyber"
              required
            />
          </div>

          <!-- 错误提示 -->
          <div v-if="error" class="p-3 bg-red-500/20 border border-red-500/30 rounded-lg text-red-400 text-sm">
            {{ error }}
          </div>

          <button 
            type="submit"
            :disabled="loading"
            class="w-full btn-cyber flex items-center justify-center gap-2"
          >
            <span v-if="loading" class="loading-spinner"></span>
            <span>{{ loading ? '登录中...' : '登录' }}</span>
          </button>
        </form>

        <!-- 注册链接 -->
        <div class="mt-6 text-center">
          <span class="text-slate-400">还没有账户？</span>
          <router-link to="/register" class="text-cyan-400 hover:text-cyan-300 ml-1">
            立即注册
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, inject } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'
import { useCartStore } from '../stores/cart'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()
const cartStore = useCartStore()
const showToast = inject('showToast')

const form = ref({
  username: '',
  password: ''
})
const loading = ref(false)
const error = ref('')

const handleLogin = async () => {
  error.value = ''
  loading.value = true
  
  try {
    await userStore.login(form.value.username, form.value.password)
    showToast('登录成功', 'success')
    
    // 加载购物车
    cartStore.fetchCart()
    
    // 跳转
    const redirect = route.query.redirect || '/'
    router.push(redirect)
  } catch (e) {
    error.value = e.detail || '登录失败，请检查用户名和密码'
  } finally {
    loading.value = false
  }
}
</script>
