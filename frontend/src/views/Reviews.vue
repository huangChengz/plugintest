<template>
  <div class="page-container">
    <header class="page-header">
      <div class="header-content">
        <div class="header-title">
          <h1>审核管理</h1>
          <p class="subtitle">提交和审核申报内容</p>
        </div>
      </div>
    </header>

    <div class="filters-bar">
      <div class="search-box">
        <span class="search-icon">🔍</span>
        <input v-model="searchQuery" type="text" placeholder="搜索审核..." @input="handleSearch" />
      </div>
      <div class="filter-tags">
        <button v-for="status in statusFilters" :key="status.value" class="filter-tag" :class="{ active: currentStatus === status.value }" @click="currentStatus = status.value">{{ status.label }}</button>
      </div>
    </div>

    <div class="reviews-grid" v-if="!loading">
      <div v-if="reviews.length === 0" class="empty-state">
        <div class="empty-icon">✅</div>
        <h3>暂无审核记录</h3>
        <p>提交的内容将在这里显示</p>
      </div>
      <div v-else v-for="review in reviews" :key="review.id" class="review-card">
        <div class="card-header">
          <div class="review-info">
            <div class="review-title">{{ review.content?.name || '审核项目' }}</div>
            <div class="review-type">{{ review.review_type || '项目审核' }}</div>
          </div>
          <span class="status-badge" :class="review.status">{{ getStatusText(review.status) }}</span>
        </div>
        <div class="card-body">
          <div class="info-row">
            <span class="label">审核人：</span>
            <span class="value">{{ review.reviewer?.username || '-' }}</span>
          </div>
          <div class="info-row">
            <span class="label">提交时间：</span>
            <span class="value">{{ formatDate(review.created_at) }}</span>
          </div>
          <div v-if="review.comment" class="comment-box">
            <span class="label">审核意见：</span>
            <p>{{ review.comment }}</p>
          </div>
        </div>
        <div class="card-footer" v-if="review.status === 'pending'">
          <button class="btn-text" @click="approveReview(review)">通过</button>
          <button class="btn-text danger" @click="rejectReview(review)">驳回</button>
        </div>
      </div>
    </div>

    <div v-else class="loading-state">
      <div class="spinner"></div>
      <p>加载中...</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getReviews, approveReview as apiApprove, rejectReview as apiReject } from '@/api/reviews'

const loading = ref(true)
const reviews = ref([])
const searchQuery = ref('')
const currentStatus = ref('')

const statusFilters = [
  { value: '', label: '全部' },
  { value: 'pending', label: '待审核' },
  { value: 'approved', label: '已通过' },
  { value: 'rejected', label: '已驳回' }
]

const getStatusText = (status) => {
  const map = { pending: '待审核', approved: '已通过', rejected: '已驳回' }
  return map[status] || status
}

const formatDate = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleDateString('zh-CN')
}

const loadReviews = async () => {
  loading.value = true
  try {
    const res = await getReviews({ status: currentStatus.value, search: searchQuery.value })
    reviews.value = res.data.items || []
  } catch (error) {
    console.error('Failed to load reviews:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => { loadReviews() }

const approveReview = async (review) => {
  const comment = prompt('请输入审核意见（可选）：')
  try {
    await apiApprove(review.id, { comment: comment || '' })
    loadReviews()
  } catch (error) {
    console.error('Failed to approve:', error)
    alert('操作失败')
  }
}

const rejectReview = async (review) => {
  const comment = prompt('请输入驳回原因：')
  if (!comment) return
  try {
    await apiReject(review.id, { comment })
    loadReviews()
  } catch (error) {
    console.error('Failed to reject:', error)
    alert('操作失败')
  }
}

onMounted(() => { loadReviews() })
</script>

<style scoped>
.page-container { padding: 32px; max-width: 1400px; margin: 0 auto; }
.page-header { margin-bottom: 24px; }
.header-content { display: flex; justify-content: space-between; align-items: flex-start; }
.header-title h1 { font-size: 28px; font-weight: 600; color: var(--text-primary); margin-bottom: 4px; }
.subtitle { font-size: 14px; color: var(--text-muted); }

.filters-bar { display: flex; justify-content: space-between; margin-bottom: 24px; gap: 16px; flex-wrap: wrap; }
.search-box { display: flex; align-items: center; background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 8px; padding: 0 16px; width: 300px; }
.search-icon { font-size: 16px; margin-right: 8px; }
.search-box input { flex: 1; padding: 12px 0; background: transparent; border: none; color: var(--text-primary); font-size: 14px; }
.search-box input:focus { outline: none; }
.filter-tags { display: flex; gap: 8px; flex-wrap: wrap; }
.filter-tag { padding: 8px 16px; background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 20px; color: var(--text-secondary); font-size: 13px; cursor: pointer; }
.filter-tag:hover { border-color: var(--primary-color); }
.filter-tag.active { background: var(--primary-color); border-color: var(--primary-color); color: white; }

.reviews-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(360px, 1fr)); gap: 20px; }
.empty-state { grid-column: 1 / -1; text-align: center; padding: 80px 20px; background: var(--bg-card); border: 1px dashed var(--border-color); border-radius: 16px; }
.empty-icon { font-size: 64px; margin-bottom: 20px; }
.empty-state h3 { font-size: 20px; color: var(--text-primary); margin-bottom: 8px; }
.empty-state p { color: var(--text-muted); }

.review-card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 16px; overflow: hidden; transition: all 0.3s ease; }
.review-card:hover { transform: translateY(-4px); box-shadow: 0 12px 32px rgba(0, 0, 0, 0.2); }
.card-header { padding: 20px; display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 1px solid var(--border-color); }
.review-title { font-size: 16px; font-weight: 600; color: var(--text-primary); }
.review-type { font-size: 13px; color: var(--text-muted); margin-top: 4px; }
.status-badge { padding: 4px 12px; border-radius: 20px; font-size: 12px; font-weight: 500; }
.status-badge.pending { background: rgba(245, 158, 11, 0.2); color: #f59e0b; }
.status-badge.approved { background: rgba(16, 185, 129, 0.2); color: #10b981; }
.status-badge.rejected { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
.card-body { padding: 20px; }
.info-row { display: flex; justify-content: space-between; padding: 8px 0; font-size: 14px; }
.info-row .label { color: var(--text-muted); }
.info-row .value { color: var(--text-primary); }
.comment-box { margin-top: 12px; padding: 12px; background: var(--bg-dark); border-radius: 8px; }
.comment-box .label { font-size: 13px; color: var(--text-muted); display: block; margin-bottom: 4px; }
.comment-box p { font-size: 14px; color: var(--text-primary); margin: 0; }
.card-footer { padding: 16px 20px; border-top: 1px solid var(--border-color); display: flex; gap: 12px; }
.btn-text { padding: 8px 16px; background: transparent; border: none; color: var(--primary-color); font-size: 13px; cursor: pointer; border-radius: 6px; }
.btn-text:hover { background: rgba(16, 185, 129, 0.1); }
.btn-text.danger { color: var(--danger-color); }
.btn-text.danger:hover { background: rgba(239, 68, 68, 0.1); }

.loading-state { text-align: center; padding: 80px 20px; }
.spinner { width: 40px; height: 40px; border: 3px solid var(--border-color); border-top-color: var(--primary-color); border-radius: 50%; animation: spin 1s linear infinite; margin: 0 auto 16px; }
@keyframes spin { to { transform: rotate(360deg); } }
</style>
