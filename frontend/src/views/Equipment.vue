<template>
  <div class="page-container">
    <header class="page-header">
      <div class="header-content">
        <div class="header-title">
          <h1>设备管理</h1>
          <p class="subtitle">管理存储和计算设备</p>
        </div>
        <button class="btn-primary" @click="showCreateDialog = true">
          <span>+</span> 新建设备
        </button>
      </div>
    </header>

    <div class="filters-bar">
      <div class="search-box">
        <span class="search-icon">🔍</span>
        <input v-model="searchQuery" type="text" placeholder="搜索设备..." @input="handleSearch" />
      </div>
      <div class="filter-tags">
        <button v-for="t in typeFilters" :key="t.value" class="filter-tag" :class="{ active: currentType === t.value }" @click="currentType = t.value">{{ t.label }}</button>
      </div>
    </div>

    <div class="equipment-grid" v-if="!loading">
      <div v-if="equipment.length === 0" class="empty-state">
        <div class="empty-icon">🖥️</div>
        <h3>暂无设备</h3>
        <p>添加您的第一台设备</p>
        <button class="btn-primary" @click="showCreateDialog = true">添加设备</button>
      </div>
      <div v-else v-for="item in equipment" :key="item.id" class="equipment-card">
        <div class="card-header">
          <div class="equipment-icon">{{ getTypeIcon(item.type) }}</div>
          <div class="equipment-info">
            <div class="equipment-name">{{ item.name }}</div>
            <div class="equipment-type">{{ getTypeText(item.type) }}</div>
          </div>
          <span class="status-badge" :class="item.status">{{ getStatusText(item.status) }}</span>
        </div>
        <div class="card-body">
          <div class="info-row">
            <span class="label">单价：</span>
            <span class="value">{{ item.unit_price ? item.unit_price + ' 万元' : '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">总价：</span>
            <span class="value">{{ item.total_price ? item.total_price + ' 万元' : '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">供应商：</span>
            <span class="value">{{ item.supplier || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">关键星级：</span>
            <span class="value">{{ '⭐'.repeat(item.importance_level || 0) }}</span>
          </div>
        </div>
        <div class="card-footer">
          <button class="btn-text" @click="editEquipment(item)">编辑</button>
          <button class="btn-text danger" @click="handleDelete(item)">删除</button>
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
          <h2>{{ editingItem ? '编辑设备' : '新建设备' }}</h2>
          <button class="close-btn" @click="closeDialog">×</button>
        </div>
        <form @submit.prevent="handleSubmit" class="dialog-body">
          <div class="form-group">
            <label>设备名称 *</label>
            <input v-model="form.name" type="text" required placeholder="请输入设备名称" />
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>设备类型</label>
              <select v-model="form.type">
                <option value="">请选择类型</option>
                <option value="storage">存储设备</option>
                <option value="compute">计算设备</option>
                <option value="virtual">虚拟资源</option>
                <option value="network">网络设备</option>
                <option value="other">其他</option>
              </select>
            </div>
            <div class="form-group">
              <label>关键星级</label>
              <select v-model.number="form.importance_level">
                <option :value="1">⭐</option>
                <option :value="2">⭐⭐</option>
                <option :value="3">⭐⭐⭐</option>
                <option :value="4">⭐⭐⭐⭐</option>
                <option :value="5">⭐⭐⭐⭐⭐</option>
              </select>
            </div>
          </div>
          <div class="form-row">
            <div class="form-group">
              <label>单价(万元)</label>
              <input v-model.number="form.unit_price" type="number" step="0.01" placeholder="单价" />
            </div>
            <div class="form-group">
              <label>总价(万元)</label>
              <input v-model.number="form.total_price" type="number" step="0.01" placeholder="总价" />
            </div>
          </div>
          <div class="form-group">
            <label>供应商</label>
            <input v-model="form.supplier" type="text" placeholder="供应商名称" />
          </div>
          <div class="form-group">
            <label>采购方式</label>
            <select v-model="form.procurement_method">
              <option value="">请选择采购方式</option>
              <option value="public">公开招标</option>
              <option value="invite">邀请招标</option>
              <option value="consult">竞争性磋商</option>
              <option value="direct">单一来源</option>
            </select>
          </div>
          <div class="form-group">
            <label>使用计划</label>
            <textarea v-model="form.usage_plan" rows="3" placeholder="设备使用计划描述"></textarea>
          </div>
          <div class="dialog-footer">
            <button type="button" class="btn-secondary" @click="closeDialog">取消</button>
            <button type="submit" class="btn-primary">{{ editingItem ? '保存' : '创建' }}</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getEquipmentList, createEquipment, updateEquipment, deleteEquipment } from '@/api/equipment'

const loading = ref(true)
const equipment = ref([])
const showCreateDialog = ref(false)
const editingItem = ref(null)
const searchQuery = ref('')
const currentType = ref('')

const typeFilters = [
  { value: '', label: '全部' },
  { value: 'storage', label: '存储' },
  { value: 'compute', label: '计算' },
  { value: 'virtual', label: '虚拟' },
  { value: 'network', label: '网络' }
]

const form = ref({
  name: '', type: '', importance_level: 3, unit_price: null, total_price: null,
  supplier: '', procurement_method: '', usage_plan: ''
})

const getTypeIcon = (type) => {
  const map = { storage: '💾', compute: '🖥️', virtual: '☁️', network: '🌐', other: '📦' }
  return map[type] || '📦'
}

const getTypeText = (type) => {
  const map = { storage: '存储设备', compute: '计算设备', virtual: '虚拟资源', network: '网络设备', other: '其他设备' }
  return map[type] || type
}

const getStatusText = (status) => {
  const map = { draft: '草稿', submitted: '已提交', reviewing: '审核中', approved: '已通过', rejected: '已驳回' }
  return map[status] || status
}

const loadEquipment = async () => {
  loading.value = true
  try {
    const res = await getEquipmentList({ search: searchQuery.value, type: currentType.value })
    equipment.value = res.data.items || []
  } catch (error) {
    console.error('Failed to load equipment:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { loadEquipment() }

const editEquipment = (item) => {
  editingItem.value = item
  form.value = { ...item }
  showCreateDialog.value = true
}

const closeDialog = () => {
  showCreateDialog.value = false
  editingItem.value = null
  form.value = { name: '', type: '', importance_level: 3, unit_price: null, total_price: null, supplier: '', procurement_method: '', usage_plan: '' }
}

const handleSubmit = async () => {
  try {
    if (editingItem.value) {
      await updateEquipment(editingItem.value.id, form.value)
    } else {
      await createEquipment(form.value)
    }
    closeDialog()
    loadEquipment()
  } catch (error) {
    console.error('Failed to save equipment:', error)
    alert('保存失败')
  }
}

const handleDelete = async (item) => {
  if (!confirm(`确定要删除设备"${item.name}"吗？`)) return
  try {
    await deleteEquipment(item.id)
    loadEquipment()
  } catch (error) {
    console.error('Failed to delete equipment:', error)
    alert('删除失败')
  }
}

onMounted(() => { loadEquipment() })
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
.filters-bar { display: flex; justify-content: space-between; margin-bottom: 24px; gap: 16px; flex-wrap: wrap; }
.search-box { display: flex; align-items: center; background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 8px; padding: 0 16px; width: 300px; }
.search-icon { font-size: 16px; margin-right: 8px; }
.search-box input { flex: 1; padding: 12px 0; background: transparent; border: none; color: var(--text-primary); font-size: 14px; }
.search-box input:focus { outline: none; }
.filter-tags { display: flex; gap: 8px; flex-wrap: wrap; }
.filter-tag { padding: 8px 16px; background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 20px; color: var(--text-secondary); font-size: 13px; cursor: pointer; }
.filter-tag:hover { border-color: var(--primary-color); }
.filter-tag.active { background: var(--primary-color); border-color: var(--primary-color); color: white; }
.equipment-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 20px; }
.empty-state { grid-column: 1 / -1; text-align: center; padding: 80px 20px; background: var(--bg-card); border: 1px dashed var(--border-color); border-radius: 16px; }
.empty-icon { font-size: 64px; margin-bottom: 20px; }
.empty-state h3 { font-size: 20px; color: var(--text-primary); margin-bottom: 8px; }
.empty-state p { color: var(--text-muted); margin-bottom: 24px; }
.equipment-card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 16px; overflow: hidden; transition: all 0.3s ease; }
.equipment-card:hover { transform: translateY(-4px); box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2); border-color: var(--primary-color); }
.card-header { padding: 20px; display: flex; align-items: center; gap: 16px; border-bottom: 1px solid var(--border-color); }
.equipment-icon { width: 48px; height: 48px; background: var(--hover-bg); border-radius: 12px; display: flex; align-items: center; justify-content: center; font-size: 24px; }
.equipment-info { flex: 1; }
.equipment-name { font-size: 16px; font-weight: 600; color: var(--text-primary); }
.equipment-type { font-size: 13px; color: var(--text-muted); margin-top: 2px; }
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
.dialog { background: var(--bg-card); border-radius: 16px; width: 90%; max-width: 560px; max-height: 90vh; overflow-y: auto; }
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
