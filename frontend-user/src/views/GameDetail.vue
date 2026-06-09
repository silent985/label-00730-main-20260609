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
      <div v-else-if="game" class="grid grid-cols-1 lg:grid-cols-3 gap-8">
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

          <!-- 用户评价区域 -->
          <div class="glass-card p-6">
            <h2 class="text-xl font-semibold text-white mb-6">玩家评价</h2>
            
            <!-- 评价统计 -->
            <div class="flex items-center gap-6 mb-6 pb-6 border-b border-white/10">
              <div class="text-center">
                <div class="text-4xl font-bold text-amber-400">{{ reviewsData.avg_rating ? reviewsData.avg_rating.toFixed(1) : game.rating }}</div>
                <div class="flex mt-1">
                  <svg v-for="i in 5" :key="i" 
                       :class="['w-4 h-4', i <= Math.round(reviewsData.avg_rating || game.rating) ? 'text-amber-400' : 'text-slate-600']" 
                       fill="currentColor" viewBox="0 0 20 20">
                    <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                  </svg>
                </div>
                <div class="text-slate-400 text-sm mt-1">{{ reviewsData.total || 0 }} 条评价</div>
              </div>
            </div>

            <!-- 写评价区域 -->
            <div v-if="userStore.isLoggedIn && reviewStatus.can_review && !reviewStatus.has_reviewed" class="mb-6 p-4 bg-slate-800/50 rounded-xl">
              <h3 class="text-lg font-medium text-white mb-4">发表评价</h3>
              
              <!-- 评分选择 -->
              <div class="mb-4">
                <label class="text-slate-400 text-sm mb-2 block">评分</label>
                <div class="flex gap-1">
                  <button 
                    v-for="i in 5" 
                    :key="i"
                    @click="newReview.rating = i"
                    class="p-1 transition-transform hover:scale-110"
                  >
                    <svg 
                      :class="['w-8 h-8 transition-colors', i <= newReview.rating ? 'text-amber-400' : 'text-slate-600 hover:text-amber-400/50']" 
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
                <label class="text-slate-400 text-sm mb-2 block">评价内容 <span class="text-red-400">*</span></label>
                <textarea 
                  v-model="newReview.content"
                  rows="3"
                  placeholder="请分享你的游戏体验（必填）..."
                  class="w-full bg-slate-900/50 border border-slate-700 rounded-lg px-4 py-3 text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 resize-none"
                ></textarea>
              </div>
              
              <button 
                @click="submitReview"
                :disabled="submittingReview || newReview.rating === 0 || !newReview.content.trim()"
                class="btn-cyber px-6 py-2 disabled:opacity-50"
              >
                <span v-if="submittingReview" class="loading-spinner w-4 h-4"></span>
                <span>{{ submittingReview ? '提交中...' : '提交评价' }}</span>
              </button>
            </div>

            <!-- 已评价提示 -->
            <div v-else-if="userStore.isLoggedIn && reviewStatus.has_reviewed" class="mb-6 p-4 bg-cyan-500/10 border border-cyan-500/30 rounded-xl">
              <div class="flex items-center gap-2 text-cyan-400">
                <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                </svg>
                <span>您已评价过该游戏</span>
              </div>
            </div>

            <!-- 未购买提示 -->
            <div v-else-if="userStore.isLoggedIn && !reviewStatus.can_review" class="mb-6 p-4 bg-slate-800/50 rounded-xl">
              <p class="text-slate-400">购买并完成订单后即可评价该游戏</p>
            </div>

            <!-- 未登录提示 -->
            <div v-else-if="!userStore.isLoggedIn" class="mb-6 p-4 bg-slate-800/50 rounded-xl">
              <router-link to="/login" class="text-cyan-400 hover:underline">登录</router-link>
              <span class="text-slate-400"> 后即可评价该游戏</span>
            </div>

            <!-- 评价列表 -->
            <div v-if="reviewsLoading" class="space-y-4">
              <div v-for="i in 3" :key="i" class="animate-pulse p-4 bg-slate-800/30 rounded-lg">
                <div class="h-4 bg-slate-700 rounded w-1/4 mb-3"></div>
                <div class="h-3 bg-slate-700 rounded w-full"></div>
              </div>
            </div>
            <div v-else-if="reviews.length > 0" class="space-y-4">
              <div v-for="review in reviews" :key="review.id" class="p-4 bg-slate-800/30 rounded-lg">
                <div class="flex items-start gap-3">
                  <div class="w-10 h-10 rounded-full bg-slate-700 flex-shrink-0 overflow-hidden">
                    <img v-if="review.user_avatar" :src="review.user_avatar" class="w-full h-full object-cover" />
                  </div>
                  <div class="flex-1 min-w-0">
                    <div class="flex items-center gap-3 mb-1">
                      <span class="text-white font-medium">{{ review.user_nickname || '游戏玩家' }}</span>
                      <div class="flex">
                        <svg v-for="i in 5" :key="i" 
                             :class="['w-4 h-4', i <= review.rating ? 'text-amber-400' : 'text-slate-600']" 
                             fill="currentColor" viewBox="0 0 20 20">
                          <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                        </svg>
                      </div>
                      <span class="text-slate-500 text-sm">{{ formatDate(review.created_at) }}</span>
                    </div>
                    <p v-if="review.content" class="text-slate-300 text-sm leading-relaxed">{{ review.content }}</p>
                  </div>
                </div>
              </div>
            </div>
            <div v-else class="text-center py-8 text-slate-500">
              暂无评价，快来成为第一个评价的玩家吧！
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
                     :class="['w-5 h-5', i <= Math.round(reviewsData.avg_rating || game.rating) ? 'text-amber-400' : 'text-slate-600']" 
                     fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
              </div>
              <span class="text-amber-400 font-semibold">{{ reviewsData.avg_rating ? reviewsData.avg_rating.toFixed(1) : game.rating }}</span>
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
import { ref, onMounted, inject } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { gameApi, orderApi, reviewApi } from '../api'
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

