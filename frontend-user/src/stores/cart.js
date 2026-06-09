import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { cartApi } from '../api'

export const useCartStore = defineStore('cart', () => {
  const items = ref([])
  const loading = ref(false)
  
  const count = computed(() => items.value.reduce((sum, item) => sum + item.quantity, 0))
  const total = computed(() => items.value.reduce((sum, item) => {
    return sum + (item.game?.price || 0) * item.quantity
  }, 0))
  
  // 获取购物车
  const fetchCart = async () => {
    loading.value = true
    try {
      const res = await cartApi.getCart()
      items.value = res.data || []
    } catch (e) {
      console.error('获取购物车失败', e)
    } finally {
      loading.value = false
    }
  }
  
  // 添加到购物车
  const addItem = async (gameId, quantity = 1) => {
    loading.value = true
    try {
      await cartApi.addItem({ game_id: gameId, quantity })
      await fetchCart()
      return true
    } catch (e) {
      console.error('添加失败', e)
      throw e
    } finally {
      loading.value = false
    }
  }
  
  // 更新数量
  const updateQuantity = async (itemId, quantity) => {
    loading.value = true
    try {
      await cartApi.updateItem(itemId, { quantity })
      await fetchCart()
    } catch (e) {
      console.error('更新失败', e)
      throw e
    } finally {
      loading.value = false
    }
  }
  
  // 删除项
  const removeItem = async (itemId) => {
    loading.value = true
    try {
      await cartApi.removeItem(itemId)
      await fetchCart()
    } catch (e) {
      console.error('删除失败', e)
      throw e
    } finally {
      loading.value = false
    }
  }
  
  // 清空购物车
  const clearCart = () => {
    items.value = []
  }
  
  return {
    items,
    loading,
    count,
    total,
    fetchCart,
    addItem,
    updateQuantity,
    removeItem,
    clearCart
  }
})
