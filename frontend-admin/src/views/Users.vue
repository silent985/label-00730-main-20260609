<template>
  <div class="space-y-6">
    <!-- 搜索栏 -->
    <div class="flex items-center gap-3">
      <input 
        v-model="keyword"
        type="text" 
        placeholder="搜索用户名/邮箱..." 
        class="input-admin"
        style="width: 200px;"
        @keyup.enter="fetchUsers"
      />
      <button @click="fetchUsers" class="btn-secondary">搜索</button>
      <button @click="resetSearch" class="btn-secondary ml-2">重置</button>
    </div>

    <!-- 用户列表 -->
    <div class="glass-card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="table-admin">
          <thead class="bg-slate-800/50">
            <tr>
              <th>ID</th>
              <th>用户</th>
              <th>邮箱</th>
              <th>角色</th>
              <th>状态</th>
              <th>注册时间</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="8" class="text-center py-8">
                <span class="loading-spinner"></span>
              </td>
            </tr>
            <tr v-else-if="users.length === 0">
              <td colspan="8" class="text-center py-8 text-slate-400">暂无数据</td>
            </tr>
            <tr v-for="user in users" :key="user.id">
              <td>{{ user.id }}</td>
              <td>
                <div class="flex items-center gap-3">
                  <div class="w-8 h-8 bg-gradient-to-br from-cyan-400 to-blue-600 rounded-full flex items-center justify-center">
                    <span class="text-white text-sm">{{ user.nickname?.charAt(0) || 'U' }}</span>
                  </div>
                  <div>
                    <div class="font-medium text-white">{{ user.username }}</div>
                    <div class="text-xs text-slate-400">{{ user.nickname }}</div>
                  </div>
                </div>
              </td>
              <td>{{ user.email }}</td>
              <td>
                <span :class="['badge', user.role === 'admin' ? 'bg-amber-500/20 text-amber-400' : 'bg-slate-500/20 text-slate-300']">
                  {{ user.role === 'admin' ? '管理员' : '用户' }}
                </span>
              </td>
              <td>
                <span :class="['badge', user.is_active ? 'bg-emerald-500/20 text-emerald-400' : 'bg-red-500/20 text-red-400']">
                  {{ user.is_active ? '正常' : '禁用' }}
                </span>
              </td>
              <td class="text-xs">{{ formatDate(user.created_at) }}</td>
              <td>
                <div class="flex gap-2">
                  <button @click="openModal(user)" class="text-cyan-400 hover:text-cyan-300">编辑</button>
                  <button 
                    v-if="user.role !== 'admin'"
                    @click="handleDelete(user.id)" 
                    class="text-red-400 hover:text-red-300"
                  >
                    删除
                  </button>
                </div>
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

    <!-- 编辑模态框 -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal-content max-w-md">
        <!-- 标题栏 -->
        <div class="p-5 border-b border-slate-700 bg-slate-800/50">
          <div class="flex items-center gap-3">
            <div class="w-10 h-10 bg-gradient-to-br from-cyan-400 to-blue-600 rounded-full flex items-center justify-center">
              <span class="text-white font-semibold">{{ editingUser?.nickname?.charAt(0) || 'U' }}</span>
            </div>
            <div>
              <h3 class="text-lg font-semibold text-white">编辑用户</h3>
              <p class="text-sm text-slate-400">{{ editingUser?.username }}</p>
            </div>
          </div>
        </div>

        <!-- 表单 -->
        <form @submit.prevent="handleSubmit" class="p-5 space-y-5">
          <!-- 昵称 -->
          <div>
            <label class="block text-sm text-slate-300 mb-2">昵称</label>
            <input v-model="form.nickname" type="text" class="input-admin" placeholder="用户昵称" />
          </div>

          <!-- 邮箱 -->
          <div>
            <label class="block text-sm text-slate-300 mb-2">邮箱</label>
            <input v-model="form.email" type="email" class="input-admin" placeholder="user@example.com" />
          </div>

          <!-- 角色 -->
          <div>
            <label class="block text-sm text-slate-300 mb-2">角色</label>
            <select v-model="form.role" class="select-admin">
              <option value="user">普通用户</option>
              <option value="admin">管理员</option>
            </select>
          </div>

          <!-- 账户状态 -->
          <div class="p-4 bg-slate-900/50 rounded-lg">
            <label class="flex items-center justify-between cursor-pointer group">
              <div>
                <span class="text-white font-medium">账户状态</span>
                <p class="text-sm text-slate-400">{{ form.is_active ? '账户已启用，可正常登录' : '账户已禁用，无法登录' }}</p>
              </div>
              <div class="relative">
                <input v-model="form.is_active" type="checkbox" class="sr-only peer" />
                <div class="w-11 h-6 bg-slate-600 rounded-full peer peer-checked:bg-cyan-500 transition-colors"></div>
                <div class="absolute left-1 top-1 w-4 h-4 bg-white rounded-full transition-transform peer-checked:translate-x-5"></div>
              </div>
            </label>
          </div>
        </form>

        <!-- 操作按钮 -->
        <div class="p-4 border-t border-slate-700 bg-slate-800/30 flex justify-end gap-3">
          <button @click="showModal = false" class="btn-secondary px-6">取消</button>
          <button @click="handleSubmit" :disabled="submitLoading" class="btn-primary px-6">
            {{ submitLoading ? '保存中...' : '保存' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, inject } from 'vue'
import { userApi } from '../api'

const showToast = inject('showToast')

const users = ref([])
const loading = ref(true)
const keyword = ref('')
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const showModal = ref(false)
const editingUser = ref(null)
const submitLoading = ref(false)
const form = ref({})

const formatDate = (dateStr) => {
  return new Date(dateStr).toLocaleDateString('zh-CN')
}

const fetchUsers = async () => {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (keyword.value) params.keyword = keyword.value
    const res = await userApi.getUsers(params)
    users.value = res.data || []
    total.value = res.total || 0
  } catch (e) {
    showToast('获取数据失败', 'error')
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  keyword.value = ''
  page.value = 1
  fetchUsers()
}

const changePage = (newPage) => {
  page.value = newPage
  fetchUsers()
}

const openModal = (user) => {
  editingUser.value = user
  form.value = {
    nickname: user.nickname,
    email: user.email,
    role: user.role,
    is_active: user.is_active
  }
  showModal.value = true
}

const handleSubmit = async () => {
  submitLoading.value = true
  try {
    await userApi.updateUser(editingUser.value.id, form.value)
    showToast('更新成功', 'success')
    showModal.value = false
    fetchUsers()
  } catch (e) {
    showToast(e.detail || '更新失败', 'error')
  } finally {
    submitLoading.value = false
  }
}

const handleDelete = async (id) => {
  if (!confirm('确定要删除此用户吗？')) return
  try {
    await userApi.deleteUser(id)
    showToast('删除成功', 'success')
    fetchUsers()
  } catch (e) {
    showToast(e.detail || '删除失败', 'error')
  }
}

onMounted(() => {
  fetchUsers()
})
</script>
