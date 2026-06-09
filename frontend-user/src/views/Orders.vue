<template>
  <div class="py-8 px-4">
    <div class="max-w-5xl mx-auto">
      <!-- 页面标题 -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-white mb-2">我的订单</h1>
        <p class="text-slate-400">查看和管理您的订单</p>
      </div>

      <!-- 状态筛选 -->
      <div class="flex gap-2 mb-6 overflow-x-auto pb-2">
        <button 
          v-for="tab in statusTabs" 
          :key="tab.value"
          @click="changeStatus(tab.value)"
          :class="[
            'px-4 py-2 rounded-lg text-sm font-medium whitespace-nowrap transition-all',
            status === tab.value 
              ? 'bg-cyan-500 text-white' 
              : 'glass-card text-slate-300 hover:bg-white/10'
          ]"
        >
          {{ tab.label }}
        </button>
      </div>

      <!-- 加载中 -->
      <div v-if="loading" class="space-y-4">
        <div v-for="i in 3" :key="i" class="glass-card p-6 animate-pulse">
          <div class="h-4 bg-slate-700 rounded w-1/4 mb-4"></div>
          <div class="h-20 bg-slate-700 rounded"></div>
        </div>
      </div>

      <!-- 空订单 -->
      <div v-else-if="orders.length === 0" class="text-center py-20 glass-card">
        <svg class="w-20 h-20 mx-auto text-slate-600 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
        </svg>
        <p class="text-slate-400 mb-6">暂无订单</p>
        <router-link to="/games" class="btn-cyber">去选购游戏</router-link>
      </div>

      <!-- 订单列表 -->
      <div v-else class="space-y-4">
        <div v-for="order in orders" :key="order.id" class="glass-card overflow-hidden">
          <!-- 订单头部 -->
          <div class="p-4 border-b border-white/10 flex items-center justify-between">
            <div class="flex items-center gap-4">
              <span class="text-slate-400 text-sm">订单号：</span>
              <span class="text-white font-mono">{{ order.order_no }}</span>
              <span :class="['badge', getStatusClass(order.status)]">
                {{ getStatusText(order.status) }}
              </span>
            </div>
            <span class="text-slate-400 text-sm">
              {{ formatDate(order.created_at) }}
            </span>
          </div>

          <!-- 订单商品 -->
          <div class="p-4">
            <div 
              v-for="item in order.items" 
              :key="item.id"
              class="flex items-center gap-4 py-2 border-b border-white/5 last:border-0"
            >
              <img 
                :src="item.game_cover" 
                :alt="item.game_name"
                class="w-20 h-12 object-cover rounded cursor-pointer hover:opacity-80 transition-opacity"
                @click="goToGameDetail(item.game_id)"
              />
              <div class="flex-1 min-w-0">
                <h4 
                  class="text-white truncate cursor-pointer hover:text-cyan-400 transition-colors"
                  @click="goToGameDetail(item.game_id)"
                >
                  {{ item.game_name }}
                </h4>
                <p class="text-sm text-slate-400">
                  ¥{{ (item.price / 100).toFixed(2) }} × {{ item.quantity }}
                </p>
              </div>
              <div class="flex items-center gap-3">
                <div class="text-cyan-400 font-semibold">
                  ¥{{ (item.price * item.quantity / 100).toFixed(2) }}
                </div>
                <template v-if="order.status === 'completed'">
                  <button 
                    v-if="!isGameReviewed(item.game_id)"
                    @click.stop="goToReview(item.game_id, order.id)"
                    class="px-3 py-1 text-sm bg-amber-500/20 text-amber-400 rounded-lg hover:bg-amber-500/30 transition-colors"
                  >
                    去评价
                  </button>
                  <span v-else class="px-3 py-1 text-sm text-slate-500">
                    已评价
                  </span>
                </template>
              </div>
            </div>
          </div>

          <!-- 订单底部 -->
          <div class="p-4 bg-slate-800/30 flex items-center justify-between">
            <div class="text-sm text-slate-400">
              共 {{ order.items.length }} 件商品
            </div>
            <div class="flex items-center gap-4">
              <div>
                <span class="text-slate-400">订单金额：</span>
                <span class="text-xl font-bold text-cyan-400">
                  ¥{{ (order.total_amount / 100).toFixed(2) }}
                </span>
              </div>
              <!-- 待支付订单 - 显示支付按钮 -->
              <button 
                v-if="order.status === 'pending'"
                @click="handlePay(order.id, order.total_amount)"
                :disabled="actionLoading === order.id"
                class="btn-cyber text-sm py-2 px-4"
              >
                {{ actionLoading === order.id ? '支付中...' : '立即支付' }}
              </button>
              <!-- 已发货订单 - 显示确认收货按钮 -->
              <button 
                v-if="order.status === 'shipped'"
                @click="handleConfirm(order.id)"
                :disabled="actionLoading === order.id"
                class="btn-cyber text-sm py-2 px-4"
              >
                {{ actionLoading === order.id ? '确认中...' : '确认收货' }}
              </button>
              <!-- 取消订单按钮（仅待支付状态可取消） -->
              <button 
                v-if="order.status === 'pending'"
                @click="handleCancel(order.id)"
                :disabled="actionLoading === order.id"
                class="btn-danger text-sm py-2 px-4"
              >
                {{ actionLoading === order.id ? '处理中...' : '取消订单' }}
              </button>
            </div>
          </div>
        </div>

        <!-- 分页 -->
        <div v-if="total > pageSize" class="flex justify-center mt-8">
          <div class="flex items-center gap-2">
            <button 
              @click="changePage(page - 1)" 
              :disabled="page <= 1"
              class="px-4 py-2 glass-card hover:bg-white/10 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              上一页
            </button>
            <span class="px-4 py-2 text-slate-400">
              第 {{ page }} / {{ Math.ceil(total / pageSize) }} 页
            </span>
            <button 
              @click="changePage(page + 1)" 
              :disabled="page >= Math.ceil(total / pageSize)"
              class="px-4 py-2 glass-card hover:bg-white/10 disabled:opacity-50 disabled:cursor-not-allowed"
            >
              下一页
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- 支付方式选择弹窗 -->
    <div v-if="showPayModal" class="modal-overlay" @click.self="closePayModal">
      <div class="modal-content max-w-md bg-slate-900 border border-slate-700/50 shadow-2xl rounded-xl overflow-hidden">
        <div class="p-5 border-b border-slate-700/50 bg-slate-800/50 backdrop-blur-sm flex justify-between items-center">
          <h3 class="text-xl font-bold text-white tracking-wide">
            Details
            <span class="text-sm font-normal text-slate-400 ml-2">支付详情</span>
          </h3>
          <button @click="closePayModal" class="text-slate-400 hover:text-white transition-colors">
            <svg class="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" /></svg>
          </button>
        </div>
        
        <div class="p-6 space-y-6">
          <!-- 订单金额 -->
          <div class="text-center py-4">
            <p class="text-slate-400 text-sm mb-1">应付金额</p>
            <p class="text-4xl font-bold text-cyan-400">
              <span class="text-2xl mr-1">¥</span>{{ (currentOrderAmount / 100).toFixed(2) }}
            </p>
          </div>

          <!-- 支付方式列表 -->
          <div class="space-y-3">
            <p class="text-sm text-slate-400 font-medium">选择支付方式</p>
            
            <!-- 支付宝 -->
            <div 
              @click="paymentMethod = 'alipay'"
              :class="['group relative p-4 rounded-xl cursor-pointer border transition-all duration-300 flex items-center gap-4', 
                paymentMethod === 'alipay' 
                  ? 'bg-blue-500/10 border-blue-500 shadow-[0_0_15px_rgba(59,130,246,0.3)]' 
                  : 'bg-slate-800/50 border-slate-700 hover:border-blue-500/50 hover:bg-slate-800']"
            >
              <div class="w-10 h-10 rounded-full bg-blue-500/20 flex items-center justify-center flex-shrink-0">
                <svg class="w-6 h-6" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg"><path d="M230.771014 576.556522c-12.614493 9.646377-25.228986 23.744928-28.93913 42.295652-5.194203 24.486957-0.742029 55.652174 22.26087 80.13913 28.93913 28.93913 72.718841 37.101449 92.011594 38.585508 51.2 3.710145 106.110145-22.26087 147.663768-50.457971 16.324638-11.130435 43.77971-34.133333 70.492754-69.750725-59.362319-30.423188-133.565217-64.556522-212.22029-61.588406-41.553623 1.484058-70.492754 9.646377-91.269566 20.776812zM983.188406 712.347826c25.971014-61.588406 40.811594-129.113043 40.811594-200.347826 0-281.971014-230.028986-512-512-512S0 230.028986 0 512s230.028986 512 512 512c170.666667 0 321.298551-83.849275 414.794203-212.22029C838.492754 768.742029 693.797101 696.023188 604.011594 652.985507c-42.295652 48.973913-105.368116 97.205797-176.602898 117.982609-44.521739 13.356522-85.333333 18.550725-126.886957 9.646377-42.295652-8.904348-72.718841-28.197101-90.527536-47.489855-8.904348-10.388406-19.292754-22.26087-27.455073-37.843479 0.742029 0.742029 0.742029 2.226087 0.742029 2.968116 0 0-4.452174-7.42029-7.420289-19.292753-1.484058-5.936232-2.968116-11.872464-3.710145-17.808696-0.742029-4.452174-0.742029-8.904348 0-12.614493-0.742029-7.42029 0-15.582609 1.484058-23.744927 4.452174-20.776812 12.614493-43.77971 35.617391-65.298551 48.973913-48.231884 115.014493-50.457971 149.147826-50.457971 50.457971 0.742029 138.017391 22.26087 212.22029 48.973913 20.776812-43.77971 34.133333-89.785507 42.295652-121.692754H304.973913v-33.391304h158.052174v-66.782609H272.324638v-34.133333h190.701449v-66.782609c0-8.904348 2.226087-16.324638 16.324638-16.324637h74.944927v83.107246h207.026087v33.391304H554.295652v66.782609H719.768116S702.701449 494.933333 651.501449 586.202899c115.014493 40.811594 277.518841 104.626087 331.686957 126.144927z m0 0" fill="#06B4FD"/></svg>
              </div>
              <div class="flex-1">
                <span :class="['font-medium', paymentMethod === 'alipay' ? 'text-white' : 'text-slate-300']">支付宝</span>
              </div>
              <div class="w-5 h-5 rounded-full border-2 flex items-center justify-center transition-colors"
                :class="paymentMethod === 'alipay' ? 'border-blue-500 bg-blue-500' : 'border-slate-600'"
              >
                <svg v-if="paymentMethod === 'alipay'" class="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" /></svg>
              </div>
            </div>
            
            <!-- 微信支付 -->
            <div 
              @click="paymentMethod = 'wechat'"
              :class="['group relative p-4 rounded-xl cursor-pointer border transition-all duration-300 flex items-center gap-4', 
                paymentMethod === 'wechat' 
                  ? 'bg-green-500/10 border-green-500 shadow-[0_0_15px_rgba(34,197,94,0.3)]' 
                  : 'bg-slate-800/50 border-slate-700 hover:border-green-500/50 hover:bg-slate-800']"
            >
              <div class="w-10 h-10 rounded-full bg-green-500/20 flex items-center justify-center flex-shrink-0">
                <svg class="w-6 h-6" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg"><path d="M337.387283 341.82659c-17.757225 0-35.514451 11.83815-35.514451 29.595375s17.757225 29.595376 35.514451 29.595376 29.595376-11.83815 29.595376-29.595376c0-18.49711-11.83815-29.595376-29.595376-29.595375zM577.849711 513.479769c-11.83815 0-22.936416 12.578035-22.936416 23.6763 0 12.578035 11.83815 23.676301 22.936416 23.676301 17.757225 0 29.595376-11.83815 29.595376-23.676301s-11.83815-23.676301-29.595376-23.6763zM501.641618 401.017341c17.757225 0 29.595376-12.578035 29.595376-29.595376 0-17.757225-11.83815-29.595376-29.595376-29.595375s-35.514451 11.83815-35.51445 29.595375 17.757225 29.595376 35.51445 29.595376zM706.589595 513.479769c-11.83815 0-22.936416 12.578035-22.936416 23.6763 0 12.578035 11.83815 23.676301 22.936416 23.676301 17.757225 0 29.595376-11.83815 29.595376-23.676301s-11.83815-23.676301-29.595376-23.6763z" fill="#28C445"/><path d="M510.520231 2.959538C228.624277 2.959538 0 231.583815 0 513.479769s228.624277 510.520231 510.520231 510.520231 510.520231-228.624277 510.520231-510.520231-228.624277-510.520231-510.520231-510.520231zM413.595376 644.439306c-29.595376 0-53.271676-5.919075-81.387284-12.578034l-81.387283 41.433526 22.936416-71.768786c-58.450867-41.433526-93.965318-95.445087-93.965317-159.815029 0-113.202312 105.803468-201.988439 233.803468-201.98844 114.682081 0 216.046243 71.028902 236.023121 166.473989-7.398844-0.739884-14.797688-1.479769-22.196532-1.479769-110.982659 1.479769-198.289017 85.086705-198.289017 188.67052 0 17.017341 2.959538 33.294798 7.398844 49.572255-7.398844 0.739884-15.537572 1.479769-22.936416 1.479768z m346.265896 82.867052l17.757225 59.190752-63.630058-35.514451c-22.936416 5.919075-46.612717 11.83815-70.289017 11.83815-111.722543 0-199.768786-76.947977-199.768786-172.393063-0.739884-94.705202 87.306358-171.653179 198.289017-171.65318 105.803468 0 199.028902 77.687861 199.028902 172.393064 0 53.271676-34.774566 100.624277-81.387283 136.138728z" fill="#28C445"/></svg>
              </div>
              <div class="flex-1">
                <span :class="['font-medium', paymentMethod === 'wechat' ? 'text-white' : 'text-slate-300']">微信支付</span>
              </div>
              <div class="w-5 h-5 rounded-full border-2 flex items-center justify-center transition-colors"
                :class="paymentMethod === 'wechat' ? 'border-green-500 bg-green-500' : 'border-slate-600'"
              >
                <svg v-if="paymentMethod === 'wechat'" class="w-3 h-3 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" /></svg>
              </div>
            </div>
          </div>
        </div>
        
        <div class="p-6 border-t border-slate-700/50 bg-slate-800/30 flex justify-end gap-3">
           <button @click="closePayModal" class="px-6 py-2.5 rounded-lg text-slate-400 hover:text-white hover:bg-white/5 transition-all">取消</button>
           <button 
             @click="confirmPay" 
             :disabled="!paymentMethod || paying"
             class="btn-cyber w-full sm:w-auto min-w-[140px] flex items-center justify-center gap-2"
           >
             <span v-if="paying" class="loading-spinner w-4 h-4"></span>
             <span>{{ paying ? '正在处理...' : '确认支付' }}</span>
           </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { useRouter } from 'vue-router'
