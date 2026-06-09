<template>
  <div class="py-8 px-4">
    <div class="max-w-7xl mx-auto">
      <!-- 加载中 -->
      <div v-if="loading" class="animate-pulse">
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div class="aspect-video bg-slate-700 rounded-xl"></div>
          <div class="space-y-4">
            <div class="h-8 bg-slate-700 rounded w-3/4"></div>
            <div class="h-4 bg-slate-700 rounded"></div>
            <div class="h-4 bg-slate-700 rounded w-2/3"></div>
          </div>
        </div>
      </div>

      <!-- 游戏详情 -->
      <div v-else-if="game" class="space-y-8">
        <div class="grid grid-cols-1 lg:grid-cols-3 gap-8">
          <!-- 左侧：封面和描述 -->
          <div class="lg:col-span-2 space-y-6">
            <!-- 封面图 -->
            <div class="glass-card overflow-hidden">
              <img 
                :src="game.cover_image" 
                :alt="game.name"
                class="w-full aspect-video object-cover"
              />
            </div>

            <!-- 游戏描述 -->
            <div class="glass-card p-6">
              <h2 class="text-xl font-semibold text-white mb-4">游戏简介</h2>
              <p class="text-slate-300 leading-relaxed whitespace-pre-line">
                {{ game.description || '暂无描述' }}
              </p>
            </div>

            <!-- 游戏信息 -->
            <div class="glass-card p-6">
              <h2 class="text-xl font-semibold text-white mb-4">游戏信息</h2>
              <div class="grid grid-cols-2 gap-4 text-sm">
                <div class="flex justify-between">
                  <span class="text-slate-400">开发商</span>
                  <span class="text-white">{{ game.developer }}</span>
                </div>
                <div class="flex justify-between">
                  <span class="text-slate-400">发行商</span>
                  <span class="text-white">{{ game.publisher }}</span>
                </div>
                <div class="flex justify-between">
                  <span class="text-slate-400">发行日期</span>
                  <span class="text-white">{{ game.release_date }}</span>
                </div>
                <div class="flex justify-between">
                  <span class="text-slate-400">游戏分类</span>
                  <span class="text-white">{{ game.category }}</span>
                </div>
              </div>
            </div>

            <!-- 评价区域 -->
            <div class="glass-card p-6">
              <div class="flex items-center justify-between mb-6">
                <h2 class="text-xl font-semibold text-white">玩家评价</h2>
                <span class="text-slate-400 text-sm">共 {{ reviewTotal }} 条评价</span>
              </div>

              <!-- 评价表单 -->
              <div v-if="userStore.isLoggedIn && canReview" class="mb-8 p-4 bg-slate-800/50 rounded-lg">
                <h3 class="text-lg font-medium text-white mb-4">发表评价</h3>
                
                <!-- 评分选择 -->
                <div class="mb-4">
                  <label class="block text-slate-400 text-sm mb-2">评分</label>
                  <div class="flex gap-1">
                    <button 
                      v-for="i in 5" 
                      :key="i"
                      @click="newReview.rating = i"
                      class="focus:outline-none transition-transform hover:scale-110"
                    >
                      <svg 
                        :class="['w-8 h-8', i <= newReview.rating ? 'text-amber-400' : 'text-slate-600']" 
                        fill="currentColor" 
                        viewBox="0 0 20 20"
                      >
                        <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                      </svg>
                    </button>
                  </div>
                </div>

                <!-- 评价内容 -->
                <div class="mb-4">
                  <label class="block text-slate-400 text-sm mb-2">评价内容</label>
                  <textarea
                    v-model="newReview.content"
                    rows="4"
                    placeholder="分享你对这款游戏的看法..."
                    class="w-full px-4 py-3 bg-slate-900/50 border border-slate-700 rounded-lg text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 resize-none"
                  ></textarea>
                </div>

                <!-- 提交按钮 -->
                <button
                  @click="handleSubmitReview"
                  :disabled="reviewSubmitting || !newReview.rating"
                  class="btn-cyber flex items-center gap-2"
                >
                  <span v-if="reviewSubmitting" class="loading-spinner"></span>
                  <span>{{ reviewSubmitting ? '提交中...' : '发表评价' }}</span>
                </button>
              </div>

              <!-- 已评价提示 -->
              <div v-else-if="userStore.isLoggedIn && myReview" class="mb-8 p-4 bg-slate-800/50 rounded-lg">
                <h3 class="text-lg font-medium text-white mb-3">我的评价</h3>
                <div class="flex items-start gap-4">
                  <img 
                    :src="userStore.user?.avatar || '/assets/avatar.png'" 
                    :alt="userStore.user?.nickname"
                    class="w-10 h-10 rounded-full object-cover"
                  />
                  <div class="flex-1">
                    <div class="flex items-center gap-2 mb-1">
                      <span class="text-white font-medium">{{ userStore.user?.nickname }}</span>
                      <div class="flex">
                        <svg v-for="i in 5" :key="i" 
                             :class="['w-4 h-4', i <= Math.round(myReview.rating) ? 'text-amber-400' : 'text-slate-600']" 
                             fill="currentColor" viewBox="0 0 20 20">
                          <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                        </svg>
                      </div>
                    </div>
                    <p class="text-slate-300 text-sm">{{ myReview.content || '暂无评价内容' }}</p>
                    <p class="text-slate-500 text-xs mt-2">{{ formatDate(myReview.created_at) }}</p>
                  </div>
                </div>
              </div>

              <!-- 登录提示 -->
              <div v-else-if="!userStore.isLoggedIn" class="mb-8 p-4 bg-slate-800/50 rounded-lg text-center">
                <p class="text-slate-400 mb-3">登录后即可发表评价</p>
                <button 
                  @click="router.push({ name: 'Login', query: { redirect: route.fullPath } })"
                  class="btn-cyber-outline text-sm"
                >
                  立即登录
                </button>
              </div>

              <!-- 评价列表 -->
              <div class="space-y-4">
                <div v-if="reviewsLoading" class="text-center py-8">
                  <div class="loading-spinner mx-auto"></div>
                  <p class="text-slate-400 mt-2">加载评价中...</p>
                </div>
                
                <div v-else-if="reviews.length === 0" class="text-center py-8">
                  <svg class="w-12 h-12 mx-auto text-slate-600 mb-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" />
                  </svg>
                  <p class="text-slate-400">暂无评价，快来抢沙发吧！</p>
                </div>

                <div v-else v-for="review in reviews" :key="review.id" class="p-4 bg-slate-800/30 rounded-lg">
                  <div class="flex items-start gap-4">
                    <img 
                      :src="review.user_avatar || '/assets/avatar.png'" 
                      :alt="review.user_nickname"
                      class="w-10 h-10 rounded-full object-cover"
                    />
                    <div class="flex-1">
                      <div class="flex items-center justify-between mb-1">
                        <div class="flex items-center gap-2">
                          <span class="text-white font-medium">{{ review.user_nickname }}</span>
                          <div class="flex">
                            <svg v-for="i in 5" :key="i" 
                                 :class="['w-4 h-4', i <= Math.round(review.rating) ? 'text-amber-400' : 'text-slate-600']" 
                                 fill="currentColor" viewBox="0 0 20 20">
                              <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                            </svg>
                          </div>
                        </div>
                        <span class="text-slate-500 text-xs">{{ formatDate(review.created_at) }}</span>
                      </div>
                      <p class="text-slate-300 text-sm">{{ review.content || '暂无评价内容' }}</p>
                    </div>
                  </div>
                </div>
              </div>

              <!-- 分页 -->
              <div v-if="reviewTotal > reviewPageSize" class="flex justify-center mt-6">
                <button
                  @click="reviewPage = Math.max(1, reviewPage - 1)"
                  :disabled="reviewPage === 1 || reviewsLoading"
                  class="px-4 py-2 mx-1 bg-slate-800 text-slate-300 rounded-lg hover:bg-slate-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  上一页
                </button>
                <span class="px-4 py-2 text-slate-400">
                  {{ reviewPage }} / {{ Math.ceil(reviewTotal / reviewPageSize) }}
                </span>
                <button
                  @click="reviewPage++"
                  :disabled="reviewPage >= Math.ceil(reviewTotal / reviewPageSize) || reviewsLoading"
                  class="px-4 py-2 mx-1 bg-slate-800 text-slate-300 rounded-lg hover:bg-slate-700 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  下一页
                </button>
              </div>
            </div>
          </div>

          <!-- 右侧：购买区域 -->
          <div class="space-y-6">
            <div class="glass-card p-6 sticky top-24">
              <!-- 游戏名称 -->
              <h1 class="text-2xl font-bold text-white mb-4">{{ game.name }}</h1>

              <!-- 评分 -->
              <div class="flex items-center gap-2 mb-4">
                <div class="flex">
                  <svg v-for="i in 5" :key="i" 
                       :class="['w-5 h-5', i <= Math.round(game.rating) ? 'text-amber-400' : 'text-slate-600']" 
                       fill="currentColor" viewBox="0 0 20 20">
                    <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                  </svg>
                </div>
                <span class="text-amber-400 font-semibold">{{ game.rating }}</span>
                <span class="text-slate-400 text-sm">| 已售 {{ game.sales }}</span>
              </div>

              <!-- 价格 -->
              <div class="mb-6">
                <div v-if="game.discount < 1" class="flex items-center gap-3 mb-2">
                  <span class="badge badge-discount">-{{ Math.round((1 - game.discount) * 100) }}%</span>
                  <span class="price-original text-lg">¥{{ (game.original_price / 100).toFixed(2) }}</span>
                </div>
                <div class="text-3xl font-bold text-cyan-400">
                  {{ game.price === 0 ? '免费' : `¥${(game.price / 100).toFixed(2)}` }}
                </div>
              </div>

              <!-- 库存 -->
              <div class="text-sm text-slate-400 mb-6">
                库存：<span :class="game.stock > 0 ? 'text-green-400' : 'text-red-400'">
                  {{ game.stock > 0 ? `${game.stock} 件` : '已售罄' }}
                </span>
              </div>

              <!-- 操作按钮 -->
              <div class="space-y-3">
                <button 
                  @click="handleBuyNow"
                  :disabled="game.stock <= 0 || buyLoading"
                  class="w-full btn-cyber flex items-center justify-center gap-2"
                >
                  <span v-if="buyLoading" class="loading-spinner"></span>
                  <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" /></svg>
                  <span>{{ buyLoading ? '处理中...' : '立即购买' }}</span>
                </button>
                
                <button 
                  @click="handleAddToCart"
                  :disabled="game.stock <= 0 || cartLoading"
                  class="w-full btn-cyber-outline flex items-center justify-center gap-2"
                >
                  <span v-if="cartLoading" class="loading-spinner border-cyan-400 border-t-cyan-400/30"></span>
                  <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 3h2l.4 2M7 13h10l4-8H5.4M7 13L5.4 5M7 13l-2.293 2.293c-.63.63-.184 1.707.707 1.707H17m0 0a2 2 0 100 4 2 2 0 000-4zm-8 2a2 2 0 11-4 0 2 2 0 014 0z" />
                  </svg>
                  <span>{{ cartLoading ? '添加中...' : '加入购物车' }}</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 未找到游戏 -->
      <div v-else class="text-center py-20">
        <svg class="w-16 h-16 mx-auto text-slate-600 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <p class="text-slate-400 mb-4">游戏不存在</p>
        <router-link to="/games" class="btn-cyber">返回游戏库</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { gameApi, orderApi } from '../api'
