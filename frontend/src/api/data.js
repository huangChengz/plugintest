import apiClient from './index'

export const getDataList = (params) => {
  return apiClient.get('/data', { params })
}

export const getData = (id) => {
  return apiClient.get(`/data/${id}`)
}

export const createData = (data) => {
  return apiClient.post('/data', data)
}

export const updateData = (id, data) => {
  return apiClient.put(`/data/${id}`, data)
}

export const deleteData = (id) => {
  return apiClient.delete(`/data/${id}`)
}
