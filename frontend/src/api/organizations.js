import apiClient from './index'

export const getOrganizations = (params) => {
  return apiClient.get('/organizations', { params })
}

export const getOrganization = (id) => {
  return apiClient.get(`/organizations/${id}`)
}

export const createOrganization = (data) => {
  return apiClient.post('/organizations', data)
}

export const updateOrganization = (id, data) => {
  return apiClient.put(`/organizations/${id}`, data)
}

export const deleteOrganization = (id) => {
  return apiClient.delete(`/organizations/${id}`)
}
