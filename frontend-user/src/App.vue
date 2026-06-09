<template>
  <div class="min-h-screen flex flex-col">
    <!-- 导航栏 -->
    <nav class="sticky top-0 z-50 glass-card border-b border-white/10">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex items-center justify-between h-16">
          <!-- Logo -->
          <router-link to="/" class="flex items-center space-x-3">
            <div class="w-10 h-10 bg-gradient-to-br from-cyan-400 to-blue-600 rounded-lg flex items-center justify-center">
              <svg class="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 5v2m0 4v2m0 4v2M5 5a2 2 0 00-2 2v3a2 2 0 110 4v3a2 2 0 002 2h14a2 2 0 002-2v-3a2 2 0 110-4V7a2 2 0 00-2-2H5z" />
              </svg>
            </div>
            <span class="text-xl font-bold bg-gradient-to-r from-cyan-400 to-blue-500 bg-clip-text text-transparent">
              游戏商城
            </span>
          </router-link>

          <!-- 导航链接 -->
          <div class="hidden md:flex items-center space-x-6">
            <router-link to="/" class="nav-link">首页</router-link>
            <router-link to="/games" class="nav-link">游戏库</router-link>
            <router-link to="/cart" class="nav-link relative">
              购物车
              <span v-if="cartStore.count > 0" 
                    class="absolute -top-2 -right-4 min-w-5 h-5 px-1 bg-red-500 rounded-full text-xs text-white font-medium flex items-center justify-center">
                {{ cartStore.count }}
              </span>
            </router-link>
          </div>

          <!-- 用户区域 -->
          <div class="flex items-center space-x-4">
            <template v-if="userStore.isLoggedIn">
              <router-link to="/orders" class="nav-link">我的订单</router-link>
              <div class="flex items-center space-x-3">
                <div class="relative group">
                  <button class="flex items-center space-x-2 px-3 py-2 rounded-lg hover:bg-white/5">
                    <div class="w-8 h-8 bg-gradient-to-br from-cyan-400 to-blue-600 rounded-full flex items-center justify-center">
                      <span class="text-white text-sm font-semibold">
                        {{ userStore.user.nickname?.charAt(0) || 'U' }}
                      </span>
                    </div>
                    <span class="text-slate-300">{{ userStore.user.nickname }}</span>
                  </button>
                  <div class="absolute right-0 mt-2 w-48 glass-card py-2 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200">
                    <button @click="handleLogout" class="w-full px-4 py-2 text-left text-slate-300 hover:bg-white/5 hover:text-white">
                      退出登录
                    </button>
                  </div>
                </div>
              </div>
            </template>
            <template v-else>
              <router-link to="/login" class="btn-cyber-outline text-sm py-2 px-4">登录</router-link>
              <router-link to="/register" class="btn-cyber text-sm py-2 px-4">注册</router-link>
            </template>
          </div>
        </div>
      </div>
    </nav>

    <!-- 主内容区 -->
    <main class="flex-1">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <!-- 页脚 -->
    <footer class="glass-card border-t border-white/10 mt-auto">
      <div class="max-w-7xl mx-auto px-4 py-8">
        <div class="text-center text-slate-400">
          <p>© 2024 游戏商城 - 正版游戏购买平台</p>
        </div>
      </div>
    </footer>

    <!-- Toast通知 -->
    <transition name="slide">
      <div v-if="toast.show" :class="['toast', `toast-${toast.type}`]">
        {{ toast.message }}
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, provide } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from './stores/user'
import { useCartStore } from './stores/cart'

const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()

// Toast通知
const toast = ref({
  show: false,
  message: '',
  type: 'info'
})

const showToast = (message, type = 'info') => {
  toast.value = { show: true, message, type }
  setTimeout(() => {
    toast.value.show = false
  }, 3000)
}

provide('showToast', showToast)

// 退出登录
const handleLogout = () => {
  userStore.logout()
  cartStore.clearCart()
  showToast('已退出登录', 'info')
  router.push('/')
}

// 初始化
userStore.init()
</script>

<style scoped>
.nav-link {
  @apply text-slate-300 hover:text-cyan-400 transition-colors duration-200;
}

.router-link-active.nav-link {
  @apply text-cyan-400;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.slide-enter-active,
.slide-leave-active {
  transition: all 0.3s ease;
}

.slide-enter-from {
  transform: translateX(100%);
  opacity: 0;
}

.slide-leave-to {
  transform: translateX(100%);
  opacity: 0;
}
</style>