import { orderApi, reviewApi } from '../api'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()
const showToast = inject('showToast')

const orders = ref([])
const loading = ref(true)
const status = ref('')
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)
const actionLoading = ref(null)
const reviewedGameIds = ref([])

const statusTabs = [
  { label: '全部订单', value: '' },
  { label: '待支付', value: 'pending' },
  { label: '已发货', value: 'shipped' },
  { label: '已完成', value: 'completed' },
  { label: '已取消', value: 'cancelled' }
]

const getStatusText = (s) => {
  const map = {
    pending: '待支付',
    shipped: '已发货',
    completed: '已完成',
    cancelled: '已取消'
  }
  return map[s] || s
}

const getStatusClass = (s) => {
  const map = {
    pending: 'bg-amber-500/20 text-amber-400',
    shipped: 'bg-blue-500/20 text-blue-400',
    completed: 'bg-cyan-500/20 text-cyan-400',
    cancelled: 'bg-slate-500/20 text-slate-400'
  }
  return map[s] || 'bg-slate-500/20 text-slate-400'
}

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const fetchReviewedGames = async () => {
  if (!userStore.isLoggedIn) return
  try {
    const res = await reviewApi.getMyCanReviewGames()
    const canReviewGames = res.data || []
    const allGamesInCompletedOrders = new Set()
    orders.value.forEach(o => {
      if (o.status === 'completed') {
        o.items.forEach(i => allGamesInCompletedOrders.add(i.game_id))
      }
    })
    const canReviewIds = new Set(canReviewGames.map(g => g.game_id))
    reviewedGameIds.value = [...allGamesInCompletedOrders].filter(id => !canReviewIds.has(id))
  } catch (e) {
    console.error('获取评价状态失败', e)
  }
}

