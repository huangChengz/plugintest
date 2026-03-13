import apiClient from './index'

export const getReviews = (params) => {
  return apiClient.get('/reviews', { params })
}

export const getReview = (id) => {
  return apiClient.get(`/reviews/${id}`)
}

export const createReview = (data) => {
  return apiClient.post('/reviews', data)
}

export const updateReview = (id, data) => {
  return apiClient.put(`/reviews/${id}`, data)
}

export const submitForReview = (contentId) => {
  return apiClient.post(`/reviews/submit/${contentId}`)
}

export const approveReview = (id, data) => {
  return apiClient.post(`/reviews/${id}/approve`, data)
}

export const rejectReview = (id, data) => {
  return apiClient.post(`/reviews/${id}/reject`, data)
}