import { useUserStore } from '../stores/user'
import { useCartStore } from '../stores/cart'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()
const cartStore = useCartStore()
const showToast = inject('showToast')

const game = ref(null)
const loading = ref(true)
const buyLoading = ref(false)
const cartLoading = ref(false)

// 评价相关
const reviews = ref([])
const reviewsLoading = ref(false)
const reviewTotal = ref(0)
const reviewPage = ref(1)
const reviewPageSize = ref(10)
const myReview = ref(null)
const canReview = ref(false)
const reviewSubmitting = ref(false)
const newReview = ref({
  rating: 5,
  content: ''
})

const fetchGame = async () => {
  loading.value = true
  try {
    const res = await gameApi.getGame(route.params.id)
    game.value = res.data
  } catch (e) {
    console.error('获取游戏详情失败', e)
  } finally {
    loading.value = false
  }
}

const fetchReviews = async () => {
  reviewsLoading.value = true
  try {
    const res = await gameApi.getReviews(route.params.id, {
      page: reviewPage.value,
      page_size: reviewPageSize.value
    })
    reviews.value = res.data
    reviewTotal.value = res.total
  } catch (e) {
    console.error('获取评价列表失败', e)
  } finally {
    reviewsLoading.value = false
  }
}

const fetchMyReview = async () => {
  if (!userStore.isLoggedIn) return
  
  try {
    const res = await gameApi.getMyReview(route.params.id)
    myReview.value = res.data
  } catch (e) {
    console.error('获取我的评价失败', e)
  }
}

