import apiClient from './index'

export const getAIModels = (params) => {
  return apiClient.get('/ai-models', { params })
}

export const getAIModel = (id) => {
  return apiClient.get(`/ai-models/${id}`)
}

export const createAIModel = (data) => {
  return apiClient.post('/ai-models', data)
}

export const updateAIModel = (id, data) => {
  return apiClient.put(`/ai-models/${id}`, data)
}

export const deleteAIModel = (id) => {
  return apiClient.delete(`/ai-models/${id}`)
}
