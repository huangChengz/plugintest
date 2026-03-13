import apiClient from './index'

export const getEquipmentList = (params) => {
  return apiClient.get('/equipment', { params })
}

export const getEquipment = (id) => {
  return apiClient.get(`/equipment/${id}`)
}

export const createEquipment = (data) => {
  return apiClient.post('/equipment', data)
}

export const updateEquipment = (id, data) => {
  return apiClient.put(`/equipment/${id}`, data)
}

export const deleteEquipment = (id) => {
  return apiClient.delete(`/equipment/${id}`)
}