const checkCanReview = async () => {
  if (!userStore.isLoggedIn) {
    canReview.value = false
    return
  }
  
  try {
    const res = await gameApi.canReview(route.params.id)
    canReview.value = res.data.can_review
  } catch (e) {
    console.error('检查评价权限失败', e)
    canReview.value = false
  }
}

const handleSubmitReview = async () => {
  if (!newReview.value.rating) {
    showToast('请选择评分', 'error')
    return
  }
  
  reviewSubmitting.value = true
  try {
    await gameApi.createReview(route.params.id, {
      game_id: route.params.id,
      rating: newReview.value.rating,
      content: newReview.value.content
    })
    
    showToast('评价成功', 'success')
    
    // 刷新数据
    await fetchGame()
    await fetchReviews()
    await fetchMyReview()
    await checkCanReview()
    
    // 重置表单
    newReview.value = {
      rating: 5,
      content: ''
    }
  } catch (e) {
    showToast(e.detail || e.message || '评价失败', 'error')
  } finally {
    reviewSubmitting.value = false
  }
}

const handleAddToCart = async () => {
  if (!userStore.isLoggedIn) {
    router.push({ name: 'Login', query: { redirect: route.fullPath } })
    return
  }
  
  cartLoading.value = true
  try {
    await cartStore.addItem(game.value.id, 1)
    showToast('已添加到购物车', 'success')
  } catch (e) {
    showToast(e.detail || '添加失败', 'error')
  } finally {
    cartLoading.value = false
  }
}

const handleBuyNow = async () => {
  if (!userStore.isLoggedIn) {
    router.push({ name: 'Login', query: { redirect: route.fullPath } })
    return
  }
  
  buyLoading.value = true
  try {
    const res = await orderApi.createOrder({
      items: [{ game_id: game.value.id, quantity: 1 }],
      payment_method: 'pending'
    })
    showToast('下单成功，请前往订单页面完成支付', 'success')
    router.push('/orders')
  } catch (e) {
    showToast(e.detail || '下单失败', 'error')
  } finally {
    buyLoading.value = false
  }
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

watch(reviewPage, () => {
  fetchReviews()
})

watch(() => userStore.isLoggedIn, () => {
  if (game.value) {
    fetchMyReview()
    checkCanReview()
  }
})

onMounted(async () => {
  await fetchGame()
  await fetchReviews()
  if (userStore.isLoggedIn) {
    await fetchMyReview()
    await checkCanReview()
  }
})
</script>
