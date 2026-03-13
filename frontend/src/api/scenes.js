import apiClient from './index'

export const getScenes = (params) => {
  return apiClient.get('/scenes', { params })
}

export const getScene = (id) => {
  return apiClient.get(`/scenes/${id}`)
}

export const createScene = (data) => {
  return apiClient.post('/scenes', data)
}

export const updateScene = (id, data) => {
  return apiClient.put(`/scenes/${id}`, data)
}

export const deleteScene = (id) => {
  return apiClient.delete(`/scenes/${id}`)
}
