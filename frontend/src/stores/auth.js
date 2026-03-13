import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login as apiLogin, register as apiRegister, logout as apiLogout } from '@/api/auth'

export const useAuthStore = defineStore('auth', () => {
  // Safely parse user from localStorage
  const getStoredUser = () => {
    const stored = localStorage.getItem('user')
    if (!stored || stored === 'undefined' || stored === 'null') return null
    try {
      return JSON.parse(stored)
    } catch {
      return null
    }
  }

  const token = ref(localStorage.getItem('access_token') || '')
  const user = ref(getStoredUser())

  const isAuthenticated = computed(() => !!token.value)

  async function login(credentials) {
    const response = await apiLogin(credentials)
    token.value = response.data.access_token
    user.value = { username: credentials.username }
    localStorage.setItem('access_token', token.value)
    localStorage.setItem('user', JSON.stringify(user.value))
    return response
  }

  async function register(userData) {
    const response = await apiRegister(userData)
    return response
  }

  async function logout() {
    try {
      await apiLogout()
    } finally {
      token.value = ''
      user.value = null
      localStorage.removeItem('access_token')
      localStorage.removeItem('user')
    }
  }

  function setAuth(authToken, authUser) {
    token.value = authToken
    user.value = authUser
    localStorage.setItem('access_token', authToken)
    localStorage.setItem('user', JSON.stringify(authUser))
  }

  return {
    token,
    user,
    isAuthenticated,
    login,
    register,
    logout,
    setAuth
  }
})
