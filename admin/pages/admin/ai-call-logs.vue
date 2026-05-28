<template>
  <admin-sidebar
    :showSidebar="showSidebar"
    @update:showSidebar="showSidebar = $event"
    pageTitle="AI 调用记录"
    currentPage="/admin/pages/admin/ai-call-logs"
    pageBreadcrumb="管理后台 / AI 调用记录"
    :showPageBanner="false"
  >
    <view class="log-page">
      <view class="filter-panel">
        <view class="title-group">
          <text class="page-title">AI 调用记录</text>
          <text class="page-subtitle">查看客服 RAG、运营周报和工单分析的 provider、模型、耗时、置信度和兜底情况。</text>
        </view>
        <view class="filter-grid">
          <view class="field">
            <text class="field-label">业务类型</text>
            <picker :range="bizTypeOptions" range-key="label" @change="handleBizTypeChange">
              <view class="picker-box">{{ currentBizTypeLabel }}</view>
            </picker>
          </view>
          <view class="field">
            <text class="field-label">调用状态</text>
            <picker :range="statusOptions" range-key="label" @change="handleStatusChange">
              <view class="picker-box">{{ currentStatusLabel }}</view>
            </picker>
          </view>
          <view class="field">
            <text class="field-label">每页条数</text>
            <picker :range="pageSizeOptions" @change="handlePageSizeChange">
              <view class="picker-box">{{ pageSize }} 条</view>
            </picker>
          </view>
          <button class="search-btn" :loading="loading" @click="refreshLogs">刷新</button>
        </view>
      </view>

      <view class="metric-grid">
        <view class="metric-card">
          <text class="metric-label">总记录</text>
          <text class="metric-value">{{ total }}</text>
        </view>
        <view class="metric-card success">
          <text class="metric-label">当前页成功</text>
          <text class="metric-value">{{ pageStats.success }}</text>
        </view>
        <view class="metric-card warn">
          <text class="metric-label">当前页兜底</text>
          <text class="metric-value">{{ pageStats.fallback }}</text>
        </view>
        <view class="metric-card danger">
          <text class="metric-label">当前页失败</text>
          <text class="metric-value">{{ pageStats.failed }}</text>
        </view>
        <view class="metric-card">
          <text class="metric-label">平均耗时</text>
          <text class="metric-value">{{ pageStats.avgLatency }}</text>
        </view>
      </view>

      <view class="table-panel">
        <view class="table-head">
          <text class="table-col col-time">时间</text>
          <text class="table-col col-type">业务</text>
          <text class="table-col col-provider">Provider / Model</text>
          <text class="table-col col-status">状态</text>
          <text class="table-col col-latency">耗时</text>
          <text class="table-col col-confidence">置信度</text>
          <text class="table-col col-summary">响应摘要</text>
          <text class="table-col col-action">操作</text>
        </view>

        <view v-if="loading" class="empty-state">
          <text>正在加载 AI 调用记录...</text>
        </view>
        <view v-else-if="records.length">
          <view v-for="item in records" :key="item.id || item.requestId" class="table-row" @click="openDetail(item)">
            <view class="table-col col-time">
              <text class="primary-text">{{ formatTime(item.createTime) }}</text>
              <text class="minor-text">{{ shortRequestId(item.requestId) }}</text>
            </view>
            <view class="table-col col-type">
              <text class="plain-text">{{ getBizTypeLabel(item.bizType) }}</text>
              <text class="minor-text">{{ item.bizKey || '-' }}</text>
            </view>
            <view class="table-col col-provider">
              <text class="plain-text">{{ item.provider || '-' }}</text>
              <text class="minor-text">{{ item.model || item.providerVersion || '-' }}</text>
            </view>
            <view class="table-col col-status">
              <text class="status-pill" :class="getStatusClass(item.status)">{{ getStatusLabel(item.status) }}</text>
            </view>
            <view class="table-col col-latency">
              <text class="plain-text">{{ formatLatency(item.latencyMs) }}</text>
            </view>
            <view class="table-col col-confidence">
              <text class="plain-text">{{ formatConfidence(item.confidence) }}</text>
            </view>
            <view class="table-col col-summary">
              <text class="summary-text">{{ item.responseSummary || item.requestSummary || '-' }}</text>
            </view>
            <view class="table-col col-action" @click.stop>
              <button class="row-btn" @click="openDetail(item)">详情</button>
            </view>
          </view>
        </view>
        <view v-else class="empty-state">
          <text>暂无 AI 调用记录</text>
        </view>
      </view>

      <view class="pagination">
        <text class="page-meta">第 {{ pageNum }} / {{ totalPages }} 页</text>
        <view class="page-controls">
          <button class="page-btn" :disabled="pageNum <= 1 || loading" @click="prevPage">上一页</button>
          <button class="page-btn" :disabled="pageNum >= totalPages || loading" @click="nextPage">下一页</button>
        </view>
      </view>

      <view v-if="detailVisible" class="detail-modal" @click="closeDetail">
        <view class="detail-content" @click.stop>
          <view class="detail-header">
            <text class="detail-title">调用详情</text>
            <button class="close-btn" @click="closeDetail">关闭</button>
          </view>
          <view v-if="currentLog" class="detail-body">
            <view class="detail-grid">
              <view class="detail-item">
                <text class="detail-label">请求 ID</text>
                <text class="detail-value">{{ currentLog.requestId || '-' }}</text>
              </view>
              <view class="detail-item">
                <text class="detail-label">业务类型</text>
                <text class="detail-value">{{ getBizTypeLabel(currentLog.bizType) }}</text>
              </view>
              <view class="detail-item">
                <text class="detail-label">业务主键</text>
                <text class="detail-value">{{ currentLog.bizKey || '-' }}</text>
              </view>
              <view class="detail-item">
                <text class="detail-label">状态</text>
                <text class="status-pill" :class="getStatusClass(currentLog.status)">{{ getStatusLabel(currentLog.status) }}</text>
              </view>
              <view class="detail-item">
                <text class="detail-label">Provider</text>
                <text class="detail-value">{{ currentLog.provider || '-' }}</text>
              </view>
              <view class="detail-item">
                <text class="detail-label">模型</text>
                <text class="detail-value">{{ currentLog.model || '-' }}</text>
              </view>
              <view class="detail-item">
                <text class="detail-label">版本</text>
                <text class="detail-value">{{ currentLog.providerVersion || '-' }}</text>
              </view>
              <view class="detail-item">
                <text class="detail-label">耗时</text>
                <text class="detail-value">{{ formatLatency(currentLog.latencyMs) }}</text>
              </view>
            </view>

            <view class="detail-block">
              <text class="detail-label block">请求摘要</text>
              <text class="detail-text">{{ currentLog.requestSummary || '-' }}</text>
            </view>
            <view class="detail-block">
              <text class="detail-label block">响应摘要</text>
              <text class="detail-text">{{ currentLog.responseSummary || '-' }}</text>
            </view>
            <view class="detail-block">
              <text class="detail-label block">RAG 命中来源</text>
              <view v-if="splitSourceIds(currentLog.retrievedSourceIds).length" class="source-row">
                <text v-for="sourceId in splitSourceIds(currentLog.retrievedSourceIds)" :key="sourceId" class="source-chip">{{ sourceId }}</text>
              </view>
              <text v-else class="detail-text">-</text>
            </view>
            <view v-if="currentLog.errorMessage" class="detail-block error">
              <text class="detail-label block">错误信息</text>
              <text class="detail-text">{{ currentLog.errorMessage }}</text>
            </view>
            <view class="detail-actions">
              <button class="copy-btn" @click="copyCurrentLog">复制详情</button>
            </view>
          </view>
        </view>
      </view>
    </view>
  </admin-sidebar>
