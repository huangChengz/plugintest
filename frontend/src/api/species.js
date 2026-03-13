import apiClient from './index'

export const getSpecies = (params) => {
  return apiClient.get('/species', { params })
}

export const getSpeciesItem = (id) => {
  return apiClient.get(`/species/${id}`)
}

export const createSpecies = (data) => {
  return apiClient.post('/species', data)
}

export const updateSpecies = (id, data) => {
  return apiClient.put(`/species/${id}`, data)
}

export const deleteSpecies = (id) => {
  return apiClient.delete(`/species/${id}`)
}
