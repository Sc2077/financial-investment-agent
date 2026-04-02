import apiClient from './index'

export interface LoginRequest {
  username: string
  password: string
}

export interface RegisterRequest {
  username: string
  email: string
  password: string
}

export interface User {
  id: string
  username: string
  email: string
  created_at: string
}

export interface LoginResponse {
  access_token: string
  token_type: string
  user: User
}

export const authApi = {
  // 用户登录
  login(data: LoginRequest) {
    return apiClient.post<LoginResponse>('/api/auth/login', data)
  },

  // 用户注册
  register(data: RegisterRequest) {
    return apiClient.post<LoginResponse>('/api/auth/register', data)
  },

  // 获取当前用户信息
  getCurrentUser() {
    return apiClient.get<User>('/api/auth/me')
  },

  // 用户登出
  logout() {
    return apiClient.post('/api/auth/logout')
  },
}