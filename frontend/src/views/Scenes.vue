<template>
  <div class="page-container">
    <header class="page-header">
      <div class="header-content">
        <div class="header-title">
          <h1>场景管理</h1>
          <p class="subtitle">配置科研场景和产出类型</p>
        </div>
        <button class="btn-primary" @click="showCreateDialog = true">
          <span>+</span> 新建场景
        </button>
      </div>
    </header>

    <div class="filters-bar">
      <div class="search-box">
        <span class="search-icon">🔍</span>
        <input v-model="searchQuery" type="text" placeholder="搜索场景..." @input="handleSearch" />
      </div>
    </div>

    <div class="scenes-grid" v-if="!loading">
      <div v-if="scenes.length === 0" class="empty-state">
        <div class="empty-icon">🎬</div>
        <h3>暂无场景</h3>
        <p>创建您的第一个科研场景</p>
        <button class="btn-primary" @click="showCreateDialog = true">创建场景</button>
      </div>
      <div v-else v-for="scene in scenes" :key="scene.id" class="scene-card">
        <div class="card-header">
          <div class="scene-name">{{ scene.name }}</div>
          <span class="status-badge" :class="scene.status">{{ getStatusText(scene.status) }}</span>
        </div>
        <div class="card-body">
          <div class="info-row">
            <span class="label">物种：</span>
            <span class="value">{{ scene.species?.name || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">产出类型：</span>
            <span class="value">{{ scene.output_type || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">数据量(TB)：</span>
            <span class="value">{{ scene.data_volume_tb || '-' }}</span>
          </div>
        </div>
        <div class="card-footer">
          <button class="btn-text" @click="editScene(scene)">编辑</button>
          <button class="btn-text" @click="viewScene(scene)">查看</button>
          <button class="btn-text danger" @click="handleDelete(scene)">删除</button>
        </div>
      </div>
    </div>

    <div v-else class="loading-state">
      <div class="spinner"></div>
      <p>加载中...</p>
    </div>

    <div v-if="showCreateDialog" class="dialog-overlay" @click.self="closeDialog">
      <div class="dialog">
        <div class="dialog-header">
          <h2>{{ editingScene ? '编辑场景' : '新建场景' }}</h2>
          <button class="close-btn" @click="closeDialog">×</button>
        </div>
        <form @submit.prevent="handleSubmit" class="dialog-body">
          <div class="form-group">
            <label>场景名称 *</label>
            <input v-model="form.name" type="text" required placeholder="请输入场景名称" />
          </div>
          <div class="form-group">
            <label>所属项目</label>
            <select v-model="form.project_id">
              <option value="">请选择项目</option>
              <option v-for="p in projects" :key="p.id" :value="p.id">{{ p.name }}</option>
            </select>
          </div>
          <div class="form-group">
            <label>育种种类</label>
            <select v-model="form.species_id">
              <option value="">请选择种类</option>
              <option v-for="s in species" :key="s.id" :value="s.id">{{ s.name }}</option>
            </select>
          </div>
          <div class="form-group">
            <label>产出类型</label>
            <input v-model="form.output_type" type="text" placeholder="如：科研论文、专利、数据集" />
          </div>
          <div class="form-group">
            <label>数据产出</label>
            <input v-model="form.data_output" type="text" placeholder="数据产出描述" />
          </div>
          <div class="form-group">
            <label>数据类型</label>
            <input v-model="form.data_type" type="text" placeholder="数据类型" />
          </div>
          <div class="form-group">
            <label>数据总量(TB)</label>
            <input v-model.number="form.data_volume_tb" type="number" step="0.01" placeholder="数据总量" />
          </div>
          <div class="form-group">
            <label>场景描述</label>
            <textarea v-model="form.description" rows="4" placeholder="用于LLM生成内容的场景描述"></textarea>
          </div>
          <div class="dialog-footer">
            <button type="button" class="btn-secondary" @click="closeDialog">取消</button>
            <button type="submit" class="btn-primary">{{ editingScene ? '保存' : '创建' }}</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getScenes, createScene, updateScene, deleteScene } from '@/api/scenes'
import { getProjects } from '@/api/projects'
import { getSpecies } from '@/api/species'

const loading = ref(true)
const scenes = ref([])
const projects = ref([])
const species = ref([])
const showCreateDialog = ref(false)
const editingScene = ref(null)
const searchQuery = ref('')

const form = ref({
  name: '',
  project_id: '',
  species_id: '',
  output_type: '',
  data_output: '',
  data_type: '',
  data_volume_tb: null,
  description: ''
})

const getStatusText = (status) => {
  const map = { draft: '草稿', submitted: '已提交', reviewing: '审核中', approved: '已通过', rejected: '已驳回' }
  return map[status] || status
}

const loadScenes = async () => {
  loading.value = true
  try {
    const res = await getScenes({ search: searchQuery.value })
    scenes.value = res.data.items || []
  } catch (error) {
    console.error('Failed to load scenes:', error)
  } finally {
    loading.value = false
  }
}

const loadProjects = async () => {
  try {
    const res = await getProjects({ limit: 100 })
    projects.value = res.data.items || []
  } catch (error) {
    console.error('Failed to load projects:', error)
  }
}

const loadSpecies = async () => {
  try {
    const res = await getSpecies({ limit: 100 })
    species.value = res.data.items || []
  } catch (error) {
    console.error('Failed to load species:', error)
  }
}

const handleSearch = () => { loadScenes() }

const editScene = (scene) => {
  editingScene.value = scene
  form.value = { ...scene }
  showCreateDialog.value = true
}

const viewScene = (scene) => {}

const closeDialog = () => {
  showCreateDialog.value = false
  editingScene.value = null
  form.value = { name: '', project_id: '', species_id: '', output_type: '', data_output: '', data_type: '', data_volume_tb: null, description: '' }
}

const handleSubmit = async () => {
  try {
    if (editingScene.value) {
      await updateScene(editingScene.value.id, form.value)
    } else {
      await createScene(form.value)
    }
    closeDialog()
    loadScenes()
  } catch (error) {
    console.error('Failed to save scene:', error)
    alert('保存失败')
  }
}

const handleDelete = async (scene) => {
  if (!confirm(`确定要删除场景"${scene.name}"吗？`)) return
  try {
    await deleteScene(scene.id)
    loadScenes()
  } catch (error) {
    console.error('Failed to delete scene:', error)
    alert('删除失败')
  }
}

onMounted(() => { loadScenes(); loadProjects(); loadSpecies() })
</script>

<style scoped>
.page-container { padding: 32px; max-width: 1400px; margin: 0 auto; }
.page-header { margin-bottom: 24px; }
.header-content { display: flex; justify-content: space-between; align-items: flex-start; }
.header-title h1 { font-size: 28px; font-weight: 600; color: var(--text-primary); margin-bottom: 4px; }
.subtitle { font-size: 14px; color: var(--text-muted); }
.btn-primary { display: flex; align-items: center; gap: 8px; padding: 12px 24px; background: linear-gradient(135deg, var(--primary-color), var(--primary-dark)); border: none; border-radius: 8px; color: white; font-size: 14px; font-weight: 500; cursor: pointer; }
.btn-primary:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3); }
.btn-secondary { padding: 12px 24px; background: transparent; border: 1px solid var(--border-color); border-radius: 8px; color: var(--text-secondary); font-size: 14px; cursor: pointer; }
.filters-bar { display: flex; justify-content: space-between; margin-bottom: 24px; }
.search-box { display: flex; align-items: center; background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 8px; padding: 0 16px; width: 300px; }
.search-icon { font-size: 16px; margin-right: 8px; }
.search-box input { flex: 1; padding: 12px 0; background: transparent; border: none; color: var(--text-primary); font-size: 14px; }
.search-box input:focus { outline: none; }
.scenes-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)); gap: 20px; }
.empty-state { grid-column: 1 / -1; text-align: center; padding: 80px 20px; background: var(--bg-card); border: 1px dashed var(--border-color); border-radius: 16px; }
.empty-icon { font-size: 64px; margin-bottom: 20px; }
.empty-state h3 { font-size: 20px; color: var(--text-primary); margin-bottom: 8px; }
.empty-state p { color: var(--text-muted); margin-bottom: 24px; }
.scene-card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 16px; overflow: hidden; transition: all 0.3s ease; }
.scene-card:hover { transform: translateY(-4px); box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2); border-color: var(--primary-color); }
.card-header { padding: 20px; border-bottom: 1px solid var(--border-color); display: flex; justify-content: space-between; align-items: flex-start; }
.scene-name { font-size: 18px; font-weight: 600; color: var(--text-primary); flex: 1; margin-right: 12px; }
.status-badge { padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 500; }
.status-badge.draft { background: rgba(148, 163, 184, 0.2); color: #94a3b8; }
.status-badge.submitted { background: rgba(59, 130, 246, 0.2); color: #3b82f6; }
.status-badge.reviewing { background: rgba(245, 158, 11, 0.2); color: #f59e0b; }
.status-badge.approved { background: rgba(16, 185, 129, 0.2); color: #10b981; }
.status-badge.rejected { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
.card-body { padding: 20px; }
.info-row { display: flex; justify-content: space-between; padding: 8px 0; font-size: 14px; }
.info-row .label { color: var(--text-muted); }
.info-row .value { color: var(--text-primary); }
.card-footer { padding: 16px 20px; border-top: 1px solid var(--border-color); display: flex; gap: 12px; }
.btn-text { padding: 8px 16px; background: transparent; border: none; color: var(--primary-color); font-size: 13px; cursor: pointer; border-radius: 6px; }
.btn-text:hover { background: rgba(16, 185, 129, 0.1); }
.btn-text.danger { color: var(--danger-color); }
.btn-text.danger:hover { background: rgba(239, 68, 68, 0.1); }
.loading-state { text-align: center; padding: 80px 20px; }
.spinner { width: 40px; height: 40px; border: 3px solid var(--border-color); border-top-color: var(--primary-color); border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto 16px; }
@keyframes spin { to { transform: rotate(360deg); } }
.dialog-overlay { position: fixed; top: 0; left: 0; right: 0; bottom: 0; background: rgba(0, 0, 0, 0.7); display: flex; align-items: center; justify-content: center; z-index: 1000; }
.dialog { background: var(--bg-card); border-radius: 16px; width: 90%; max-width: 500px; max-height: 90vh; overflow-y: auto; }
.dialog-header { padding: 20px 24px; border-bottom: 1px solid var(--border-color); display: flex; justify-content: space-between; align-items: center; }
.dialog-header h2 { font-size: 18px; font-weight: 600; color: var(--text-primary); }
.close-btn { width: 32px; height: 32px; background: transparent; border: none; color: var(--text-muted); font-size: 24px; cursor: pointer; border-radius: 6px; }
.close-btn:hover { background: var(--hover-bg); color: var(--text-primary); }
.dialog-body { padding: 24px; }
.form-group { margin-bottom: 20px; }
.form-group label { display: block; font-size: 14px; font-weight: 500; color: var(--text-primary); margin-bottom: 8px; }
.form-group input, .form-group select, .form-group textarea { width: 100%; padding: 12px 16px; background: var(--bg-dark); border: 1px solid var(--border-color); border-radius: 8px; color: var(--text-primary); font-size: 14px; }
.form-group input:focus, .form-group select:focus, .form-group textarea:focus { outline: none; border-color: var(--primary-color); }
.dialog-footer { display: flex; justify-content: flex-end; gap: 12px; padding-top: 16px; border-top: 1px solid var(--border-color); }
</style>
