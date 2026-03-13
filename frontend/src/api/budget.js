import apiClient from './index'

export const getBudgetSummary = (projectId) => {
  return apiClient.get('/budget/summary', { params: { project_id: projectId } })
}

export const getBudgetDetails = (projectId) => {
  return apiClient.get('/budget/details', { params: { project_id: projectId } })
}

export const exportBudgetExcel = (projectId) => {
  return apiClient.get('/budget/export', {
    params: { project_id: projectId },
    responseType: 'blob'
  })
}
