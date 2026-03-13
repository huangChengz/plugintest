<template>
  <div class="page-container">
    <header class="page-header">
      <div class="header-content">
        <div class="header-title">
          <h1>AI模型管理</h1>
          <p class="subtitle">管理AI模型资源</p>
        </div>
        <button class="btn-primary" @click="showCreateDialog = true">
          <span>+</span> 新增模型
        </button>
      </div>
    </header>

    <div class="ai-models-grid" v-if="!loading">
      <div v-if="aiModels.length === 0" class="empty-state">
        <div class="empty-icon">🤖</div>
        <h3>暂无AI模型</h3>
        <p>添加您的第一个AI模型</p>
        <button class="btn-primary" @click="showCreateDialog = true">添加模型</button>
      </div>
      <div v-else v-for="model in aiModels" :key="model.id" class="ai-model-card">
        <div class="card-header">
          <div class="model-icon">🤖</div>
          <div class="model-info">
            <div class="model-name">{{ model.name }}</div>
            <div class="model-provider">{{ model.provider || '-' }}</div>
          </div>
        </div>
        <div class="card-body">
          <div class="info-row">
            <span class="label">模型类型：</span>
            <span class="value">{{ model.model_type || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">用途：</span>
            <span class="value">{{ model.purpose || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">调用费用：</span>
            <span class="value">{{ model.price_per_1k ? model.price_per_1k + ' 元/千token' : '-' }}</span>
          </div>
        </div>
        <div class="card-footer">
          <button class="btn-text" @click="editModel(model)">编辑</button>
          <button class="btn-text danger" @click="handleDelete(model)">删除</button>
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
          <h2>{{ editingModel ? '编辑模型' : '新增模型' }}</h2>
          <button class="close-btn" @click="closeDialog">×</button>
        </div>
        <form @submit.prevent="handleSubmit" class="dialog-body">
          <div class="form-group">
            <label>模型名称 *</label>
            <input v-model="form.name" type="text" required placeholder="请输入模型名称" />
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>提供商</label>
              <input v-model="form.provider" type="text" placeholder="如：OpenAI、Anthropic" />
            </div>
            <div class="form-group">
              <label>模型类型</label>
              <select v-model="form.model_type">
                <option value="">请选择</option>
                <option value="chat">对话模型</option>
                <option value="embedding">嵌入模型</option>
                <option value="image">图像模型</option>
                <option value="audio">语音模型</option>
              </select>
            </div>
          </div>
          <div class="form-group">
            <label>用途描述</label>
            <textarea v-model="form.purpose" rows="3" placeholder="模型的主要用途"></textarea>
          </div>
          <div class="form-group">
            <label>价格(元/千token)</label>
            <input v-model.number="form.price_per_1k" type="number" step="0.0001" placeholder="0.001" />
          </div>
          <div class="dialog-footer">
            <button type="button" class="btn-secondary" @click="closeDialog">取消</button>
            <button type="submit" class="btn-primary">{{ editingModel ? '保存' : '创建' }}</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getAIModels, createAIModel, updateAIModel, deleteAIModel } from '@/api/aiModels'

const loading = ref(true)
const aiModels = ref([])
const showCreateDialog = ref(false)
const editingModel = ref(null)

const form = ref({ name: '', provider: '', model_type: '', purpose: '', price_per_1k: null })

const loadModels = async () => {
  loading.value = true
  try {
    const res = await getAIModels({})
    aiModels.value = res.data.items || []
  } catch (error) {
    console.error('Failed to load AI models:', error)
  } finally {
    loading.value = false
  }
}

const editModel = (model) => { editingModel.value = model; form.value = { ...model }; showCreateDialog.value = true }
const closeDialog = () => { showCreateDialog.value = false; editingModel.value = null; form.value = { name: '', provider: '', model_type: '', purpose: '', price_per_1k: null } }

const handleSubmit = async () => {
  try {
    if (editingModel.value) { await updateAIModel(editingModel.value.id, form.value) }
    else { await createAIModel(form.value) }
    closeDialog(); loadModels()
  } catch (error) { console.error('Failed to save model:', error); alert('保存失败') }
}

const handleDelete = async (model) => {
  if (!confirm(`确定要删除模型"${model.name}"吗？`)) return
  try { await deleteAIModel(model.id); loadModels() }
  catch (error) { console.error('Failed to delete model:', error); alert('删除失败') }
}

onMounted(() => { loadModels() })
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
.ai-models-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; }
.empty-state { grid-column: 1 / -1; text-align: center; padding: 80px 20px; background: var(--bg-card); border: 1px dashed var(--border-color); border-radius: 16px; }
.empty-icon { font-size: 64px; margin-bottom: 20px; }
.empty-state h3 { font-size: 20px; color: var(--text-primary); margin-bottom: 8px; }
.empty-state p { color: var(--text-muted); margin-bottom: 24px; }
.ai-model-card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 16px; overflow: hidden; transition: all 0.3s ease; }
.ai-model-card:hover { transform: translateY(-4px); box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2); border-color: var(--primary-color); }
.card-header { padding: 20px; display: flex; align-items: center; gap: 16px; border-bottom: 1px solid var(--border-color); }
.model-icon { width: 48px; height: 48px; background: linear-gradient(135deg, #8b5cf6, #6d28d9); border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px; }
.model-info { flex: 1; }
.model-name { font-size: 16px; font-weight: 600; color: var(--text-primary); }
.model-provider { font-size: 13px; color: var(--text-muted); margin-top: 2px; }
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
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.dialog-footer { display: flex; justify-content: flex-end; gap: 12px; padding-top: 16px; border-top: 1px solid var(--border-color); }
</style>
