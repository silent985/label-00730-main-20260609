<template>
  <div class="space-y-6">
    <!-- 顶部操作栏 -->
    <div class="flex items-center justify-between">
      <div class="flex items-center gap-3">
        <input 
          v-model="keyword"
          type="text" 
          placeholder="搜索游戏..." 
          class="input-admin"
          style="width: 200px;"
          @keyup.enter="fetchGames"
        />
        <button @click="fetchGames" class="btn-secondary">搜索</button>
        <button @click="resetSearch" class="btn-secondary ml-2">重置</button>
      </div>
      <button @click="openModal()" class="btn-primary">
        <svg class="w-5 h-5 inline mr-1" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6" />
        </svg>
        添加游戏
      </button>
    </div>

    <!-- 游戏列表 -->
    <div class="glass-card overflow-hidden">
      <div class="overflow-x-auto">
        <table class="table-admin">
          <thead class="bg-slate-800/50">
            <tr>
              <th>ID</th>
              <th>游戏</th>
              <th>分类</th>
              <th>价格</th>
              <th>库存</th>
              <th>销量</th>
              <th>状态</th>
              <th>操作</th>
            </tr>
          </thead>
          <tbody>
            <tr v-if="loading">
              <td colspan="8" class="text-center py-8">
                <span class="loading-spinner"></span>
              </td>
            </tr>
            <tr v-else-if="games.length === 0">
              <td colspan="8" class="text-center py-8 text-slate-400">暂无数据</td>
            </tr>
            <tr v-for="game in games" :key="game.id">
              <td>{{ game.id }}</td>
              <td>
                <div class="flex items-center gap-3">
                  <img :src="game.cover_image" class="w-16 h-10 object-cover rounded" />
                  <div>
                    <div class="font-medium text-white">{{ game.name }}</div>
                    <div class="text-xs text-slate-400">{{ game.developer }}</div>
                  </div>
                </div>
              </td>
              <td>{{ game.category }}</td>
              <td>
                <span class="text-cyan-400">¥{{ (game.price / 100).toFixed(2) }}</span>
              </td>
              <td>{{ game.stock }}</td>
              <td>{{ game.sales }}</td>
              <td>
                <span :class="['badge', game.is_active ? 'bg-emerald-500/20 text-emerald-400' : 'bg-slate-500/20 text-slate-400']">
                  {{ game.is_active ? '上架' : '下架' }}
                </span>
              </td>
              <td>
                <div class="flex gap-2">
                  <button @click="openModal(game)" class="text-cyan-400 hover:text-cyan-300">编辑</button>
                  <button @click="handleDelete(game.id)" class="text-red-400 hover:text-red-300">删除</button>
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

    <!-- 编辑/添加模态框 -->
    <div v-if="showModal" class="modal-overlay" @click.self="showModal = false">
      <div class="modal-content max-w-xl">
        <div class="p-5 border-b border-slate-700 bg-slate-800/50">
          <h3 class="text-lg font-semibold text-white">{{ editingGame ? '编辑游戏' : '添加游戏' }}</h3>
        </div>
        <form @submit.prevent="handleSubmit" class="p-5 space-y-5 max-h-[70vh] overflow-y-auto">
          <!-- 名称和分类 -->
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm text-slate-300 mb-2">游戏名称 <span class="text-cyan-400">*</span></label>
              <input v-model="form.name" type="text" class="input-admin w-full" required />
            </div>
            <div>
              <label class="block text-sm text-slate-300 mb-2">分类</label>
              <select v-model="form.category" class="select-admin w-full">
                <option value="动作">动作</option>
                <option value="冒险">冒险</option>
                <option value="角色扮演">角色扮演</option>
                <option value="射击">射击</option>
                <option value="策略">策略</option>
                <option value="体育">体育</option>
                <option value="竞速">竞速</option>
                <option value="模拟">模拟</option>
                <option value="休闲">休闲</option>
              </select>
            </div>
          </div>

          <!-- 封面图片上传 -->
          <div>
            <label class="block text-sm text-slate-300 mb-2">封面图片</label>
            <div 
              class="upload-area" 
              :class="{ 'upload-area--has-image': form.cover_image, 'upload-area--uploading': uploading }"
              @click="triggerFileInput"
              @dragover.prevent
              @drop.prevent="handleDrop"
            >
              <input 
                ref="fileInputRef" 
                type="file" 
                accept="image/jpeg,image/png,image/gif,image/webp" 
                class="hidden" 
                @change="handleFileSelect" 
              />
              <!-- 上传中 -->
              <div v-if="uploading" class="flex flex-col items-center gap-2">
                <span class="loading-spinner"></span>
                <span class="text-sm text-slate-400">上传中...</span>
              </div>
              <!-- 已有图片预览 -->
              <div v-else-if="form.cover_image" class="upload-preview">
                <img :src="form.cover_image" class="upload-preview-img" />
                <div class="upload-preview-overlay">
                  <span class="text-sm text-white">点击更换图片</span>
                </div>
              </div>
              <!-- 空状态 -->
              <div v-else class="flex flex-col items-center gap-2 py-4">
                <svg class="w-10 h-10 text-slate-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                </svg>
                <span class="text-sm text-slate-400">点击或拖拽上传图片</span>
                <span class="text-xs text-slate-500">支持 JPG/PNG/GIF/WEBP，最大 5MB</span>
              </div>
            </div>
          </div>

          <!-- 游戏描述 -->
          <div>
            <label class="block text-sm text-slate-300 mb-2">游戏描述</label>
            <textarea v-model="form.description" rows="3" class="input-admin w-full resize-none" placeholder="请输入游戏描述..."></textarea>
          </div>

          <!-- 价格信息 -->
          <div class="grid grid-cols-3 gap-4">
            <div>
              <label class="block text-sm text-slate-300 mb-2">价格(分) <span class="text-cyan-400">*</span></label>
              <input v-model.number="form.price" type="number" class="input-admin w-full" required min="0" />
            </div>
            <div>
              <label class="block text-sm text-slate-300 mb-2">原价(分)</label>
              <input v-model.number="form.original_price" type="number" class="input-admin w-full" min="0" />
            </div>
            <div>
              <label class="block text-sm text-slate-300 mb-2">库存</label>
              <input v-model.number="form.stock" type="number" class="input-admin w-full" min="0" />
            </div>
          </div>

          <!-- 开发商和发行商 -->
          <div class="grid grid-cols-2 gap-4">
            <div>
              <label class="block text-sm text-slate-300 mb-2">开发商</label>
              <input v-model="form.developer" type="text" class="input-admin w-full" placeholder="开发商名称" />
            </div>
            <div>
              <label class="block text-sm text-slate-300 mb-2">发行商</label>
              <input v-model="form.publisher" type="text" class="input-admin w-full" placeholder="发行商名称" />
            </div>
          </div>

          <!-- 发行日期和开关 -->
          <div class="grid grid-cols-2 gap-4 items-end">
            <div>
              <label class="block text-sm text-slate-300 mb-2">发行日期</label>
              <div class="date-picker-wrapper" @click="openDatePicker">
                <input 
                  ref="dateInputRef" 
                  v-model="form.release_date" 
                  type="date" 
                  class="input-admin w-full cursor-pointer" 
                  @keydown.prevent
                />
              </div>
            </div>
            <div class="flex items-center gap-6 pb-2">
              <label class="flex items-center gap-2 cursor-pointer group">
                <input v-model="form.is_featured" type="checkbox" class="w-4 h-4 rounded border-slate-500 bg-slate-700 text-cyan-500 focus:ring-cyan-500 focus:ring-offset-0" />
                <span class="text-slate-300 group-hover:text-white transition-colors">推荐</span>
              </label>
              <label class="flex items-center gap-2 cursor-pointer group">
                <input v-model="form.is_active" type="checkbox" class="w-4 h-4 rounded border-slate-500 bg-slate-700 text-cyan-500 focus:ring-cyan-500 focus:ring-offset-0" />
                <span class="text-slate-300 group-hover:text-white transition-colors">上架</span>
              </label>
            </div>
          </div>
        </form>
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
import { ref, onMounted, inject, nextTick } from 'vue'
import { gameApi } from '../api'

