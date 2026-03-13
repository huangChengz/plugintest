<template>
  <div class="page-container">
    <!-- Header -->
    <header class="page-header">
      <div class="header-content">
        <div class="header-title">
          <h1>项目管理</h1>
          <p class="subtitle">管理您的育种科研申报项目</p>
        </div>
        <button class="btn-primary" @click="showCreateDialog = true">
          <span>+</span> 新建项目
        </button>
      </div>
    </header>

    <!-- Filters -->
    <div class="filters-bar">
      <div class="search-box">
        <span class="search-icon">🔍</span>
        <input
          v-model="searchQuery"
          type="text"
          placeholder="搜索项目..."
          @input="handleSearch"
        />
      </div>
      <div class="filter-tags">
        <button
          v-for="status in statusFilters"
          :key="status.value"
          class="filter-tag"
          :class="{ active: currentStatus === status.value }"
          @click="currentStatus = status.value"
        >
          {{ status.label }}
        </button>
      </div>
    </div>

    <!-- Projects Grid -->
    <div class="projects-grid" v-if="!loading">
      <div v-if="projects.length === 0" class="empty-state">
        <div class="empty-icon">📋</div>
        <h3>暂无项目</h3>
        <p>创建您的第一个育种科研项目</p>
        <button class="btn-primary" @click="showCreateDialog = true">创建项目</button>
      </div>
      <div v-else v-for="project in projects" :key="project.id" class="project-card">
        <div class="card-header">
          <div class="project-name">{{ project.name }}</div>
          <span class="status-badge" :class="project.status">{{ getStatusText(project.status) }}</span>
        </div>
        <div class="card-body">
          <div class="info-row">
            <span class="label">组织单位：</span>
            <span class="value">{{ project.organization?.name || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">创建时间：</span>
            <span class="value">{{ formatDate(project.created_at) }}</span>
          </div>
          <div class="info-row">
            <span class="label">场景数量：</span>
            <span class="value">{{ project.scene_count || 0 }}</span>
          </div>
        </div>
        <div class="card-footer">
          <button class="btn-text" @click="editProject(project)">编辑</button>
          <button class="btn-text" @click="viewProject(project)">查看详情</button>
          <button class="btn-text danger" @click="handleDelete(project)">删除</button>
        </div>
      </div>
    </div>

    <div v-else class="loading-state">
      <div class="spinner"></div>
      <p>加载中...</p>
    </div>

    <!-- Create/Edit Dialog -->
    <div v-if="showCreateDialog" class="dialog-overlay" @click.self="closeDialog">
      <div class="dialog">
        <div class="dialog-header">
          <h2>{{ editingProject ? '编辑项目' : '新建项目' }}</h2>
          <button class="close-btn" @click="closeDialog">×</button>
        </div>
        <form @submit.prevent="handleSubmit" class="dialog-body">
          <div class="form-group">
            <label>项目名称 *</label>
            <input v-model="form.name" type="text" required placeholder="请输入项目名称" />
          </div>
          <div class="form-group">
            <label>组织单位</label>
            <select v-model="form.organization_id">
              <option value="">请选择组织单位</option>
              <option v-for="org in organizations" :key="org.id" :value="org.id">
                {{ org.name }}
              </option>
            </select>
          </div>
          <div class="form-group">
            <label>描述</label>
            <textarea v-model="form.description" rows="4" placeholder="请输入项目描述"></textarea>
          </div>
          <div class="dialog-footer">
            <button type="button" class="btn-secondary" @click="closeDialog">取消</button>
            <button type="submit" class="btn-primary">{{ editingProject ? '保存' : '创建' }}</button>
          </div>
        </form>
      </div>
    </div>

    <!-- Pagination -->
    <div v-if="totalPages > 1" class="pagination">
      <button :disabled="currentPage === 1" @click="currentPage--">上一页</button>
      <span>{{ currentPage }} / {{ totalPages }}</span>
      <button :disabled="currentPage === totalPages" @click="currentPage++">下一页</button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { getProjects, createProject, updateProject, deleteProject } from '@/api/projects'
import { getOrganizations } from '@/api/organizations'

const loading = ref(true)
const projects = ref([])
const organizations = ref([])
const showCreateDialog = ref(false)
const editingProject = ref(null)

const searchQuery = ref('')
const currentStatus = ref('')
const currentPage = ref(1)
const pageSize = ref(12)
const totalPages = ref(1)

const statusFilters = [
  { value: '', label: '全部' },
  { value: 'draft', label: '草稿' },
  { value: 'submitted', label: '已提交' },
  { value: 'reviewing', label: '审核中' },
  { value: 'approved', label: '已通过' },
  { value: 'rejected', label: '已驳回' }
]

const form = ref({
  name: '',
  organization_id: '',
  description: ''
})

const getStatusText = (status) => {
  const map = {
    draft: '草稿',
    submitted: '已提交',
    reviewing: '审核中',
    approved: '已通过',
    rejected: '已驳回'
  }
  return map[status] || status
}

const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleDateString('zh-CN')
}

const loadProjects = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value,
      search: searchQuery.value,
      status: currentStatus.value
    }
    const res = await getProjects(params)
    projects.value = res.data.items || []
    totalPages.value = Math.ceil((res.data.total || 0) / pageSize.value)
  } catch (error) {
    console.error('Failed to load projects:', error)
  } finally {
    loading.value = false
  }
}

const loadOrganizations = async () => {
  try {
    const res = await getOrganizations({ limit: 100 })
    organizations.value = res.data.items || []
  } catch (error) {
    console.error('Failed to load organizations:', error)
  }
}

const handleSearch = () => {
  currentPage.value = 1
  loadProjects()
}

