<template>
  <div class="page-container">
    <header class="page-header">
      <div class="header-content">
        <div class="header-title">
          <h1>预算管理</h1>
          <p class="subtitle">查看和导出项目预算</p>
        </div>
        <button class="btn-primary" @click="exportExcel">
          <span>📥</span> 导出Excel
        </button>
      </div>
    </header>

    <!-- Summary Cards -->
    <div class="summary-section">
      <div class="summary-cards">
        <div class="summary-card">
          <div class="card-icon" style="background: linear-gradient(135deg, #10b981, #059669);">💰</div>
          <div class="card-content">
            <div class="card-value">{{ formatNumber(summary.total_budget) }}</div>
            <div class="card-label">预算总额(万元)</div>
          </div>
        </div>
        <div class="summary-card">
          <div class="card-icon" style="background: linear-gradient(135deg, #3b82f6, #1d4ed8);">🖥️</div>
          <div class="card-content">
            <div class="card-value">{{ formatNumber(summary.equipment_budget) }}</div>
            <div class="card-label">设备预算(万元)</div>
          </div>
        </div>
        <div class="summary-card">
          <div class="card-icon" style="background: linear-gradient(135deg, #8b5cf6, #6d28d9);">🤖</div>
          <div class="card-content">
            <div class="card-value">{{ formatNumber(summary.ai_budget) }}</div>
            <div class="card-label">AI模型预算(万元)</div>
          </div>
        </div>
        <div class="summary-card">
          <div class="card-icon" style="background: linear-gradient(135deg, #f59e0b, #d97706);">💾</div>
          <div class="card-content">
            <div class="card-value">{{ formatNumber(summary.data_budget) }}</div>
            <div class="card-label">数据预算(万元)</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Budget Details -->
    <div class="details-section">
      <h2 class="section-title">预算明细</h2>
      <div class="tabs">
        <button v-for="tab in tabs" :key="tab.value" class="tab" :class="{ active: currentTab === tab.value }" @click="currentTab = tab.value">{{ tab.label }}</button>
      </div>

      <div class="table-container">
        <table class="data-table">
          <thead>
            <tr>
              <th>名称</th>
              <th>类型</th>
              <th>单价(万元)</th>
              <th>数量</th>
              <th>总价(万元)</th>
              <th>状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in currentItems" :key="item.id">
              <td>{{ item.name }}</td>
              <td>{{ getTypeText(item.type) }}</td>
              <td>{{ item.unit_price || '-' }}</td>
              <td>{{ item.quantity || 1 }}</td>
              <td>{{ item.total_price || '-' }}</td>
              <td><span class="status-badge" :class="item.status">{{ getStatusText(item.status) }}</span></td>
            </tr>
          </tbody>
        </table>
        <div v-if="currentItems.length === 0" class="empty-table">
          暂无数据
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { getBudgetSummary } from '@/api/budget'
import { getEquipmentList } from '@/api/equipment'
import { getAIModels } from '@/api/aiModels'
import { getDataList } from '@/api/data'

const currentTab = ref('equipment')
const summary = ref({ total_budget: 0, equipment_budget: 0, ai_budget: 0, data_budget: 0 })
const equipment = ref([])
const aiModels = ref([])
const dataList = ref([])

const tabs = [
  { value: 'equipment', label: '设备预算' },
  { value: 'ai', label: 'AI模型预算' },
  { value: 'data', label: '数据预算' }
]

const currentItems = computed(() => {
  if (currentTab.value === 'equipment') return equipment.value
  if (currentTab.value === 'ai') return aiModels.value
  return dataList.value
})

const formatNumber = (num) => {
  if (!num) return '0'
  return num.toLocaleString()
}

const getTypeText = (type) => {
  const map = { storage: '存储设备', compute: '计算设备', virtual: '虚拟资源', chat: '对话模型', embedding: '嵌入模型', image: '图像模型' }
  return map[type] || type
}

