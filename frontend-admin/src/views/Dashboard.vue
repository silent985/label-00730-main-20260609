<template>
  <div class="space-y-6">
    <!-- 统计卡片 -->
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      <div class="glass-card p-6">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-slate-400 text-sm">总用户数</p>
            <p class="text-3xl font-bold text-white mt-1">{{ stats.total_users }}</p>
          </div>
          <div class="w-12 h-12 bg-blue-500/20 rounded-lg flex items-center justify-center">
            <svg class="w-6 h-6 text-blue-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
            </svg>
          </div>
        </div>
      </div>

      <div class="glass-card p-6">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-slate-400 text-sm">游戏总数</p>
            <p class="text-3xl font-bold text-white mt-1">{{ stats.total_games }}</p>
          </div>
          <div class="w-12 h-12 bg-cyan-500/20 rounded-lg flex items-center justify-center">
            <svg class="w-6 h-6 text-cyan-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 5v2m0 4v2m0 4v2M5 5a2 2 0 00-2 2v3a2 2 0 110 4v3a2 2 0 002 2h14a2 2 0 002-2v-3a2 2 0 110-4V7a2 2 0 00-2-2H5z" />
            </svg>
          </div>
        </div>
      </div>

      <div class="glass-card p-6">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-slate-400 text-sm">订单总数</p>
            <p class="text-3xl font-bold text-white mt-1">{{ stats.total_orders }}</p>
          </div>
          <div class="w-12 h-12 bg-emerald-500/20 rounded-lg flex items-center justify-center">
            <svg class="w-6 h-6 text-emerald-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
          </div>
        </div>
      </div>

      <div class="glass-card p-6">
        <div class="flex items-center justify-between">
          <div>
            <p class="text-slate-400 text-sm">总营收</p>
            <p class="text-3xl font-bold text-cyan-400 mt-1">¥{{ (stats.total_revenue / 100).toFixed(2) }}</p>
          </div>
          <div class="w-12 h-12 bg-amber-500/20 rounded-lg flex items-center justify-center">
            <svg class="w-6 h-6 text-amber-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          </div>
        </div>
      </div>
    </div>

    <!-- 今日数据 -->
    <div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <div class="glass-card p-6">
        <h3 class="text-lg font-semibold text-white mb-4">今日订单</h3>
        <div class="text-4xl font-bold text-cyan-400">{{ stats.today_orders }}</div>
        <p class="text-slate-400 text-sm mt-2">较昨日 --</p>
      </div>

      <div class="glass-card p-6">
        <h3 class="text-lg font-semibold text-white mb-4">今日营收</h3>
        <div class="text-4xl font-bold text-emerald-400">¥{{ (stats.today_revenue / 100).toFixed(2) }}</div>
        <p class="text-slate-400 text-sm mt-2">较昨日 --</p>
      </div>
    </div>

    <!-- 快捷入口 -->
    <div class="glass-card p-6">
      <h3 class="text-lg font-semibold text-white mb-4">快捷操作</h3>
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <router-link to="/games" class="p-4 bg-slate-700/30 rounded-lg text-center hover:bg-slate-700/50 transition-colors">
          <svg class="w-8 h-8 mx-auto text-cyan-400 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
          </svg>
          <span class="text-sm text-slate-300">添加游戏</span>
        </router-link>

        <router-link to="/orders" class="p-4 bg-slate-700/30 rounded-lg text-center hover:bg-slate-700/50 transition-colors">
          <svg class="w-8 h-8 mx-auto text-emerald-400 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
          </svg>
          <span class="text-sm text-slate-300">订单管理</span>
        </router-link>

        <router-link to="/users" class="p-4 bg-slate-700/30 rounded-lg text-center hover:bg-slate-700/50 transition-colors">
          <svg class="w-8 h-8 mx-auto text-blue-400 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" />
          </svg>
          <span class="text-sm text-slate-300">用户管理</span>
        </router-link>

        <router-link to="/logs" class="p-4 bg-slate-700/30 rounded-lg text-center hover:bg-slate-700/50 transition-colors">
          <svg class="w-8 h-8 mx-auto text-amber-400 mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
          </svg>
          <span class="text-sm text-slate-300">操作日志</span>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { statsApi } from '../api'

const stats = ref({
  total_users: 0,
  total_games: 0,
  total_orders: 0,
  total_revenue: 0,
  today_orders: 0,
  today_revenue: 0
})

onMounted(async () => {
  try {
    const res = await statsApi.getStats()
    stats.value = res.data
  } catch (e) {
    console.error('获取统计数据失败', e)
  }
})
</script>
