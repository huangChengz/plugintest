<template>
  <div class="dashboard">
    <!-- Header -->
    <header class="page-header">
      <div class="header-content">
        <div class="header-title">
          <h1>欢迎回来，{{ authStore.user?.username }}</h1>
          <p class="subtitle">育种科研项目申报系统</p>
        </div>
        <div class="header-actions">
          <button class="btn-primary" @click="$router.push('/projects')">
            <span>+</span> 新建项目
          </button>
        </div>
      </div>
    </header>

    <!-- Stats Grid -->
    <section class="stats-section">
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #10b981, #059669);">
            <span>📋</span>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ stats.projects }}</div>
            <div class="stat-label">项目总数</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #3b82f6, #1d4ed8);">
            <span>🎬</span>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ stats.scenes }}</div>
            <div class="stat-label">场景数量</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #8b5cf6, #6d28d9);">
            <span>🖥️</span>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ stats.equipment }}</div>
            <div class="stat-label">设备数量</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #f59e0b, #d97706);">
            <span>💰</span>
          </div>
          <div class="stat-content">
            <div class="stat-value">{{ formatBudget(stats.budget) }}</div>
            <div class="stat-label">预算总额(万元)</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Quick Actions -->
    <section class="quick-actions">
      <h2 class="section-title">快捷操作</h2>
      <div class="actions-grid">
        <router-link to="/projects" class="action-card">
          <div class="action-icon">📋</div>
          <div class="action-text">
            <div class="action-title">项目管理</div>
            <div class="action-desc">创建和管理申报项目</div>
          </div>
        </router-link>
        <router-link to="/scenes" class="action-card">
          <div class="action-icon">🎬</div>
          <div class="action-text">
            <div class="action-title">场景管理</div>
            <div class="action-desc">配置科研场景和产出</div>
          </div>
        </router-link>
        <router-link to="/equipment" class="action-card">
          <div class="action-icon">🖥️</div>
          <div class="action-text">
            <div class="action-title">设备管理</div>
            <div class="action-desc">管理存储和计算设备</div>
          </div>
        </router-link>
        <router-link to="/budget" class="action-card">
          <div class="action-icon">💰</div>
          <div class="action-text">
            <div class="action-title">预算管理</div>
            <div class="action-desc">查看和导出预算明细</div>
          </div>
        </router-link>
        <router-link to="/reviews" class="action-card">
          <div class="action-icon">✅</div>
          <div class="action-text">
            <div class="action-title">审核管理</div>
            <div class="action-desc">提交和审核申报内容</div>
          </div>
        </router-link>
        <router-link to="/llm-configs" class="action-card">
          <div class="action-icon">⚙️</div>
          <div class="action-text">
            <div class="action-title">LLM配置</div>
            <div class="action-desc">配置AI生成模型</div>
          </div>
        </router-link>
      </div>
    </section>

    <!-- Recent Projects -->
    <section class="recent-section">
      <div class="section-header">
        <h2 class="section-title">最近项目</h2>
        <router-link to="/projects" class="view-all">查看全部 →</router-link>
      </div>
      <div class="projects-list">
        <div v-if="loading" class="loading">加载中...</div>
        <div v-else-if="projects.length === 0" class="empty">
          <div class="empty-icon">📋</div>
          <div class="empty-text">暂无项目</div>
          <button class="btn-primary" @click="$router.push('/projects')">创建第一个项目</button>
        </div>
        <div v-else v-for="project in projects" :key="project.id" class="project-card">
          <div class="project-info">
            <div class="project-name">{{ project.name }}</div>
            <div class="project-meta">
              <span class="status-badge" :class="project.status">{{ getStatusText(project.status) }}</span>
              <span class="project-date">{{ formatDate(project.created_at) }}</span>
            </div>
          </div>
          <div class="project-actions">
            <button class="btn-icon" @click="$router.push(`/projects?id=${project.id}`)">查看</button>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { getProjects } from '@/api/projects'
import { getScenes } from '@/api/scenes'
import { getEquipmentList } from '@/api/equipment'

const authStore = useAuthStore()

const loading = ref(true)
const projects = ref([])
const stats = ref({
  projects: 0,
  scenes: 0,
  equipment: 0,
  budget: 0
})

const formatBudget = (value) => {
  if (!value) return '0'
  if (value >= 10000) {
    return (value / 10000).toFixed(1) + '亿'
  }
  return value.toLocaleString()
}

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
  if (!date) return ''
  return new Date(date).toLocaleDateString('zh-CN')
}

const loadData = async () => {
  loading.value = true
  try {
    const [projectsRes, scenesRes, equipmentRes] = await Promise.all([
      getProjects({ limit: 5 }),
      getScenes({ limit: 1 }),
      getEquipmentList({ limit: 1 })
    ])

    projects.value = projectsRes.data.items || []
    stats.value = {
      projects: projectsRes.data.total || 0,
      scenes: scenesRes.data.total || 0,
      equipment: equipmentRes.data.total || 0,
      budget: 0
    }
  } catch (error) {
    console.error('Failed to load data:', error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  loadData()
})
</script>

<style scoped>
.dashboard {
  padding: 32px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 32px;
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
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(16, 185, 129, 0.4);
}

/* Stats */
.stats-section {
  margin-bottom: 40px;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
}

.stat-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 20px;
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.3);
  border-color: var(--primary-color);
}

.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.stat-value {
  font-size: 32px;
  font-weight: 700;
  color: var(--text-primary);
}

.stat-label {
  font-size: 14px;
  color: var(--text-muted);
  margin-top: 4px;
}

/* Quick Actions */
.quick-actions {
  margin-bottom: 40px;
}

.section-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 20px;
}

.actions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
}

.action-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  text-decoration: none;
  transition: all 0.3s ease;
}

.action-card:hover {
  border-color: var(--primary-color);
  transform: translateX(4px);
}

.action-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  background: var(--hover-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.action-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--text-primary);
}

.action-desc {
  font-size: 13px;
  color: var(--text-muted);
  margin-top: 2px;
}

/* Recent Projects */
.recent-section {
  margin-bottom: 40px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.view-all {
  font-size: 14px;
  color: var(--primary-color);
  text-decoration: none;
}

.view-all:hover {
  text-decoration: underline;
}

.projects-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.loading, .empty {
  text-align: center;
  padding: 60px 20px;
  color: var(--text-muted);
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.empty-text {
  font-size: 16px;
  margin-bottom: 20px;
}

.project-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  transition: all 0.3s ease;
}

.project-card:hover {
  border-color: var(--primary-color);
}

.project-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.project-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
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

.project-date {
  font-size: 13px;
  color: var(--text-muted);
}

.btn-icon {
  padding: 8px 16px;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.btn-icon:hover {
  background: var(--primary-color);
  border-color: var(--primary-color);
  color: white;
}
</style>
