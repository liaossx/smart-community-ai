<template>
  <admin-sidebar
    :showSidebar="showSidebar"
    @update:showSidebar="showSidebar = $event"
    pageTitle="AI 运营周报"
    currentPage="/admin/pages/admin/ai-operations"
    pageBreadcrumb="管理后台 / AI 运营周报"
    :showPageBanner="false"
  >
    <view class="ops-page">
      <view class="filter-panel">
        <view class="title-group">
          <text class="page-title">AI 运营周报</text>
          <text class="page-subtitle">从业务表聚合 sourceData，生成运营摘要、风险提醒和建议动作。</text>
        </view>
        <view class="filter-grid">
          <view class="field">
            <text class="field-label">社区 ID</text>
            <input v-model="communityId" class="field-input" type="number" placeholder="不填统计全部" />
          </view>
          <view class="field">
            <text class="field-label">开始日期</text>
            <picker mode="date" :value="startDate" :end="endDate || today" @change="handleStartDateChange">
              <view class="date-picker">
                <text class="date-picker-text">{{ startDate || '请选择开始日期' }}</text>
                <text class="date-picker-icon">▾</text>
              </view>
            </picker>
          </view>
          <view class="field">
            <text class="field-label">结束日期</text>
            <picker mode="date" :value="endDate" :start="startDate" :end="today" @change="handleEndDateChange">
              <view class="date-picker">
                <text class="date-picker-text">{{ endDate || '请选择结束日期' }}</text>
                <text class="date-picker-icon">▾</text>
              </view>
            </picker>
          </view>
          <button class="generate-btn" :loading="loading" @click="generateReport">生成周报</button>
        </view>
        <view class="preset-row">
          <button
            v-for="item in presetRanges"
            :key="item.label"
            class="preset-btn"
            :disabled="loading"
            @click="applyPresetRange(item)"
          >
            {{ item.label }}
          </button>
        </view>
      </view>

      <view v-if="sourceData" class="metric-grid">
        <view class="metric-card">
          <text class="metric-label">报修总数</text>
          <text class="metric-value">{{ sourceData.repairTotal || 0 }}</text>
        </view>
        <view class="metric-card urgent">
          <text class="metric-label">紧急报修</text>
          <text class="metric-value">{{ sourceData.urgentRepairCount || 0 }}</text>
        </view>
        <view class="metric-card warn">
          <text class="metric-label">投诉待处理</text>
          <text class="metric-value">{{ sourceData.complaintPending || 0 }}</text>
        </view>
        <view class="metric-card">
          <text class="metric-label">访客数</text>
          <text class="metric-value">{{ sourceData.visitorTotal || 0 }}</text>
        </view>
        <view class="metric-card warn">
          <text class="metric-label">欠费户数</text>
          <text class="metric-value">{{ sourceData.feeUnpaidCount || 0 }}</text>
        </view>
        <view class="metric-card">
          <text class="metric-label">公告数</text>
          <text class="metric-value">{{ sourceData.noticePublishedCount || 0 }}</text>
        </view>
      </view>

      <view v-if="report" class="report-layout">
        <view class="report-main">
          <view class="report-card">
            <view class="report-header">
              <view>
                <text class="report-title">{{ report.reportTitle || 'AI 运营周报' }}</text>
                <text class="report-meta">{{ report.provider || '-' }} / {{ report.model || '-' }}</text>
              </view>
              <text class="review-pill" :class="{ warning: report.manualReviewNeeded }">
                {{ report.manualReviewNeeded ? '需要人工复核' : getConfidenceLabel(report.confidence) }}
              </text>
            </view>
            <text class="section-title">运营摘要</text>
            <text class="summary-text">{{ report.executiveSummary || '-' }}</text>
          </view>

          <view class="report-card">
            <text class="section-title">周亮点</text>
            <view class="list-block">
              <text v-for="item in report.weeklyHighlights || []" :key="item" class="list-item">{{ item }}</text>
              <text v-if="!(report.weeklyHighlights || []).length" class="empty-line">暂无亮点</text>
            </view>
          </view>

          <view class="report-card">
            <text class="section-title">风险提醒</text>
            <view v-if="(report.riskAlerts || []).length" class="risk-list">
              <view v-for="risk in report.riskAlerts" :key="risk.description" class="risk-item" :class="getRiskClass(risk.riskLevel)">
                <view class="risk-head">
                  <text class="risk-type">{{ risk.riskType || 'RISK' }}</text>
                  <text class="risk-level">{{ risk.riskLevel || '-' }}</text>
                </view>
                <text class="risk-desc">{{ risk.description || '-' }}</text>
                <text class="risk-action">{{ risk.suggestedAction || '-' }}</text>
              </view>
            </view>
            <text v-else class="empty-line">暂无风险提醒</text>
          </view>

          <view class="report-card">
            <text class="section-title">居民诉求总结</text>
            <text class="summary-text">{{ report.residentAppealSummary || '-' }}</text>
            <text class="section-title second">建议动作</text>
            <view class="list-block">
              <text v-for="item in report.recommendedActions || []" :key="item" class="list-item">{{ item }}</text>
              <text v-if="!(report.recommendedActions || []).length" class="empty-line">暂无建议动作</text>
            </view>
          </view>
        </view>

        <view class="source-panel">
          <view class="source-head">
            <text class="section-title">数据来源</text>
            <button class="copy-btn" @click="copyReport">复制周报</button>
          </view>
          <view class="source-list">
            <view class="source-line">
              <text>社区</text>
              <text>{{ sourceData.communityName || sourceData.communityId || '全部社区' }}</text>
            </view>
            <view class="source-line">
              <text>周期</text>
              <text>{{ sourceData.startDate || startDate }} 至 {{ sourceData.endDate || endDate }}</text>
            </view>
            <view class="source-line">
              <text>报修待处理</text>
              <text>{{ sourceData.repairPending || 0 }}</text>
            </view>
            <view class="source-line">
              <text>报修已完成</text>
              <text>{{ sourceData.repairCompleted || 0 }}</text>
            </view>
          </view>
          <view class="source-group">
            <text class="source-group-title">高频报修类型</text>
            <text v-for="item in sourceData.topRepairCategories || []" :key="item" class="tag">{{ item }}</text>
            <text v-if="!(sourceData.topRepairCategories || []).length" class="empty-line">暂无</text>
          </view>
          <view class="source-group">
            <text class="source-group-title">近期风险事件</text>
            <text v-for="item in sourceData.recentRiskEvents || []" :key="item" class="source-event">{{ item }}</text>
            <text v-if="!(sourceData.recentRiskEvents || []).length" class="empty-line">暂无</text>
          </view>
        </view>
      </view>

      <view v-else class="empty-panel">
        <text>{{ loading ? '正在生成 AI 周报...' : '选择日期范围后点击“生成周报”。' }}</text>
      </view>
      <view v-if="errorMessage" class="error-panel">
        <text>{{ errorMessage }}</text>
      </view>
    </view>
  </admin-sidebar>