</template>

<script>
import adminSidebar from '@/admin/components/admin-sidebar/admin-sidebar'
import { listAiCallLogs } from '@/api/ai'
import { getAiErrorMessage } from '@/utils/request'

export default {
  components: { adminSidebar },
  data() {
    return {
      showSidebar: false,
      loading: false,
      records: [],
      total: 0,
      pageNum: 1,
      pageSize: 20,
      query: {
        bizType: '',
        status: ''
      },
      detailVisible: false,
      currentLog: null,
      bizTypeOptions: [
        { label: '全部业务', value: '' },
        { label: '客服 RAG', value: 'CUSTOMER_SERVICE_RAG' },
        { label: '运营周报', value: 'OPERATIONS_REPORT' },
        { label: '工单分析', value: 'WORKORDER_ANALYZE' }
      ],
      statusOptions: [
        { label: '全部状态', value: '' },
        { label: '成功', value: 'SUCCESS' },
        { label: '兜底', value: 'FALLBACK' },
        { label: '失败', value: 'FAILED' }
      ],
      pageSizeOptions: [10, 20, 50, 100]
    }
  },
  computed: {
    currentBizTypeLabel() {
      const option = this.bizTypeOptions.find(item => item.value === this.query.bizType)
      return option ? option.label : '全部业务'
    },
    currentStatusLabel() {
      const option = this.statusOptions.find(item => item.value === this.query.status)
      return option ? option.label : '全部状态'
    },
    totalPages() {
      return Math.max(1, Math.ceil(Number(this.total || 0) / Number(this.pageSize || 20)))
    },
    pageStats() {
      const stats = {
        success: 0,
        fallback: 0,
        failed: 0,
        avgLatency: '-'
      }
      let latencyTotal = 0
      let latencyCount = 0
      this.records.forEach(item => {
        const status = String(item.status || '').toUpperCase()
        if (status === 'SUCCESS') stats.success += 1
        if (status === 'FALLBACK') stats.fallback += 1
        if (status === 'FAILED') stats.failed += 1
        const latency = Number(item.latencyMs)
        if (Number.isFinite(latency)) {
          latencyTotal += latency
          latencyCount += 1
        }
      })
      if (latencyCount > 0) {
        stats.avgLatency = `${Math.round(latencyTotal / latencyCount)} ms`
      }
      return stats
    }
  },
  onLoad() {
    this.loadLogs()
  },
  methods: {
    handleBizTypeChange(e) {
      const option = this.bizTypeOptions[Number(e.detail.value)]
      this.query.bizType = option ? option.value : ''
      this.refreshLogs()
    },
    handleStatusChange(e) {
      const option = this.statusOptions[Number(e.detail.value)]
      this.query.status = option ? option.value : ''
      this.refreshLogs()
    },
    handlePageSizeChange(e) {
      const value = this.pageSizeOptions[Number(e.detail.value)]
      this.pageSize = value || 20
      this.refreshLogs()
    },
    refreshLogs() {
      this.pageNum = 1
      this.loadLogs()
    },
    async loadLogs() {
      this.loading = true
      try {
        const data = await listAiCallLogs({
          bizType: this.query.bizType || undefined,
          status: this.query.status || undefined,
          pageNum: this.pageNum,
          pageSize: this.pageSize
        })
        const page = this.normalizePage(data)
        this.records = page.records
        this.total = page.total
        this.pageNum = page.pageNum
        this.pageSize = page.pageSize
      } catch (error) {
        console.error('加载 AI 调用记录失败:', error)
        uni.showToast({ title: getAiErrorMessage(error), icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    normalizePage(data) {
      const body = data && data.data ? data.data : data
      const records = Array.isArray(body)
        ? body
        : (Array.isArray(body && body.records) ? body.records : [])
      return {
        records,
        total: Number((body && body.total) || records.length || 0),
        pageNum: Number((body && body.pageNum) || this.pageNum || 1),
        pageSize: Number((body && body.pageSize) || this.pageSize || 20)
      }
    },
    prevPage() {
      if (this.pageNum <= 1) return
      this.pageNum -= 1
      this.loadLogs()
    },
    nextPage() {
      if (this.pageNum >= this.totalPages) return
      this.pageNum += 1
      this.loadLogs()
    },
    openDetail(item) {
      this.currentLog = item
      this.detailVisible = true
    },
    closeDetail() {
      this.detailVisible = false
      this.currentLog = null
    },
    copyCurrentLog() {
      if (!this.currentLog) return
      const item = this.currentLog
      const text = [
        `requestId: ${item.requestId || '-'}`,
        `bizType: ${item.bizType || '-'}`,
        `bizKey: ${item.bizKey || '-'}`,
        `provider: ${item.provider || '-'}`,
        `model: ${item.model || '-'}`,
        `status: ${item.status || '-'}`,
        `latencyMs: ${item.latencyMs || '-'}`,
        `confidence: ${item.confidence || '-'}`,
        `sources: ${item.retrievedSourceIds || '-'}`,
        `request: ${item.requestSummary || '-'}`,
        `response: ${item.responseSummary || '-'}`,
        `error: ${item.errorMessage || '-'}`
      ].join('\n')
      uni.setClipboardData({
        data: text,
        success: () => uni.showToast({ title: '已复制', icon: 'success' })
      })
    },
    getBizTypeLabel(value) {
      const option = this.bizTypeOptions.find(item => item.value === value)
      return option ? option.label : (value || '-')
    },
    getStatusLabel(value) {
      const map = {
        SUCCESS: '成功',
        FALLBACK: '兜底',
        FAILED: '失败'
      }
      return map[String(value || '').toUpperCase()] || value || '-'
    },
    getStatusClass(value) {
      const status = String(value || '').toLowerCase()
      return {
        success: status === 'success',
        fallback: status === 'fallback',
        failed: status === 'failed'
      }
    },
    formatTime(value) {
      if (!value) return '-'
      return String(value).replace('T', ' ').slice(0, 19)
    },
    formatLatency(value) {
      if (value === null || value === undefined || value === '') return '-'
      return `${value} ms`
    },
    formatConfidence(value) {
      if (value === null || value === undefined || value === '') return '-'
      return `${value}%`
    },
    shortRequestId(value) {
      if (!value) return '-'
      return String(value).slice(0, 10)
    },
    splitSourceIds(value) {
      if (!value) return []
      return String(value)
        .split(',')
        .map(item => item.trim())
        .filter(Boolean)
    }
  }
}
</script>

<style scoped>
.log-page {
  --log-primary: #2563eb;
  --log-line: #e3ebf5;
  --log-text: #24384e;
  --log-muted: #7e8fa2;
  min-height: 100%;
  color: var(--log-text);
}

.filter-panel,
.metric-card,
.table-panel,
.pagination,
.detail-content {
  background: #ffffff;
  border: 1rpx solid var(--log-line);
  border-radius: 18rpx;
  box-shadow: 0 12rpx 28rpx rgba(23, 49, 78, 0.06);
}

.filter-panel {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24rpx;
  padding: 26rpx 30rpx;
  margin-bottom: 18rpx;
}

.page-title {
  display: block;
  font-size: 36rpx;
  font-weight: 700;
}

.page-subtitle {
  display: block;
  margin-top: 8rpx;
  font-size: 22rpx;
  color: var(--log-muted);
}

.filter-grid {
  display: grid;
  grid-template-columns: 200rpx 180rpx 160rpx 140rpx;
  gap: 14rpx;
  align-items: end;
}

.field-label {
  display: block;
  margin-bottom: 8rpx;
  font-size: 20rpx;
  color: var(--log-muted);
}

.picker-box {
  height: 64rpx;
  padding: 0 18rpx;
  border: 1rpx solid #dce6f2;
  border-radius: 12rpx;
  background: #fbfdff;
  color: var(--log-text);
  font-size: 23rpx;
  line-height: 64rpx;
  box-sizing: border-box;
}

.search-btn,
.row-btn,
.page-btn,
.close-btn,
.copy-btn {
  margin: 0;
  border: none;
  border-radius: 12rpx;
  font-size: 23rpx;
}

.search-btn {
  height: 64rpx;
  line-height: 64rpx;
  background: var(--log-primary);
  color: #ffffff;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 14rpx;
  margin-bottom: 18rpx;
}

.metric-card {
  min-height: 112rpx;
  padding: 20rpx;
  border-left: 6rpx solid #93c5fd;
}

.metric-card.success {
  border-left-color: #22c55e;
}

.metric-card.warn {
  border-left-color: #f59e0b;
}

.metric-card.danger {
  border-left-color: #ef4444;
}

.metric-label {
  display: block;
  font-size: 21rpx;
  color: var(--log-muted);
}

.metric-value {
  display: block;
  margin-top: 10rpx;
  font-size: 36rpx;
  font-weight: 800;
  color: #0f172a;
}

.table-panel {
  overflow: hidden;
}

.table-head,
.table-row {
  display: grid;
  grid-template-columns: 210rpx 220rpx 280rpx 130rpx 120rpx 120rpx minmax(260rpx, 1fr) 110rpx;
  align-items: center;
}

.table-head {
  min-height: 76rpx;
  padding: 0 18rpx;
  background: #f8fbff;
  border-bottom: 1rpx solid var(--log-line);
}

.table-row {
  min-height: 116rpx;
  padding: 0 18rpx;
  border-bottom: 1rpx solid #edf2f7;
}

.table-row:last-child {
  border-bottom: none;
}

.table-col {
  min-width: 0;
  padding: 16rpx 10rpx;
  font-size: 23rpx;
}

.primary-text,
.plain-text,
.minor-text,
.summary-text {
  display: block;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.primary-text,
.plain-text {
  color: var(--log-text);
  font-weight: 600;
}

.minor-text {
  margin-top: 6rpx;
  color: var(--log-muted);
  font-size: 20rpx;
}

.summary-text {
  color: #52687f;
  line-height: 1.45;
}

.status-pill {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  background: #f1f5f9;
  color: #475569;
  font-size: 21rpx;
  font-weight: 700;
}

.status-pill.success {
  background: #edf9f1;
  color: #2d8c59;
}

.status-pill.fallback {
  background: #fff7ea;
  color: #b97708;
}

.status-pill.failed {
  background: #fff1f3;
  color: #c44859;
}

.row-btn,
.page-btn,
.close-btn {
  min-height: 54rpx;
  line-height: 54rpx;
  padding: 0 18rpx;
  background: #f5f8fc;
  color: var(--log-text);
  border: 1rpx solid #dce6f2;
}

.empty-state {
  padding: 80rpx 20rpx;
  color: var(--log-muted);
  text-align: center;
  font-size: 26rpx;
}

.pagination {
  margin-top: 18rpx;
  padding: 18rpx 24rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16rpx;
}

.page-meta {
  font-size: 22rpx;
  color: var(--log-muted);
}

.page-controls {
  display: flex;
  gap: 12rpx;
}

.detail-modal {
  position: fixed;
  inset: 0;
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 30rpx;
  background: rgba(18, 34, 53, 0.52);
}

.detail-content {
  width: 100%;
  max-width: 920rpx;
  max-height: 84vh;
  overflow-y: auto;
}

.detail-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18rpx;
  padding: 26rpx 30rpx;
  border-bottom: 1rpx solid var(--log-line);
}

.detail-title {
  font-size: 32rpx;
  font-weight: 700;
}

.detail-body {
  padding: 28rpx 30rpx 32rpx;
}

.detail-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16rpx;
}

.detail-item,
.detail-block {
  min-width: 0;
  padding: 16rpx;
  border-radius: 14rpx;
  background: #f8fbff;
  border: 1rpx solid #e7edf5;
}

.detail-label {
  display: block;
  margin-bottom: 8rpx;
  color: var(--log-muted);
  font-size: 21rpx;
}

.detail-label.block {
  margin-bottom: 10rpx;
}

.detail-value,
.detail-text {
  display: block;
  color: var(--log-text);
  font-size: 24rpx;
  line-height: 1.55;
  word-break: break-word;
  white-space: pre-wrap;
}

.detail-block {
  margin-top: 16rpx;
}

.detail-block.error {
  background: #fff8f9;
  border-color: #ffd2d8;
}

.source-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8rpx;
}

.source-chip {
  padding: 5rpx 12rpx;
  border-radius: 999rpx;
  background: #eef5ff;
  color: #235fb8;
  font-size: 21rpx;
}

.detail-actions {
  display: flex;
  justify-content: flex-end;
  margin-top: 20rpx;
}

.copy-btn {
  height: 60rpx;
  line-height: 60rpx;
  padding: 0 24rpx;
  background: var(--log-primary);
  color: #ffffff;
}

@media (max-width: 1360rpx) {
  .filter-panel,
  .pagination {
    flex-direction: column;
    align-items: stretch;
  }

  .filter-grid,
  .metric-grid,
  .detail-grid {
    grid-template-columns: 1fr;
  }

  .table-panel {
    overflow-x: auto;
  }

  .table-head,
  .table-row {
    min-width: 1550rpx;
  }
}
</style>