const editProject = (project) => {
  editingProject.value = project
  form.value = {
    name: project.name,
    organization_id: project.organization_id,
    description: project.description || ''
  }
  showCreateDialog.value = true
}

const viewProject = (project) => {
  // Navigate to project detail or scenes
}

const closeDialog = () => {
  showCreateDialog.value = false
  editingProject.value = null
  form.value = { name: '', organization_id: '', description: '' }
}

const handleSubmit = async () => {
  try {
    if (editingProject.value) {
      await updateProject(editingProject.value.id, form.value)
    } else {
      await createProject(form.value)
    }
    closeDialog()
    loadProjects()
  } catch (error) {
    console.error('Failed to save project:', error)
    alert('保存失败')
  }
}

const handleDelete = async (project) => {
  if (!confirm(`确定要删除项目"${project.name}"吗？`)) return
  try {
    await deleteProject(project.id)
    loadProjects()
  } catch (error) {
    console.error('Failed to delete project:', error)
    alert('删除失败')
  }
}

watch([currentStatus, currentPage], () => {
  loadProjects()
})

onMounted(() => {
  loadProjects()
  loadOrganizations()
})
</script>

<style scoped>
.page-container {
  padding: 32px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.header-content {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.header-title h1 {
  font-size: 28px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.subtitle {
  font-size: 14px;
  color: var(--text-muted);
}

.btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: linear-gradient(135deg, var(--primary-color), var(--primary-dark));
  border: none;
  border-radius: 8px;
  color: white;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s ease;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.btn-secondary {
  padding: 12px 24px;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  color: var(--text-secondary);
  font-size: 14px;
  cursor: pointer;
}

.btn-secondary:hover {
  background: var(--hover-bg);
}

/* Filters */
.filters-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  gap: 16px;
}

.search-box {
  display: flex;
  align-items: center;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  padding: 0 16px;
  width: 300px;
}

.search-icon {
  font-size: 16px;
  margin-right: 8px;
}

.search-box input {
  flex: 1;
  padding: 12px 0;
  background: transparent;
  border: none;
  color: var(--text-primary);
  font-size: 14px;
}

.search-box input::placeholder {
  color: var(--text-muted);
}

.search-box input:focus {
  outline: none;
}

.filter-tags {
  display: flex;
  gap: 8px;
}

.filter-tag {
  padding: 8px 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 20px;
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.filter-tag:hover {
  border-color: var(--primary-color);
}

.filter-tag.active {
  background: var(--primary-color);
  border-color: var(--primary-color);
  color: white;
}

/* Projects Grid */
.projects-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.empty-state {
  grid-column: 1 / -1;
  text-align: center;
  padding: 80px 20px;
  background: var(--bg-card);
  border: 1px dashed var(--border-color);
  border-radius: 16px;
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 20px;
}

.empty-state h3 {
  font-size: 20px;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.empty-state p {
  color: var(--text-muted);
  margin-bottom: 24px;
}

.project-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.project-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2);
  border-color: var(--primary-color);
}

.card-header {
  padding: 20px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.project-name {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  flex: 1;
  margin-right: 12px;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
  white-space: nowrap;
}

.status-badge.draft {
  background: rgba(148, 163, 184, 0.2);
  color: #94a3b8;
}

.status-badge.submitted {
  background: rgba(59, 130, 246, 0.2);
  color: #3b82f6;
}

.status-badge.reviewing {
  background: rgba(245, 158, 11, 0.2);
  color: #f59e0b;
}

.status-badge.approved {
  background: rgba(16, 185, 129, 0.2);
  color: #10b981;
}

.status-badge.rejected {
  background: rgba(239, 68, 68, 0.2);
  color: #ef4444;
}

.card-body {
  padding: 20px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  font-size: 14px;
}

.info-row .label {
  color: var(--text-muted);
}

.info-row .value {
  color: var(--text-primary);
}

.card-footer {
  padding: 16px 20px;
  border-top: 1px solid var(--border-color);
  display: flex;
  gap: 12px;
}

.btn-text {
  padding: 8px 16px;
  background: transparent;
  border: none;
  color: var(--primary-color);
  font-size: 13px;
  cursor: pointer;
  border-radius: 6px;
  transition: all 0.2s ease;
}

.btn-text:hover {
  background: rgba(16, 185, 129, 0.1);
}

.btn-text.danger {
  color: var(--danger-color);
}

.btn-text.danger:hover {
  background: rgba(239, 68, 68, 0.1);
}

/* Loading */
.loading-state {
  text-align: center;
  padding: 80px 20px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-color);
  border-top-color: var(--primary-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin: 0 auto 16px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* Dialog */
.dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.dialog {
  background: var(--bg-card);
  border-radius: 16px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.dialog-header {
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.dialog-header h2 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.close-btn {
  width: 32px;
  height: 32px;
  background: transparent;
  border: none;
  color: var(--text-muted);
  font-size: 24px;
  cursor: pointer;
  border-radius: 6px;
}

.close-btn:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.dialog-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.form-group input,
.form-group select,
.form-group textarea {
  width: 100%;
  padding: 12px 16px;
  background: var(--bg-dark);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  color: var(--text-primary);
  font-size: 14px;
}

.form-group input:focus,
.form-group select:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--primary-color);
}

.form-group textarea {
  resize: vertical;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
}

/* Pagination */
.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  margin-top: 32px;
  padding: 20px;
}

.pagination button {
  padding: 8px 16px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  color: var(--text-secondary);
  cursor: pointer;
}

.pagination button:hover:not(:disabled) {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.pagination button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.pagination span {
  color: var(--text-muted);
  font-size: 14px;
}
</style>
