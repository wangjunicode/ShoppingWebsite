import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { cartApi } from '@/api/cart'
import { useUserStore } from './user'

export const useCartStore = defineStore('cart', () => {
  const items = ref([])
  const loading = ref(false)

  const totalCount = computed(() => items.value.reduce((sum, item) => sum + item.quantity, 0))
  const totalAmount = computed(() => items.value.reduce((sum, item) => sum + item.subtotal, 0))

  // Local storage key
  const LOCAL_CART_KEY = 'local_cart'

  function getLocalCart() {
    const data = localStorage.getItem(LOCAL_CART_KEY)
    return data ? JSON.parse(data) : []
  }

  function setLocalCart(cart) {
    localStorage.setItem(LOCAL_CART_KEY, JSON.stringify(cart))
  }

  function clearLocalCart() {
    localStorage.removeItem(LOCAL_CART_KEY)
  }

  async function fetchCart() {
    const userStore = useUserStore()
    if (!userStore.isLoggedIn) {
      items.value = getLocalCart()
      return
    }

    loading.value = true
    try {
      const response = await cartApi.getCart()
      items.value = response.items
    } finally {
      loading.value = false
    }
  }

  async function addItem(productId, specId, quantity = 1) {
    const userStore = useUserStore()
    
    if (!userStore.isLoggedIn) {
      // Add to local cart
      const localCart = getLocalCart()
      const existing = localCart.find(
        item => item.product_id === productId && item.spec_id === specId
      )
      if (existing) {
        existing.quantity += quantity
      } else {
        localCart.push({ product_id: productId, spec_id: specId, quantity })
      }
      setLocalCart(localCart)
      items.value = localCart
      return
    }

    loading.value = true
    try {
      const response = await cartApi.addItem({ product_id: productId, spec_id: specId, quantity })
      items.value = response.items
    } finally {
      loading.value = false
    }
  }

  async function updateItemQuantity(itemId, quantity) {
    const userStore = useUserStore()
    
    if (!userStore.isLoggedIn) {
      const localCart = getLocalCart()
      const item = localCart.find(i => i.id === itemId)
      if (item) {
        item.quantity = quantity
        setLocalCart(localCart)
        items.value = localCart
      }
      return
    }

    loading.value = true
    try {
      const response = await cartApi.updateItem(itemId, { quantity })
      items.value = response.items
    } finally {
      loading.value = false
    }
  }

  async function removeItem(itemId) {
    const userStore = useUserStore()
    
    if (!userStore.isLoggedIn) {
      const localCart = getLocalCart()
      const index = localCart.findIndex(i => i.id === itemId)
      if (index > -1) {
        localCart.splice(index, 1)
        setLocalCart(localCart)
        items.value = localCart
      }
      return
    }

    loading.value = true
    try {
      const response = await cartApi.removeItem(itemId)
      items.value = response.items
    } finally {
      loading.value = false
    }
  }

  async function mergeLocalCart() {
    const localCart = getLocalCart()
    if (localCart.length === 0) return

    try {
      const response = await cartApi.mergeCart({ items: localCart })
      items.value = response.items
      clearLocalCart()
    } catch (error) {
      console.error('Failed to merge cart:', error)
    }
  }

  function clearCart() {
    items.value = []
    clearLocalCart()
  }

  return {
    items,
    loading,
    totalCount,
    totalAmount,
    fetchCart,
    addItem,
    updateItemQuantity,
    removeItem,
    mergeLocalCart,
    clearCart
  }
})
