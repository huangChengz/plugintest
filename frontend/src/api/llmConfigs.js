import apiClient from './index'

export const getLLMConfigs = (params) => {
  return apiClient.get('/llm-configs', { params })
}

export const getLLMConfig = (id) => {
  return apiClient.get(`/llm-configs/${id}`)
}

export const createLLMConfig = (data) => {
  return apiClient.post('/llm-configs', data)
}

export const updateLLMConfig = (id, data) => {
  return apiClient.put(`/llm-configs/${id}`, data)
}

export const deleteLLMConfig = (id) => {
  return apiClient.delete(`/llm-configs/${id}`)
}

export const testLLMConfig = (id) => {
  return apiClient.post(`/llm-configs/${id}/test`)
}
