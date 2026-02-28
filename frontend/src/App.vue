<template>
  <div class="app">
    <router-view />
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useUserStore } from '@/stores/user'
import { useCartStore } from '@/stores/cart'

const userStore = useUserStore()
const cartStore = useCartStore()

onMounted(async () => {
  // Try to restore user session
  if (userStore.token) {
    try {
      await userStore.fetchProfile()
      await cartStore.fetchCart()
    } catch (error) {
      userStore.logout()
    }
  }
})
</script>

<style lang="scss">
.app {
  min-height: 100vh;
  background-color: #f5f5f5;
}
</style>
