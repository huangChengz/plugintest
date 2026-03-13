import apiClient from './index'

export const login = (credentials) => {
  return apiClient.post('/auth/login', credentials)
}

export const register = (userData) => {
  return apiClient.post('/auth/register', userData)
}

export const logout = () => {
  return apiClient.post('/auth/logout')
}

export const getCurrentUser = () => {
  return apiClient.get('/auth/me')
}

export const updateProfile = (data) => {
  return apiClient.put('/auth/profile', data)
}
