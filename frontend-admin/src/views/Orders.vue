<template>
  <div class="space-y-6">
    <!-- 筛选栏 -->
    <div class="flex items-center gap-3">
      <input 
        v-model="keyword"
        type="text" 
        placeholder="搜索订单号..." 
        class="input-admin"
        style="width: 200px;"
        @keyup.enter="fetchOrders"
      />
      <select v-model="statusFilter" @change="fetchOrders" class="select-admin" style="width: 120px;">
        <option value="">全部状态</option>
        <option value="pending">待支付</option>
        <option value="shipped">已发货</option>
        <option value="completed">已完成</option>
        <option value="cancelled">已取消</option>
      </select>
      <button @click="fetchOrders" class="btn-secondary">搜索</button>
      <button @click="resetSearch" class="btn-secondary ml-2">重置</button>
    </div>

    <!-- 订单列表 -->
    <div class="glass-card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="table-admin">
          <thead class="bg-slate-800/50">
            <tr>
              <th>订单号</th>
              <th>用户ID</th>
              <th>商品</th>
              <th>金额</th>
              <th>支付方式</th>
              <th>状态</th>
              <th>下单时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="8" class="text-center py-8">
                <span class="loading-spinner"></span>
              </td>
            </tr>
            <tr v-else-if="orders.length === 0">
              <td colspan="8" class="text-center py-8 text-slate-400">暂无数据</td>
            </tr>
            <tr v-for="order in orders" :key="order.id">
              <td class="font-mono text-xs">{{ order.order_no }}</td>
              <td>{{ order.user_id }}</td>
              <td>
                <div class="max-w-xs">
                  <div v-for="item in order.items.slice(0, 2)" :key="item.id" class="text-sm truncate">
                    {{ item.game_name }} × {{ item.quantity }}
                  </div>
                  <div v-if="order.items.length > 2" class="text-xs text-slate-400">
                    等{{ order.items.length }}件商品
                  </div>
                </div>
              </td>
              <td>
                <span class="text-cyan-400 font-medium">¥{{ (order.total_amount / 100).toFixed(2) }}</span>
              </td>
              <td>{{ getPaymentText(order.payment_method) }}</td>
              <td>
                <select 
                  :value="order.status"
                  @change="handleStatusChange(order.id, $event.target.value)"
                  class="select-admin text-xs"
                  style="width: 90px; padding: 0.25rem 1.5rem 0.25rem 0.5rem; background-size: 1rem; background-position: right 0.25rem center;"
                >
                  <option value="pending">待支付</option>
                  <option value="shipped">已发货</option>
                  <option value="completed">已完成</option>
                  <option value="cancelled">已取消</option>
                </select>
              </td>
              <td class="text-xs">{{ formatDate(order.created_at) }}</td>
              <td>
                <button 
                  v-if="['pending', 'shipped'].includes(order.status)"
                  @click="handleCancel(order.id)" 
                  class="text-red-400 hover:text-red-300 text-sm"
                >
                  取消
                </button>
              </td>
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
    <!-- 自定义确认弹窗 -->
    <div v-if="showConfirmModal" class="modal-overlay" @click.self="showConfirmModal = false">
      <div class="modal-content max-w-sm">
        <div class="p-5 border-b border-slate-700 bg-slate-800/50">
          <h3 class="text-lg font-semibold text-white">确认操作</h3>
        </div>
        <div class="p-6 text-slate-300">
          确定要取消此订单吗？此操作无法撤销。
        </div>
        <div class="p-4 border-t border-slate-700 bg-slate-800/30 flex justify-end gap-3">
          <button @click="showConfirmModal = false" class="btn-secondary px-6">取消</button>
          <button @click="confirmCancel" class="btn-primary bg-red-600 hover:bg-red-700 px-6">
            确定取消
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { orderApi } from '../api'

const showToast = inject('showToast')

const orders = ref([])
const loading = ref(true)
const keyword = ref('')
const statusFilter = ref('')
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const getPaymentText = (method) => {
  const map = { alipay: '支付宝', wechat: '微信支付' }
  return map[method] || method
}

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleString('zh-CN')
}

const fetchOrders = async () => {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (keyword.value) params.keyword = keyword.value
    if (statusFilter.value) params.status = statusFilter.value
    const res = await orderApi.getOrders(params)
    orders.value = res.data || []
    total.value = res.total || 0
  } catch (e) {
    showToast('获取数据失败', 'error')
  } finally {
    loading.value = false
  }
}

const changePage = (newPage) => {
  page.value = newPage
  fetchOrders()
}

const handleStatusChange = async (id, status) => {
  try {
    await orderApi.updateOrder(id, { status })
    showToast('状态已更新', 'success')
    fetchOrders()
  } catch (e) {
    showToast(e.detail || '更新失败', 'error')
  }
}

const showConfirmModal = ref(false)
const orderToCancel = ref(null)

const resetSearch = () => {
  keyword.value = ''
  statusFilter.value = ''
  page.value = 1
  fetchOrders()
}

const handleCancel = (id) => {
  orderToCancel.value = id
  showConfirmModal.value = true
}

const confirmCancel = async () => {
  if (!orderToCancel.value) return
  
  try {
    await orderApi.cancelOrder(orderToCancel.value)
    showToast('订单已取消', 'success')
    fetchOrders()
  } catch (e) {
    showToast(e.detail || '取消失败', 'error')
  } finally {
    showConfirmModal.value = false
    orderToCancel.value = null
  }
}

onMounted(() => {
  fetchOrders()
})
</script>
