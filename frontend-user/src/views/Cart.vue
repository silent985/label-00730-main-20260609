<template>
  <div class="py-8 px-4">
    <div class="max-w-5xl mx-auto">
      <!-- 页面标题 -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-white mb-2">购物车</h1>
        <p class="text-slate-400">管理您的购物车商品</p>
      </div>

      <!-- 加载中 -->
      <div v-if="cartStore.loading && !initialized" class="space-y-4">
        <div v-for="i in 3" :key="i" class="glass-card p-4 animate-pulse flex gap-4">
          <div class="w-32 h-20 bg-slate-700 rounded"></div>
          <div class="flex-1 space-y-2">
            <div class="h-4 bg-slate-700 rounded w-1/2"></div>
            <div class="h-4 bg-slate-700 rounded w-1/4"></div>
          </div>
        </div>
      </div>

      <!-- 空购物车 -->
      <div v-else-if="cartStore.items.length === 0" class="text-center py-20 glass-card">
        <svg class="w-20 h-20 mx-auto text-slate-600 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
        </svg>
        <p class="text-slate-400 mb-6">购物车空空如也</p>
        <router-link to="/games" class="btn-cyber">去选购游戏</router-link>
      </div>

      <!-- 购物车列表 -->
      <div v-else class="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <!-- 商品列表 -->
        <div class="lg:col-span-2 space-y-4">
          <div 
            v-for="item in cartStore.items" 
            :key="item.id"
            class="glass-card p-4 flex gap-4 group"
          >
            <!-- 游戏封面 -->
            <router-link :to="`/game/${item.game_id}`" class="shrink-0">
              <img 
                :src="item.game?.cover_image" 
                :alt="item.game?.name"
                class="w-32 h-20 object-cover rounded-lg"
              />
            </router-link>

            <!-- 游戏信息 -->
            <div class="flex-1 min-w-0">
              <router-link :to="`/game/${item.game_id}`">
                <h3 class="font-semibold text-white hover:text-cyan-400 transition-colors truncate">
                  {{ item.game?.name }}
                </h3>
              </router-link>
              <p class="text-sm text-slate-400 mt-1">{{ item.game?.category }}</p>
              
              <!-- 数量控制 -->
              <div class="flex items-center gap-3 mt-2">
                <button 
                  @click="updateQuantity(item.id, item.quantity - 1)"
                  :disabled="item.quantity <= 1"
                  class="w-8 h-8 glass-card flex items-center justify-center hover:bg-white/10 disabled:opacity-50"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 12H4" />
                  </svg>
                </button>
                <span class="text-white w-8 text-center">{{ item.quantity }}</span>
                <button 
                  @click="updateQuantity(item.id, item.quantity + 1)"
                  class="w-8 h-8 glass-card flex items-center justify-center hover:bg-white/10"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
                  </svg>
                </button>
              </div>
            </div>

            <!-- 价格和删除 -->
            <div class="shrink-0 flex flex-col items-end justify-between">
              <div class="text-right">
                <div class="price-tag text-lg">
                  ¥{{ ((item.game?.price || 0) * item.quantity / 100).toFixed(2) }}
                </div>
                <div class="text-sm text-slate-400">
                  单价: ¥{{ ((item.game?.price || 0) / 100).toFixed(2) }}
                </div>
              </div>
              <!-- 删除按钮 -->
              <button 
                @click="removeItem(item.id)"
                class="p-1.5 text-slate-500 hover:text-red-400 hover:bg-red-400/10 rounded transition-all"
                title="移除"
              >
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                </svg>
              </button>
            </div>
          </div>
        </div>

        <!-- 结算区域 -->
        <div class="space-y-4">
          <div class="glass-card p-6 sticky top-24">
            <h2 class="text-xl font-semibold text-white mb-4">订单摘要</h2>
            
            <div class="space-y-3 mb-6">
              <div class="flex justify-between text-slate-400">
                <span>商品数量</span>
                <span>{{ cartStore.count }} 件</span>
              </div>
              <div class="flex justify-between text-slate-400">
                <span>商品总价</span>
                <span>¥{{ (cartStore.total / 100).toFixed(2) }}</span>
              </div>
              <div class="border-t border-white/10 pt-3">
                <div class="flex justify-between">
                  <span class="text-white font-semibold">应付金额</span>
                  <span class="text-2xl font-bold text-cyan-400">
                    ¥{{ (cartStore.total / 100).toFixed(2) }}
                  </span>
                </div>
              </div>
            </div>

            <!-- 支付方式选择 -->
            <div class="mb-4 space-y-2">
              <p class="text-sm text-slate-300 mb-2">支付方式</p>
              <label 
                class="flex items-center gap-3 p-3 rounded-lg cursor-pointer transition-all"
                :class="payNow ? 'bg-cyan-500/20 border border-cyan-500/50' : 'bg-slate-800/50 border border-transparent hover:bg-slate-700/50'"
              >
                <input type="radio" v-model="payNow" :value="true" class="hidden" />
                <div class="w-4 h-4 rounded-full border-2 flex items-center justify-center"
                     :class="payNow ? 'border-cyan-400' : 'border-slate-500'">
                  <div v-if="payNow" class="w-2 h-2 rounded-full bg-cyan-400"></div>
                </div>
                <div>
                  <span class="text-white">立即支付</span>
                  <p class="text-xs text-slate-400">立即完成支付</p>
                </div>
              </label>
              <label 
                class="flex items-center gap-3 p-3 rounded-lg cursor-pointer transition-all"
                :class="!payNow ? 'bg-cyan-500/20 border border-cyan-500/50' : 'bg-slate-800/50 border border-transparent hover:bg-slate-700/50'"
              >
                <input type="radio" v-model="payNow" :value="false" class="hidden" />
                <div class="w-4 h-4 rounded-full border-2 flex items-center justify-center"
                     :class="!payNow ? 'border-cyan-400' : 'border-slate-500'">
                  <div v-if="!payNow" class="w-2 h-2 rounded-full bg-cyan-400"></div>
                </div>
                <div>
                  <span class="text-white">稍后支付</span>
                  <p class="text-xs text-slate-400">先下单，稍后在订单中支付</p>
                </div>
              </label>
            </div>

            <button 
              @click="handleCheckout"
              :disabled="checkoutLoading || cartStore.items.length === 0"
              class="w-full btn-cyber flex items-center justify-center gap-2"
            >
              <span v-if="checkoutLoading" class="loading-spinner"></span>
              <span>{{ checkoutLoading ? '结算中...' : (payNow ? '立即支付' : '提交订单') }}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import { orderApi } from '../api'