const getStatusText = (status) => {
  const map = { draft: '草稿', submitted: '已提交', approved: '已通过', rejected: '已驳回' }
  return map[status] || status
}

const loadData = async () => {
  try {
    const [eqRes, aiRes, dataRes] = await Promise.all([
      getEquipmentList({}),
      getAIModels({}),
      getDataList({})
    ])
    equipment.value = eqRes.data.items || []
    aiModels.value = aiRes.data.items || []
    dataList.value = dataRes.data.items || []

    const eqBudget = equipment.value.reduce((sum, item) => sum + (item.total_price || 0), 0)
    const aiBudget = aiModels.value.reduce((sum, item) => sum + (item.price_per_1k || 0), 0)
    const dataBudget = dataList.value.reduce((sum, item) => sum + (item.processing_fee || 0), 0)

    summary.value = {
      total_budget: eqBudget + aiBudget + dataBudget,
      equipment_budget: eqBudget,
      ai_budget: aiBudget,
      data_budget: dataBudget
    }
  } catch (error) {
    console.error('Failed to load budget data:', error)
  }
}

const exportExcel = () => {
  alert('导出功能开发中...')
}

onMounted(() => { loadData() })
</script>

<style scoped>
.page-container { padding: 32px; max-width: 1400px; margin: 0 auto; }
.page-header { margin-bottom: 32px; }
.header-content { display: flex; justify-content: space-between; align-items: flex-start; }
.header-title h1 { font-size: 28px; font-weight: 600; color: var(--text-primary); margin-bottom: 4px; }
.subtitle { font-size: 14px; color: var(--text-muted); }
.btn-primary { display: flex; align-items: center; gap: 8px; padding: 12px 24px; background: linear-gradient(135deg, var(--primary-color), var(--primary-dark)); border: none; border-radius: 8px; color: white; font-size: 14px; font-weight: 500; cursor: pointer; }
.btn-primary:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3); }

.summary-section { margin-bottom: 40px; }
.summary-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 20px; }
.summary-card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 16px; padding: 24px; display: flex; align-items: center; gap: 20px; }
.card-icon { width: 60px; height: 60px; border-radius: 16px; display: flex; align-items: center; justify-content: center; font-size: 28px; }
.card-value { font-size: 28px; font-weight: 700; color: var(--text-primary); }
.card-label { font-size: 14px; color: var(--text-muted); margin-top: 4px; }

.details-section { margin-bottom: 40px; }
.section-title { font-size: 20px; font-weight: 600; color: var(--text-primary); margin-bottom: 20px; }
.tabs { display: flex; gap: 8px; margin-bottom: 20px; }
.tab { padding: 10px 20px; background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 8px; color: var(--text-secondary); font-size: 14px; cursor: pointer; }
.tab:hover { border-color: var(--primary-color); }
.tab.active { background: var(--primary-color); border-color: var(--primary-color); color: white; }

.table-container { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 16px; overflow: hidden; }
.data-table { width: 100%; border-collapse: collapse; }
.data-table th { padding: 16px; text-align: left; font-size: 13px; font-weight: 600; color: var(--text-muted); background: var(--bg-dark); border-bottom: 1px solid var(--border-color); }
.data-table td { padding: 16px; font-size: 14px; color: var(--text-primary); border-bottom: 1px solid var(--border-color); }
.data-table tr:last-child td { border-bottom: none; }
.data-table tr:hover td { background: var(--hover-bg); }
.status-badge { padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 500; }
.status-badge.draft { background: rgba(148, 163, 184, 0.2); color: #94a3b8; }
.status-badge.submitted { background: rgba(59, 130, 246, 0.2); color: #3b82f6; }
.status-badge.approved { background: rgba(16, 185, 129, 0.2); color: #10b981; }
.empty-table { padding: 60px; text-align: center; color: var(--text-muted); }
</style>
