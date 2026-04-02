import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi, type User } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const user = ref<User | null>(null)
  const token = ref<string | null>(localStorage.getItem('access_token'))

  const isAuthenticated = computed(() => !!token.value)

  // 设置用户信息
  function setUser(userData: User) {
    user.value = userData
  }

  // 设置token
  function setToken(tokenValue: string) {
    token.value = tokenValue
    localStorage.setItem('access_token', tokenValue)
  }

  // 清除用户信息
  function clearUser() {
    user.value = null
    token.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('user')
  }

  // 登录
  async function login(username: string, password: string) {
    const response = await authApi.login({ username, password })
    setToken(response.data.access_token)
    setUser(response.data.user)
    localStorage.setItem('user', JSON.stringify(response.data.user))
    return response.data
  }

  // 注册
  async function register(username: string, email: string, password: string) {
    const response = await authApi.register({ username, email, password })
    setToken(response.data.access_token)
    setUser(response.data.user)
    localStorage.setItem('user', JSON.stringify(response.data.user))
    return response.data
  }

  // 登出
  async function logout() {
    try {
      await authApi.logout()
    } finally {
      clearUser()
    }
  }

  // 获取当前用户信息
  async function fetchCurrentUser() {
    if (token.value) {
      const response = await authApi.getCurrentUser()
      setUser(response.data)
      return response.data
    }
    return null
  }

  // 初始化用户信息
  async function initUser() {
    const storedUser = localStorage.getItem('user')
    if (storedUser && token.value) {
      user.value = JSON.parse(storedUser)
    } else if (token.value) {
      await fetchCurrentUser()
    }
  }

  return {
    user,
    token,
    isAuthenticated,
    setUser,
    setToken,
    clearUser,
    login,
    register,
    logout,
    fetchCurrentUser,
    initUser,
  }
})