import { useUserStore } from '../stores/user'
import { useCartStore } from '../stores/cart'

const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()
const showToast = inject('showToast')

const initialized = ref(false)
const checkoutLoading = ref(false)
const payNow = ref(true)

const updateQuantity = async (itemId, quantity) => {
  try {
    await cartStore.updateQuantity(itemId, quantity)
  } catch (e) {
    showToast(e.detail || '更新失败', 'error')
  }
}

const removeItem = async (itemId) => {
  try {
    await cartStore.removeItem(itemId)
    showToast('已从购物车移除', 'info')
  } catch (e) {
    showToast(e.detail || '删除失败', 'error')
  }
}

const handleCheckout = async () => {
  if (cartStore.items.length === 0) return
  
  checkoutLoading.value = true
  try {
    const cartItemIds = cartStore.items.map(item => item.id)
    await orderApi.createFromCart({
      cart_item_ids: cartItemIds,
      payment_method: payNow.value ? 'alipay' : 'pending'
    })
    showToast(payNow.value ? '支付成功，商品已自动发货！' : '下单成功，请尽快完成支付', 'success')
    cartStore.clearCart()
    userStore.refreshUser()
    router.push('/orders')
  } catch (e) {
    showToast(e.detail || '结算失败', 'error')
  } finally {
    checkoutLoading.value = false
  }
}

onMounted(async () => {
  await cartStore.fetchCart()
  initialized.value = true
})
</script>