</template>

<script>
import { generateOperationsReport } from '@/api/ai'
import { getAiErrorMessage } from '@/utils/request'
import { getAiBaseUrl } from '@/config/env'
import adminSidebar from '@/admin/components/admin-sidebar/admin-sidebar'

const REPORT_CACHE_KEY = 'ai_operations_report_state_v1'

export default {
  components: { adminSidebar },
  data() {
    return {
      showSidebar: false,
      communityId: '',
      startDate: '',
      endDate: '',
      today: '',
      loading: false,
      sourceData: null,
      report: null,
      errorMessage: '',
      presetRanges: [
        { label: '最近 7 天', startOffset: 6 },
        { label: '最近 30 天', startOffset: 29 },
        { label: '本月', currentMonth: true }
      ]
    }
  },
  onLoad() {
    this.initDefaultDates()
    this.restoreLastState()
  },
  computed: {
    aiServiceBaseUrl() {
      return getAiBaseUrl()
    }
  },
  methods: {
    initDefaultDates() {
      const end = new Date()
      const start = new Date()
      start.setDate(end.getDate() - 6)
      this.today = this.formatDate(end)
      this.startDate = this.formatDate(start)
      this.endDate = this.today
    },
    formatDate(date) {
      const y = date.getFullYear()
      const m = String(date.getMonth() + 1).padStart(2, '0')
      const d = String(date.getDate()).padStart(2, '0')
      return `${y}-${m}-${d}`
    },
    handleStartDateChange(e) {
      const value = e && e.detail ? e.detail.value : ''
      if (!value) return
      this.startDate = value
      if (this.endDate && this.endDate < value) {
        this.endDate = value
      }
    },
    handleEndDateChange(e) {
      const value = e && e.detail ? e.detail.value : ''
      if (!value) return
      this.endDate = value
      if (this.startDate && this.startDate > value) {
        this.startDate = value
      }
    },
    applyPresetRange(item) {
      const end = new Date()
      const start = new Date()
      if (item.currentMonth) {
        start.setDate(1)
      } else {
        start.setDate(end.getDate() - item.startOffset)
      }
      this.startDate = this.formatDate(start)
      this.endDate = this.formatDate(end)
      this.generateReport()
    },
    async generateReport() {
      if (!this.startDate || !this.endDate) {
        uni.showToast({ title: '请填写日期范围', icon: 'none' })
        return
      }

      this.loading = true
      this.errorMessage = ''
      try {
        const params = {
          communityId: this.communityId ? Number(this.communityId) : undefined,
          startDate: this.startDate,
          endDate: this.endDate
        }
        const data = await generateOperationsReport(params)
        this.sourceData = data.sourceData || null
        this.report = data.report || null
        this.saveLastState()
      } catch (error) {
        console.error('生成 AI 运营周报失败:', error)
        this.errorMessage = getAiErrorMessage(error)
        uni.showToast({ title: this.errorMessage, icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    restoreLastState() {
      try {
        const cached = uni.getStorageSync(REPORT_CACHE_KEY)
        if (!cached || typeof cached !== 'object') return
        this.communityId = cached.communityId || ''
        this.startDate = cached.startDate || this.startDate
        this.endDate = cached.endDate || this.endDate
        this.sourceData = cached.sourceData || null
        this.report = cached.report || null
      } catch (error) {
        console.warn('恢复 AI 运营周报缓存失败:', error)
      }
    },
    saveLastState() {
      try {
        uni.setStorageSync(REPORT_CACHE_KEY, {
          communityId: this.communityId,
          startDate: this.startDate,
          endDate: this.endDate,
          sourceData: this.sourceData,
          report: this.report,
          savedAt: Date.now()
        })
      } catch (error) {
        console.warn('保存 AI 运营周报缓存失败:', error)
      }
    },
    getConfidenceLabel(confidence) {
      const value = Number(confidence)
      if (value >= 85) return '高可信'
      if (value >= 65) return '建议人工确认'
      return '低可信，仅供参考'
    },
    getRiskClass(level) {
      const value = String(level || '').toLowerCase()
      return {
        low: value === 'low',
        medium: value === 'medium',
        high: value === 'high',
        critical: value === 'critical'
      }
    },
    copyReport() {
      if (!this.report) return
      const text = [
        this.report.reportTitle,
        this.report.executiveSummary,
        '',
        '风险提醒:',
        ...(this.report.riskAlerts || []).map(item => `${item.riskLevel || '-'} ${item.description || ''} ${item.suggestedAction || ''}`),
        '',
        '建议动作:',
        ...(this.report.recommendedActions || [])
      ].filter(item => item !== undefined && item !== null).join('\n')

      uni.setClipboardData({
        data: text,
        success: () => uni.showToast({ title: '已复制周报', icon: 'success' })
      })
    }
  }
}
</script>

<style scoped>
.ops-page {
  --ops-primary: #2563eb;
  --ops-line: #e3ebf5;
  --ops-text: #24384e;
  --ops-muted: #7e8fa2;
  min-height: 100%;
  color: var(--ops-text);
}

.filter-panel,
.metric-card,
.report-card,
.source-panel,
.empty-panel {
  background: #ffffff;
  border: 1rpx solid var(--ops-line);
  border-radius: 18rpx;
  box-shadow: 0 12rpx 28rpx rgba(23, 49, 78, 0.06);
}

.filter-panel {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24rpx;
  padding: 26rpx 30rpx;
  margin-bottom: 20rpx;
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
  color: var(--ops-muted);
}

.filter-grid {
  display: grid;
  grid-template-columns: 180rpx 220rpx 220rpx 180rpx;
  gap: 14rpx;
  align-items: end;
}

.preset-row {
  display: flex;
  gap: 12rpx;
  flex-wrap: wrap;
  margin-top: 18rpx;
}

.preset-btn {
  margin: 0;
  padding: 0 18rpx;
  height: 54rpx;
  line-height: 54rpx;
  border-radius: 12rpx;
  border: 1rpx solid #dce6f2;
  background: #f8fbff;
  color: #2563eb;
  font-size: 22rpx;
}

.field-label {
  display: block;
  margin-bottom: 8rpx;
  font-size: 20rpx;
  color: var(--ops-muted);
}

.field-input,
.date-picker {
  height: 64rpx;
  padding: 0 18rpx;
  border: 1rpx solid #dce6f2;
  border-radius: 12rpx;
  background: #fbfdff;
  font-size: 23rpx;
  box-sizing: border-box;
}

.date-picker {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.date-picker-text {
  font-size: 23rpx;
  color: var(--ops-text);
}

.date-picker-icon {
  font-size: 18rpx;
  color: #99a4ae;
}

.generate-btn,
.copy-btn {
  margin: 0;
  border: none;
  border-radius: 12rpx;
  background: var(--ops-primary);
  color: #ffffff;
}

.generate-btn {
  height: 64rpx;
  line-height: 64rpx;
  font-size: 23rpx;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 14rpx;
  margin-bottom: 20rpx;
}

.metric-card {
  padding: 20rpx;
  min-height: 112rpx;
}

.metric-card.urgent {
  border-color: #ffd2d8;
  background: #fff8f9;
}

.metric-card.warn {
  border-color: #ffe2b8;
  background: #fffaf2;
}

.metric-label {
  display: block;
  font-size: 21rpx;
  color: var(--ops-muted);
}

.metric-value {
  display: block;
  margin-top: 10rpx;
  font-size: 38rpx;
  font-weight: 700;
}

.report-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 420rpx;
  gap: 20rpx;
}

.report-card {
  padding: 24rpx;
  margin-bottom: 18rpx;
}

.report-header,
.source-head,
.risk-head,
.source-line {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14rpx;
}

.report-title {
  display: block;
  font-size: 32rpx;
  font-weight: 700;
}

.report-meta {
  display: block;
  margin-top: 8rpx;
  font-size: 21rpx;
  color: var(--ops-muted);
}

.review-pill {
  padding: 7rpx 16rpx;
  border-radius: 999rpx;
  background: #edf9f1;
  color: #2d8c59;
  font-size: 22rpx;
  font-weight: 700;
}

.review-pill.warning {
  background: #fff1f3;
  color: #c44859;
}

.section-title {
  display: block;
  margin-bottom: 14rpx;
  font-size: 26rpx;
  font-weight: 700;
}

.section-title.second {
  margin-top: 22rpx;
}

.summary-text,
.list-item,
.empty-line,
.risk-desc,
.risk-action,
.source-event {
  display: block;
  font-size: 24rpx;
  line-height: 1.55;
  color: #52687f;
}

.list-block {
  display: flex;
  flex-direction: column;
  gap: 10rpx;
}

.risk-list {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
}

.risk-item {
  padding: 16rpx;
  border-radius: 14rpx;
  border: 1rpx solid #e3ebf5;
  background: #f8fbff;
}

.risk-item.medium {
  border-color: #ffe2b8;
  background: #fffaf2;
}

.risk-item.high,
.risk-item.critical {
  border-color: #ffd2d8;
  background: #fff8f9;
}

.risk-type {
  font-size: 22rpx;
  font-weight: 700;
}

.risk-level {
  font-size: 21rpx;
  color: var(--ops-muted);
}

.risk-action {
  margin-top: 8rpx;
  color: #24384e;
  font-weight: 600;
}

.source-panel {
  padding: 24rpx;
  align-self: start;
}

.copy-btn {
  height: 52rpx;
  line-height: 52rpx;
  padding: 0 18rpx;
  font-size: 21rpx;
}

.source-list {
  margin-bottom: 18rpx;
}

.source-line {
  padding: 12rpx 0;
  border-bottom: 1rpx solid var(--ops-line);
  font-size: 22rpx;
  color: #52687f;
}

.source-group {
  margin-top: 18rpx;
}

.source-group-title {
  display: block;
  margin-bottom: 10rpx;
  font-size: 23rpx;
  font-weight: 700;
}

.tag {
  display: inline-flex;
  margin: 0 8rpx 8rpx 0;
  padding: 6rpx 12rpx;
  border-radius: 999rpx;
  background: #eef5ff;
  color: #235fb8;
  font-size: 21rpx;
}

.empty-panel {
  padding: 70rpx 20rpx;
  text-align: center;
  color: var(--ops-muted);
  font-size: 26rpx;
}

.error-panel {
  margin-top: 20rpx;
  padding: 18rpx 22rpx;
  border: 1rpx solid #fecaca;
  border-radius: 14rpx;
  background: #fff1f2;
  color: #b91c1c;
  font-size: 24rpx;
}

@media (max-width: 1360rpx) {
  .filter-panel,
  .report-layout {
    grid-template-columns: 1fr;
    flex-direction: column;
    align-items: stretch;
  }

  .filter-grid,
  .metric-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
