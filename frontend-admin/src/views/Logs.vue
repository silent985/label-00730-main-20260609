<template>
  <div class="space-y-6">
    <!-- 筛选栏 -->
    <div class="flex items-center gap-3">
      <select v-model="moduleFilter" @change="fetchLogs" class="select-admin" style="width: 140px;">
        <option value="">全部模块</option>
        <option value="用户">用户</option>
        <option value="订单">订单</option>
        <option value="游戏管理">游戏管理</option>
        <option value="用户管理">用户管理</option>
        <option value="订单管理">订单管理</option>
      </select>
      <button @click="fetchLogs" class="btn-secondary">刷新</button>
    </div>

    <!-- 日志列表 -->
    <div class="glass-card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="table-admin">
          <thead class="bg-slate-800/50">
            <tr>
              <th>ID</th>
              <th>用户</th>
              <th>操作</th>
              <th>模块</th>
              <th>描述</th>
              <th>IP地址</th>
              <th>时间</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="7" class="text-center py-8">
                <span class="loading-spinner"></span>
              </td>
            </tr>
            <tr v-else-if="logs.length === 0">
              <td colspan="7" class="text-center py-8 text-slate-400">暂无数据</td>
            </tr>
            <tr v-for="log in logs" :key="log.id">
              <td>{{ log.id }}</td>
              <td>
                <div class="flex items-center gap-2">
                  <div class="w-6 h-6 bg-slate-600 rounded-full flex items-center justify-center text-xs">
                    {{ log.username?.charAt(0) || 'S' }}
                  </div>
                  <span>{{ log.username }}</span>
                </div>
              </td>
              <td>
                <span :class="['badge', getActionClass(log.action)]">
                  {{ log.action }}
                </span>
              </td>
              <td class="text-slate-400">{{ log.module }}</td>
              <td class="max-w-xs truncate" :title="log.description">{{ log.description }}</td>
              <td class="text-slate-400 font-mono text-xs">{{ log.ip_address || '-' }}</td>
              <td class="text-xs">{{ formatDate(log.created_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- 分页 -->
      <div v-if="total > pageSize" class="p-4 border-t border-slate-700 flex justify-between items-center">
        <span class="text-slate-400 text-sm">共 {{ total }} 条</span>
        <div class="flex gap-2">
          <button @click="changePage(page - 1)" :disabled="page <= 1" class="btn-secondary text-sm">上一页</button>
          <button @click="changePage(page + 1)" :disabled="page >= Math.ceil(total / pageSize)" class="btn-secondary text-sm">下一页</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { logApi } from '../api'

const showToast = inject('showToast')

const logs = ref([])
const loading = ref(true)
const moduleFilter = ref('')
const page = ref(1)
const pageSize = ref(15)
const total = ref(0)

const getActionClass = (action) => {
  if (['登录', '注册'].includes(action)) return 'bg-blue-500/20 text-blue-400'
  if (['创建游戏', '下单'].includes(action)) return 'bg-emerald-500/20 text-emerald-400'
  if (['更新', '更新用户', '更新游戏', '更新订单'].includes(action)) return 'bg-amber-500/20 text-amber-400'
  if (['删除', '删除用户', '删除游戏', '取消订单'].includes(action)) return 'bg-red-500/20 text-red-400'
  return 'bg-slate-500/20 text-slate-400'
}

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleString('zh-CN')
}

const fetchLogs = async () => {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (moduleFilter.value) params.module = moduleFilter.value
    const res = await logApi.getLogs(params)
    logs.value = res.data || []
    total.value = res.total || 0
  } catch (e) {
    showToast('获取数据失败', 'error')
  } finally {
    loading.value = false
  }
}

const changePage = (newPage) => {
  page.value = newPage
  fetchLogs()
}

onMounted(() => {
  fetchLogs()
})
</script>