const showToast = inject('showToast')

const games = ref([])
const loading = ref(true)
const keyword = ref('')
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const showModal = ref(false)
const editingGame = ref(null)
const submitLoading = ref(false)
const form = ref({})
const uploading = ref(false)
const fileInputRef = ref(null)
const dateInputRef = ref(null)

const defaultForm = {
  name: '',
  description: '',
  cover_image: 'https://images.unsplash.com/photo-1542751371-adc38448a05e?w=400',
  price: 0,
  original_price: 0,
  category: '动作',
  developer: '',
  publisher: '',
  release_date: '2024-01-01',
  stock: 999,
  is_featured: false,
  is_active: true
}

const fetchGames = async () => {
  loading.value = true
  try {
    const params = { page: page.value, page_size: pageSize.value }
    if (keyword.value) params.keyword = keyword.value
    const res = await gameApi.getGames(params)
    games.value = res.data || []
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
  fetchGames()
}

const changePage = (newPage) => {
  page.value = newPage
  fetchGames()
}

const openModal = (game = null) => {
  editingGame.value = game
  form.value = game ? { ...game } : { ...defaultForm }
  showModal.value = true
  // 重置文件输入
  nextTick(() => {
    if (fileInputRef.value) fileInputRef.value.value = ''
  })
}

const handleSubmit = async () => {
  submitLoading.value = true
  try {
    if (editingGame.value) {
      await gameApi.updateGame(editingGame.value.id, form.value)
      showToast('更新成功', 'success')
    } else {
      await gameApi.createGame(form.value)
      showToast('添加成功', 'success')
    }
    showModal.value = false
    fetchGames()
  } catch (e) {
    showToast(e.detail || '操作失败', 'error')
  } finally {
    submitLoading.value = false
  }
}

const handleDelete = async (id) => {
  if (!confirm('确定要删除此游戏吗？')) return
  try {
    await gameApi.deleteGame(id)
    showToast('删除成功', 'success')
    fetchGames()
  } catch (e) {
    showToast(e.detail || '删除失败', 'error')
  }
}

// 图片上传
const triggerFileInput = () => {
  if (fileInputRef.value) fileInputRef.value.click()
}

const handleFileSelect = async (e) => {
  const file = e.target.files?.[0]
  if (file) await uploadImage(file)
}

const handleDrop = async (e) => {
  const file = e.dataTransfer.files?.[0]
  if (file && file.type.startsWith('image/')) await uploadImage(file)
}

const uploadImage = async (file) => {
  if (file.size > 5 * 1024 * 1024) {
    showToast('文件大小不能超过 5MB', 'error')
    return
  }
  uploading.value = true
  try {
    const res = await gameApi.uploadImage(file)
    form.value.cover_image = res.data.url
    showToast('图片上传成功', 'success')
  } catch (e) {
    showToast('图片上传失败', 'error')
  } finally {
    uploading.value = false
  }
}

// 日期选择器
const openDatePicker = () => {
  if (dateInputRef.value) {
    dateInputRef.value.showPicker()
  }
}

onMounted(() => {
  fetchGames()
})
</script>
