<template>
  <div class="py-8 px-4">
    <div class="max-w-7xl mx-auto">
      <!-- 页面标题 -->
      <div class="mb-8">
        <h1 class="text-3xl font-bold text-white mb-2">游戏库</h1>
        <p class="text-slate-400">发现您喜欢的游戏</p>
      </div>

      <!-- 筛选区域 -->
      <div class="glass-card p-4 mb-8">
        <div class="flex flex-col md:flex-row md:items-center gap-4">
          <!-- 搜索框 -->
          <div class="flex-1 max-w-md">
            <input 
              v-model="keyword"
              type="text" 
              placeholder="搜索游戏..." 
              class="input-cyber"
              @keyup.enter="fetchGames"
            />
          </div>
          
          <!-- 分类筛选 -->
          <div style="width: 160px;">
            <select v-model="category" @change="fetchGames" class="select-cyber w-full">
              <option value="">全部分类</option>
              <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
            </select>
          </div>
          
          <!-- 搜索按钮 -->
          <button @click="fetchGames" class="btn-cyber">
            搜索
          </button>
          <button @click="resetSearch" class="btn-cyber-outline">
            重置
          </button>
        </div>
      </div>

      <!-- 游戏列表 -->
      <div v-if="loading" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div v-for="i in 8" :key="i" class="glass-card p-4 animate-pulse">
          <div class="aspect-video bg-slate-700 rounded-lg mb-4"></div>
          <div class="h-4 bg-slate-700 rounded mb-2"></div>
          <div class="h-4 bg-slate-700 rounded w-2/3"></div>
        </div>
      </div>

      <div v-else-if="games.length === 0" class="text-center py-20">
        <svg class="w-16 h-16 mx-auto text-slate-600 mb-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
        </svg>
        <p class="text-slate-400">没有找到相关游戏</p>
      </div>

      <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <router-link 
          v-for="game in games" 
          :key="game.id"
          :to="`/game/${game.id}`"
          class="glass-card-hover group overflow-hidden"
        >
          <div class="aspect-video relative overflow-hidden">
            <img 
              :src="game.cover_image" 
              :alt="game.name"
              class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500"
            />
            <div v-if="game.discount < 1" class="absolute top-2 left-2">
              <span class="badge badge-discount text-xs">-{{ Math.round((1 - game.discount) * 100) }}%</span>
            </div>
          </div>
          <div class="p-4">
            <h3 class="font-semibold text-white mb-1 truncate group-hover:text-cyan-400 transition-colors">
              {{ game.name }}
            </h3>
            <div class="flex items-center justify-between text-sm">
              <span class="text-slate-400">{{ game.category }}</span>
              <div class="flex items-center gap-1">
                <svg class="w-4 h-4 text-amber-400" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
                <span class="text-amber-400">{{ game.rating }}</span>
              </div>
            </div>
            <div class="mt-2 text-right">
              <span v-if="game.original_price > game.price" class="price-original mr-2">
                ¥{{ (game.original_price / 100).toFixed(2) }}
              </span>
              <span class="price-tag">
                {{ game.price === 0 ? '免费' : `¥${(game.price / 100).toFixed(2)}` }}
              </span>
            </div>
          </div>
        </router-link>
      </div>

      <!-- 分页 -->
      <div v-if="total > pageSize" class="flex justify-center mt-8">
        <div class="flex items-center gap-2">
          <button 
            @click="changePage(page - 1)" 
            :disabled="page <= 1"
            class="px-4 py-2 glass-card hover:bg-white/10 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            上一页
          </button>
          <span class="px-4 py-2 text-slate-400">
            第 {{ page }} / {{ Math.ceil(total / pageSize) }} 页
          </span>
          <button 
            @click="changePage(page + 1)" 
            :disabled="page >= Math.ceil(total / pageSize)"
            class="px-4 py-2 glass-card hover:bg-white/10 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
          >
            下一页
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { gameApi } from '../api'

const games = ref([])
const categories = ref([])
const loading = ref(true)
const keyword = ref('')
const category = ref('')
const page = ref(1)
const pageSize = ref(12)
const total = ref(0)

const fetchGames = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value
    }
    if (keyword.value) params.keyword = keyword.value
    if (category.value) params.category = category.value
    
    const res = await gameApi.getGames(params)
    games.value = res.data || []
    total.value = res.total || 0
  } catch (e) {
    console.error('获取游戏列表失败', e)
  } finally {
    loading.value = false
  }
}

const fetchCategories = async () => {
  try {
    const res = await gameApi.getCategories()
    categories.value = res.data || []
  } catch (e) {
    console.error('获取分类失败', e)
  }
}

const changePage = (newPage) => {
  page.value = newPage
  fetchGames()
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

const resetSearch = () => {
  keyword.value = ''
  category.value = ''
  page.value = 1
  fetchGames()
}

onMounted(() => {
  fetchGames()
  fetchCategories()
})
</script>
