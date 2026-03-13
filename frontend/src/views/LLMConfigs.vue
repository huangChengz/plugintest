<template>
  <div class="page-container">
    <header class="page-header">
      <div class="header-content">
        <div class="header-title">
          <h1>LLM配置</h1>
          <p class="subtitle">配置AI大语言模型</p>
        </div>
        <button class="btn-primary" @click="showCreateDialog = true">
          <span>+</span> 新增配置
        </button>
      </div>
    </header>

    <div class="llm-configs-grid" v-if="!loading">
      <div v-if="configs.length === 0" class="empty-state">
        <div class="empty-icon">⚙️</div>
        <h3>暂无LLM配置</h3>
        <p>添加您的第一个LLM配置</p>
        <button class="btn-primary" @click="showCreateDialog = true">添加配置</button>
      </div>
      <div v-else v-for="config in configs" :key="config.id" class="config-card">
        <div class="card-header">
          <div class="config-icon">⚙️</div>
          <div class="config-info">
            <div class="config-name">{{ config.name }}</div>
            <div class="config-provider">{{ config.provider }}</div>
          </div>
          <span class="status-badge" :class="config.is_active ? 'active' : 'inactive'">{{ config.is_active ? '启用' : '禁用' }}</span>
        </div>
        <div class="card-body">
          <div class="info-row">
            <span class="label">模型：</span>
            <span class="value">{{ config.model_name || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">API密钥：</span>
            <span class="value">{{ config.api_key ? '******' + config.api_key.slice(-4) : '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">API地址：</span>
            <span class="value">{{ config.api_base || '-' }}</span>
          </div>
        </div>
        <div class="card-footer">
          <button class="btn-text" @click="testConfig(config)">测试</button>
          <button class="btn-text" @click="editConfig(config)">编辑</button>
          <button class="btn-text danger" @click="handleDelete(config)">删除</button>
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
          <h2>{{ editingConfig ? '编辑配置' : '新增配置' }}</h2>
          <button class="close-btn" @click="closeDialog">×</button>
        </div>
        <form @submit.prevent="handleSubmit" class="dialog-body">
          <div class="form-group">
            <label>配置名称 *</label>
            <input v-model="form.name" type="text" required placeholder="如：OpenAI GPT-4" />
          </div>
          <div class="form-group">
            <label>提供商</label>
            <select v-model="form.provider">
              <option value="">请选择</option>
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic</option>
              <option value="azure">Azure OpenAI</option>
              <option value="custom">自定义</option>
            </select>
          </div>
          <div class="form-group">
            <label>模型名称</label>
            <input v-model="form.model_name" type="text" placeholder="如：gpt-4、claude-3-opus" />
          </div>
          <div class="form-group">
            <label>API密钥</label>
            <input v-model="form.api_key" type="password" placeholder="请输入API密钥" />
          </div>
          <div class="form-group">
            <label>API地址</label>
            <input v-model="form.api_base" type="text" placeholder="如：https://api.openai.com/v1" />
          </div>
          <div class="form-group">
            <label>最大Token数</label>
            <input v-model.number="form.max_tokens" type="number" placeholder="4096" />
          </div>
          <div class="form-group">
            <label>温度参数</label>
            <input v-model.number="form.temperature" type="number" step="0.1" min="0" max="2" placeholder="0.7" />
          </div>
          <div class="dialog-footer">
            <button type="button" class="btn-secondary" @click="closeDialog">取消</button>
            <button type="submit" class="btn-primary">{{ editingConfig ? '保存' : '创建' }}</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getLLMConfigs, createLLMConfig, updateLLMConfig, deleteLLMConfig, testLLMConfig } from '@/api/llmConfigs'

const loading = ref(true)
const configs = ref([])
const showCreateDialog = ref(false)
const editingConfig = ref(null)

const form = ref({
  name: '', provider: '', model_name: '', api_key: '', api_base: '', max_tokens: 4096, temperature: 0.7
})

const loadConfigs = async () => {
  loading.value = true
  try {
    const res = await getLLMConfigs({})
    configs.value = res.data.items || []
  } catch (error) {
    console.error('Failed to load LLM configs:', error)
  } finally {
    loading.value = false
  }
}

const editConfig = (config) => {
  editingConfig.value = config
  form.value = { ...config }
  showCreateDialog.value = true
}

const closeDialog = () => {
  showCreateDialog.value = false
  editingConfig.value = null
  form.value = { name: '', provider: '', model_name: '', api_key: '', api_base: '', max_tokens: 4096, temperature: 0.7 }
}

const handleSubmit = async () => {
  try {
    if (editingConfig.value) { await updateLLMConfig(editingConfig.value.id, form.value) }
    else { await createLLMConfig(form.value) }
    closeDialog(); loadConfigs()
  } catch (error) { console.error('Failed to save config:', error); alert('保存失败') }
}

const handleDelete = async (config) => {
  if (!confirm(`确定要删除配置"${config.name}"吗？`)) return
  try { await deleteLLMConfig(config.id); loadConfigs() }
  catch (error) { console.error('Failed to delete config:', error); alert('删除失败') }
}

const testConfig = async (config) => {
  try {
    const res = await testLLMConfig(config.id)
    alert(res.data.message || '测试成功')
  } catch (error) {
    alert('测试失败：' + (error.response?.data?.detail || error.message))
  }
}

onMounted(() => { loadConfigs() })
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

.llm-configs-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 20px; }
.empty-state { grid-column: 1 / -1; text-align: center; padding: 80px 20px; background: var(--bg-card); border: 1px dashed var(--border-color); border-radius: 16px; }
.empty-icon { font-size: 64px; margin-bottom: 20px; }
.empty-state h3 { font-size: 20px; color: var(--text-primary); margin-bottom: 8px; }
.empty-state p { color: var(--text-muted); margin-bottom: 24px; }

.config-card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 16px; overflow: hidden; transition: all 0.3s ease; }
.config-card:hover { transform: translateY(-4px); box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2); border-color: var(--primary-color); }
.card-header { padding: 20px; display: flex; align-items: center; gap: 16px; border-bottom: 1px solid var(--border-color); }
.config-icon { width: 48px; height: 48px; background: linear-gradient(135deg, #f59e0b, #d97706); border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px; }
.config-info { flex: 1; }
.config-name { font-size: 16px; font-weight: 600; color: var(--text-primary); }
.config-provider { font-size: 13px; color: var(--text-muted); margin-top: 2px; }
.status-badge { padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 500; }
.status-badge.active { background: rgba(16, 185, 129, 0.2); color: #10b981; }
.status-badge.inactive { background: rgba(148, 163, 184, 0.2); color: #94a3b8; }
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
.form-group input, .form-group select { width: 100%; padding: 12px 16px; background: var(--bg-dark); border: 1px solid var(--border-color); border-radius: 8px; color: var(--text-primary); font-size: 14px; }
.form-group input:focus, .form-group select:focus { outline: none; border-color: var(--primary-color); }
.dialog-footer { display: flex; justify-content: flex-end; gap: 12px; padding-top: 16px; border-top: 1px solid var(--border-color); }
</style>