const reviews = ref([])
const reviewsLoading = ref(true)
const reviewsData = ref({ list: [], total: 0, avg_rating: null })
const reviewStatus = ref({ can_review: false, has_reviewed: false, review: null })
const newReview = ref({ rating: 0, content: '' })
const submittingReview = ref(false)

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
    const res = await reviewApi.getGameReviews(route.params.id, { page: 1, page_size: 20 })
    reviewsData.value = res.data
    reviews.value = res.data.list || []
  } catch (e) {
    console.error('获取评价失败', e)
  } finally {
    reviewsLoading.value = false
  }
}

const fetchReviewStatus = async () => {
  if (!userStore.isLoggedIn) return
  try {
    const res = await reviewApi.checkMyReviewStatus(route.params.id)
    reviewStatus.value = res.data
  } catch (e) {
    console.error('获取评价状态失败', e)
  }
}

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN')
}

const submitReview = async () => {
  if (newReview.value.rating === 0) {
    showToast('请选择评分', 'error')
    return
  }
  
  if (!newReview.value.content || !newReview.value.content.trim()) {
    showToast('请填写评价内容', 'error')
    return
  }
  
  submittingReview.value = true
  try {
    const canReviewRes = await reviewApi.getMyCanReviewGames()
    const canReviewGames = canReviewRes.data || []
    const targetGame = canReviewGames.find(g => g.game_id === parseInt(route.params.id))
    
    if (!targetGame) {
      showToast('您无法评价该游戏', 'error')
      return
    }
    
    await reviewApi.createReview({
      game_id: parseInt(route.params.id),
      order_id: targetGame.order_id,
      rating: newReview.value.rating,
      content: newReview.value.content.trim()
    })
    
    showToast('评价成功！', 'success')
    newReview.value = { rating: 0, content: '' }
    
    await fetchReviews()
    await fetchReviewStatus()
    await fetchGame()
  } catch (e) {
    showToast(e.detail || '评价失败', 'error')
  } finally {
    submittingReview.value = false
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

onMounted(() => {
  fetchGame()
  fetchReviews()
  fetchReviewStatus()
})
</script>