const isGameReviewed = (gameId) => {
  return reviewedGameIds.value.includes(gameId)
}

const goToGameDetail = (gameId) => {
  router.push(`/games/${gameId}`)
}

const goToReview = (gameId, orderId) => {
  router.push(`/games/${gameId}`)
}

const fetchOrders = async () => {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (status.value) params.status = status.value
    
    const res = await orderApi.getOrders(params)
    orders.value = res.data || []
    total.value = res.total || 0
    
    await fetchReviewedGames()
  } catch (e) {
    console.error('获取订单失败', e)
  } finally {
    loading.value = false
  }
}

const changeStatus = (newStatus) => {
  status.value = newStatus
  page.value = 1
  fetchOrders()
}

const changePage = (newPage) => {
  page.value = newPage
  fetchOrders()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

const showPayModal = ref(false)
const paying = ref(false)
const currentOrderId = ref(null)
const currentOrderAmount = ref(0)
const paymentMethod = ref('alipay')

const handlePay = (orderId, amount) => {
  currentOrderId.value = orderId
  currentOrderAmount.value = amount
  paymentMethod.value = 'alipay' // 默认选中支付宝
  showPayModal.value = true
}

const closePayModal = () => {
  if (paying.value) return
  showPayModal.value = false
  currentOrderId.value = null
  paymentMethod.value = 'alipay'
}

const confirmPay = async () => {
  if (!currentOrderId.value) return

  // 模拟支付过程
  paying.value = true
  
  await new Promise(resolve => setTimeout(resolve, 2000))
  
  try {
    await orderApi.payOrder(currentOrderId.value, { payment_method: paymentMethod.value })
    showToast('支付成功，商品已自动发货！', 'success')
    userStore.refreshUser()
    fetchOrders()
    paying.value = false // 必须先重置 paying 状态，否则 closePayModal 会被拦截
    closePayModal()
  } catch (e) {
    showToast(e.detail || '支付失败', 'error')
    paying.value = false
  }
}

const handleConfirm = async (orderId) => {
  actionLoading.value = orderId
  try {
    await orderApi.confirmReceive(orderId)
    showToast('确认收货成功！', 'success')
    fetchOrders()
  } catch (e) {
    showToast(e.detail || '确认收货失败', 'error')
  } finally {
    actionLoading.value = null
  }
}

const handleCancel = async (orderId) => {
  actionLoading.value = orderId
  try {
    await orderApi.cancelOrder(orderId)
    showToast('订单已取消', 'info')
    userStore.refreshUser()
    fetchOrders()
  } catch (e) {
    showToast(e.detail || '取消失败', 'error')
  } finally {
    actionLoading.value = null
  }
}

onMounted(() => {
  fetchOrders()
})
</script>
