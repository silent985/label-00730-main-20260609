<template>
  <div class="min-h-[80vh] flex items-center justify-center px-4">
    <div class="w-full max-w-md">
      <!-- 注册卡片 -->
      <div class="glass-card p-8">
        <!-- 标题 -->
        <div class="text-center mb-8">
          <div class="w-16 h-16 mx-auto mb-4 bg-gradient-to-br from-cyan-400 to-blue-600 rounded-xl flex items-center justify-center">
            <svg class="w-8 h-8 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z" />
            </svg>
          </div>
          <h1 class="text-2xl font-bold text-white">创建账户</h1>
          <p class="text-slate-400 mt-2">注册游戏商城账户</p>
        </div>

        <!-- 注册表单 -->
        <form @submit.prevent="handleRegister" class="space-y-5">
          <div>
            <label class="block text-sm font-medium text-slate-300 mb-2">用户名</label>
            <input 
              v-model="form.username"
              type="text" 
              placeholder="请输入用户名（3-20个字符）"
              class="input-cyber"
              required
              minlength="3"
              maxlength="20"
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-slate-300 mb-2">邮箱</label>
            <input 
              v-model="form.email"
              type="email" 
              placeholder="请输入邮箱"
              class="input-cyber"
              required
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-slate-300 mb-2">昵称</label>
            <input 
              v-model="form.nickname"
              type="text" 
              placeholder="请输入昵称（选填）"
              class="input-cyber"
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-slate-300 mb-2">密码</label>
            <input 
              v-model="form.password"
              type="password" 
              placeholder="请输入密码（至少6位）"
              class="input-cyber"
              required
              minlength="6"
            />
          </div>

          <div>
            <label class="block text-sm font-medium text-slate-300 mb-2">确认密码</label>
            <input 
              v-model="form.confirmPassword"
              type="password" 
              placeholder="请再次输入密码"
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
            <span>{{ loading ? '注册中...' : '注册' }}</span>
          </button>
        </form>

        <!-- 登录链接 -->
        <div class="mt-6 text-center">
          <span class="text-slate-400">已有账户？</span>
          <router-link to="/login" class="text-cyan-400 hover:text-cyan-300 ml-1">
            立即登录
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, inject } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()
const showToast = inject('showToast')

const form = ref({
  username: '',
  email: '',
  nickname: '',
  password: '',
  confirmPassword: ''
})
const loading = ref(false)
const error = ref('')

const handleRegister = async () => {
  error.value = ''
  
  // 验证密码
  if (form.value.password !== form.value.confirmPassword) {
    error.value = '两次输入的密码不一致'
    return
  }
  
  loading.value = true
  
  try {
    await userStore.register({
      username: form.value.username,
      email: form.value.email,
      password: form.value.password,
      nickname: form.value.nickname || '游戏玩家'
    })
    showToast('注册成功', 'success')
    router.push('/')
  } catch (e) {
    error.value = e.detail || '注册失败，请稍后重试'
  } finally {
    loading.value = false
  }
}
</script>
