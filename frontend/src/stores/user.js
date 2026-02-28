import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const user = ref(null)
  const token = ref(localStorage.getItem('token') || '')

  const isLoggedIn = computed(() => !!token.value && !!user.value)
  const isAdmin = computed(() => user.value?.role === 'admin')

  function setToken(newToken) {
    token.value = newToken
    if (newToken) {
      localStorage.setItem('token', newToken)
    } else {
      localStorage.removeItem('token')
    }
  }

  function setUser(newUser) {
    user.value = newUser
  }

  async function login(credentials) {
    const response = await authApi.login(credentials)
    setToken(response.access_token)
    setUser(response.user)
    return response
  }

  async function register(data) {
    const response = await authApi.register(data)
    setToken(response.access_token)
    setUser(response.user)
    return response
  }

  async function fetchProfile() {
    const response = await authApi.getProfile()
    setUser(response)
    return response
  }

  async function updateProfile(data) {
    const response = await authApi.updateProfile(data)
    setUser(response)
    return response
  }

  async function updatePassword(data) {
    return await authApi.updatePassword(data)
  }

  function logout() {
    setToken('')
    setUser(null)
  }

  return {
    user,
    token,
    isLoggedIn,
    isAdmin,
    login,
    register,
    fetchProfile,
    updateProfile,
    updatePassword,
    logout
  }
})
