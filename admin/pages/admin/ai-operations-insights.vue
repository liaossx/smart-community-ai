<template>
  <admin-sidebar
    :showSidebar="showSidebar"
    @update:showSidebar="showSidebar = $event"
    pageTitle="AI 运营洞察中心"
    currentPage="/admin/pages/admin/ai-operations-insights"
    pageBreadcrumb="管理后台 / AI 运营洞察中心"
    :showPageBanner="false"
  >
    <view class="ops-page">
      <view class="hero-panel">
        <view class="hero-copy">
          <text class="eyebrow">JAVA + AI DATA ANALYSIS</text>
          <text class="page-title">AI 运营洞察中心</text>
          <text class="page-subtitle">
            从业务库聚合报修、投诉、欠费与风险事件，再由 AI 生成风险判断、证据链和处理动作。
          </text>
        </view>
        <view class="hero-status" :class="riskClass">
          <text class="status-label">当前风险</text>
          <text class="status-value">{{ displayRiskLevel }}</text>
          <text class="status-meta">{{ insights ? (insights.provider || '-') : '等待生成' }}</text>
        </view>
      </view>

      <view class="filter-panel">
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
          <button class="generate-btn" :loading="loading" @click="generateInsights">生成 AI 洞察</button>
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
        <view class="metric-card danger">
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

      <view v-if="insights" class="insight-layout">
        <view class="insight-main">
          <view class="headline-card" :class="riskClass">
            <view>
              <text class="headline-label">AI 总结</text>
              <text class="headline-title">{{ insights.headline || '已生成运营洞察' }}</text>
              <text class="headline-summary">{{ insights.summary || '-' }}</text>
              <text class="provider-line">
                {{ insights.provider || '-' }} / {{ insights.model || '-' }} / 置信度 {{ insights.confidence || 0 }}%
              </text>
            </view>
            <view class="review-box" :class="{ active: insights.manualReviewNeeded }">
              <text class="review-title">{{ insights.manualReviewNeeded ? '需要人工复核' : '自动分析通过' }}</text>
              <text class="review-desc">{{ insights.manualReviewNeeded ? '存在风险或积压信号' : '暂未触发高风险规则' }}</text>
            </view>
          </view>

          <view class="section-head">
            <text class="section-title">AI 洞察卡片</text>
            <text class="section-subtitle">每张卡片都包含证据链，避免“AI 空口判断”。</text>
          </view>
          <view class="insight-card-grid">
            <view
              v-for="card in insightCards"
              :key="card.title"
              class="insight-card"
              :class="getRiskClass(card.riskLevel)"
            >
              <view class="card-top">
                <text class="card-type">{{ card.insightType || 'INSIGHT' }}</text>
                <text class="card-risk">{{ getRiskLabel(card.riskLevel) }}</text>
              </view>
              <text class="card-title">{{ card.title || '-' }}</text>
              <text class="card-analysis">{{ card.analysis || '-' }}</text>
              <view class="evidence-block">
                <text class="mini-title">证据</text>
                <text v-for="item in card.evidence || []" :key="item" class="evidence-item">{{ item }}</text>
                <text v-if="!(card.evidence || []).length" class="empty-line">暂无证据明细</text>
              </view>
              <view class="action-block">
                <text class="mini-title">建议动作</text>
                <text class="action-text">{{ card.recommendedAction || '-' }}</text>
              </view>
            </view>
          </view>
        </view>

        <view class="side-panel">
          <view class="side-card">
            <view class="side-card-head">
              <text class="section-title">行动清单</text>
              <button class="copy-btn" @click="copyInsights">复制洞察</button>
            </view>
            <view v-if="actionItems.length" class="action-list">
              <view v-for="item in actionItems" :key="item.task" class="action-item" :class="getPriorityClass(item.priority)">
                <view class="action-head">
                  <text class="priority">{{ item.priority || 'P2' }}</text>
                  <text class="deadline">{{ item.deadline || '本周内' }}</text>
                </view>
                <text class="task">{{ item.task || '-' }}</text>
                <text class="owner">{{ item.ownerRole || '物业运营负责人' }}</text>
                <text class="reason">{{ item.reason || '-' }}</text>
              </view>
            </view>
            <text v-else class="empty-line">暂无行动项</text>
          </view>

          <view class="side-card">
            <text class="section-title">数据来源</text>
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
      </view>

      <view v-else class="empty-panel">
        <text>{{ loading ? '正在生成 AI 运营洞察...' : '选择日期范围后点击“生成 AI 洞察”。' }}</text>
      </view>

      <view v-if="errorMessage" class="error-panel">
        <text>{{ errorMessage }}</text>
      </view>
    </view>
  </admin-sidebar>
</template>

<script>
import { generateOperationsInsights } from '@/api/ai'
import { getAiErrorMessage } from '@/utils/request'
import { getAiBaseUrl } from '@/config/env'
import adminSidebar from '@/admin/components/admin-sidebar/admin-sidebar'

const INSIGHTS_CACHE_KEY = 'ai_operations_insights_state_v1'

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
      insights: null,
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
    },
    insightCards() {
      return (this.insights && this.insights.insightCards) || []
    },
    actionItems() {
      return (this.insights && this.insights.actionItems) || []
    },
    riskClass() {
      return this.getRiskClass(this.insights && this.insights.overallRiskLevel)
    },
    displayRiskLevel() {
      return this.getRiskLabel(this.insights && this.insights.overallRiskLevel)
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
      this.generateInsights()
    },
    async generateInsights() {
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
        const data = await generateOperationsInsights(params)
        this.sourceData = data.sourceData || null
        this.insights = data.insights || null
        this.saveLastState()
      } catch (error) {
        console.error('生成 AI 运营洞察失败:', error)
        this.errorMessage = getAiErrorMessage(error)
        uni.showToast({ title: this.errorMessage, icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    restoreLastState() {
      try {
        const cached = uni.getStorageSync(INSIGHTS_CACHE_KEY)
        if (!cached || typeof cached !== 'object') return
        this.communityId = cached.communityId || ''
        this.startDate = cached.startDate || this.startDate
        this.endDate = cached.endDate || this.endDate
        this.sourceData = cached.sourceData || null
        this.insights = cached.insights || null
      } catch (error) {
        console.warn('恢复 AI 运营洞察缓存失败:', error)
      }
    },
    saveLastState() {
      try {
        uni.setStorageSync(INSIGHTS_CACHE_KEY, {
          communityId: this.communityId,
          startDate: this.startDate,
          endDate: this.endDate,
          sourceData: this.sourceData,
          insights: this.insights,
          savedAt: Date.now()
        })
      } catch (error) {
        console.warn('保存 AI 运营洞察缓存失败:', error)
      }
    },
    getRiskLabel(level) {
      const value = String(level || '').toUpperCase()
      if (value === 'CRITICAL') return '紧急'
      if (value === 'HIGH') return '高风险'
      if (value === 'MEDIUM') return '需关注'
      if (value === 'LOW') return '平稳'
      return '待分析'
    },
    getRiskClass(level) {
      const value = String(level || '').toLowerCase()
      return {
        low: value === 'low',
        medium: value === 'medium',
        high: value === 'high',
        critical: value === 'critical',
        pending: !value
      }
    },
    getPriorityClass(priority) {
      const value = String(priority || '').toLowerCase()
      return {
        p0: value === 'p0',
        p1: value === 'p1',
        p2: value === 'p2',
        p3: value === 'p3'
      }
    },
    copyInsights() {
      if (!this.insights) return
      const text = [
        this.insights.headline,
        this.insights.summary,
        '',
        'AI 洞察:',
        ...this.insightCards.map(card => `${card.riskLevel || '-'} ${card.title || ''}\n证据: ${(card.evidence || []).join('；')}\n建议: ${card.recommendedAction || ''}`),
        '',
        '行动清单:',
        ...this.actionItems.map(item => `${item.priority || 'P2'} ${item.ownerRole || ''} ${item.task || ''} ${item.deadline || ''}`)
      ].filter(item => item !== undefined && item !== null).join('\n')

      uni.setClipboardData({
        data: text,
        success: () => uni.showToast({ title: '已复制洞察', icon: 'success' })
      })
    }
  }
}
</script>

<style scoped>
.ops-page {
  --ops-bg: #f4f8fb;
  --ops-panel: #ffffff;
  --ops-line: #dfe9f2;
  --ops-text: #182b3d;
  --ops-muted: #6f8192;
  --ops-blue: #1f6feb;
  --ops-green: #0f8f6b;
  --ops-amber: #c77a14;
  --ops-red: #c93545;
  --ops-ink: #112235;
  min-height: 100%;
  color: var(--ops-text);
}

.hero-panel {
  position: relative;
  display: flex;
  justify-content: space-between;
  gap: 28rpx;
  padding: 34rpx;
  margin-bottom: 20rpx;
  overflow: hidden;
  border-radius: 26rpx;
  background:
    radial-gradient(circle at 12% 18%, rgba(31, 111, 235, 0.22), transparent 28%),
    radial-gradient(circle at 84% 8%, rgba(15, 143, 107, 0.20), transparent 24%),
    linear-gradient(135deg, #0f2235 0%, #173e57 58%, #1b5b5a 100%);
  color: #ffffff;
  box-shadow: 0 22rpx 50rpx rgba(17, 34, 53, 0.18);
}

.hero-panel::after {
  content: '';
  position: absolute;
  right: -120rpx;
  bottom: -150rpx;
  width: 420rpx;
  height: 420rpx;
  border: 1rpx solid rgba(255, 255, 255, 0.14);
  border-radius: 50%;
}

.hero-copy,
.hero-status {
  position: relative;
  z-index: 1;
}

.eyebrow {
  display: block;
  margin-bottom: 12rpx;
  color: rgba(255, 255, 255, 0.7);
  font-size: 20rpx;
  letter-spacing: 3rpx;
}

.page-title {
  display: block;
  font-size: 44rpx;
  font-weight: 800;
}

.page-subtitle {
  display: block;
  max-width: 760rpx;
  margin-top: 12rpx;
  color: rgba(255, 255, 255, 0.78);
  font-size: 24rpx;
  line-height: 1.55;
}

.hero-status {
  min-width: 260rpx;
  padding: 24rpx;
  border: 1rpx solid rgba(255, 255, 255, 0.2);
  border-radius: 22rpx;
  background: rgba(255, 255, 255, 0.12);
  backdrop-filter: blur(16rpx);
}

.status-label,
.status-meta {
  display: block;
  color: rgba(255, 255, 255, 0.72);
  font-size: 22rpx;
}

.status-value {
  display: block;
  margin: 12rpx 0;
  font-size: 42rpx;
  font-weight: 800;
}

.filter-panel,
.metric-card,
.headline-card,
.insight-card,
.side-card,
.empty-panel {
  border: 1rpx solid var(--ops-line);
  border-radius: 22rpx;
  background: var(--ops-panel);
  box-shadow: 0 14rpx 34rpx rgba(24, 43, 61, 0.07);
}

.filter-panel {
  padding: 24rpx;
  margin-bottom: 20rpx;
}

.filter-grid {
  display: grid;
  grid-template-columns: 180rpx 230rpx 230rpx 200rpx;
  gap: 16rpx;
  align-items: end;
}

.field-label {
  display: block;
  margin-bottom: 8rpx;
  color: var(--ops-muted);
  font-size: 21rpx;
}

.field-input,
.date-picker {
  height: 66rpx;
  padding: 0 18rpx;
  border: 1rpx solid #d9e5ef;
  border-radius: 14rpx;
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
  color: var(--ops-text);
  font-size: 23rpx;
}

.date-picker-icon {
  color: #92a3b3;
  font-size: 18rpx;
}

.generate-btn,
.copy-btn,
.preset-btn {
  margin: 0;
  border: none;
  border-radius: 14rpx;
}

.generate-btn {
  height: 66rpx;
  line-height: 66rpx;
  background: var(--ops-blue);
  color: #ffffff;
  font-size: 24rpx;
  font-weight: 700;
}

.preset-row {
  display: flex;
  gap: 12rpx;
  flex-wrap: wrap;
  margin-top: 18rpx;
}

.preset-btn {
  padding: 0 20rpx;
  height: 54rpx;
  line-height: 54rpx;
  border: 1rpx solid #d9e5ef;
  background: #f7fbff;
  color: #235fb8;
  font-size: 22rpx;
}

.metric-grid {
  display: grid;
  grid-template-columns: repeat(6, minmax(0, 1fr));
  gap: 14rpx;
  margin-bottom: 20rpx;
}

.metric-card {
  padding: 22rpx;
  min-height: 116rpx;
}

.metric-card.danger {
  border-color: #ffd2d8;
  background: #fff7f8;
}

.metric-card.warn {
  border-color: #ffe2b8;
  background: #fffaf2;
}

.metric-label {
  display: block;
  color: var(--ops-muted);
  font-size: 21rpx;
}

.metric-value {
  display: block;
  margin-top: 10rpx;
  color: var(--ops-ink);
  font-size: 40rpx;
  font-weight: 800;
}

.insight-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 430rpx;
  gap: 20rpx;
}

.headline-card {
  display: flex;
  justify-content: space-between;
  gap: 24rpx;
  padding: 28rpx;
  margin-bottom: 22rpx;
  border-left: 8rpx solid var(--ops-blue);
}

.headline-card.low {
  border-left-color: var(--ops-green);
}

.headline-card.medium {
  border-left-color: var(--ops-amber);
}

.headline-card.high,
.headline-card.critical {
  border-left-color: var(--ops-red);
}

.headline-label,
.provider-line,
.section-subtitle,
.empty-line,
.reason,
.owner {
  display: block;
  color: var(--ops-muted);
  font-size: 22rpx;
}

.headline-title {
  display: block;
  margin-top: 8rpx;
  color: var(--ops-ink);
  font-size: 36rpx;
  font-weight: 800;
}

.headline-summary {
  display: block;
  margin-top: 12rpx;
  color: #52687f;
  font-size: 25rpx;
  line-height: 1.6;
}

.provider-line {
  margin-top: 14rpx;
}

.review-box {
  min-width: 210rpx;
  padding: 20rpx;
  border-radius: 18rpx;
  background: #eef8f3;
  color: var(--ops-green);
}

.review-box.active {
  background: #fff1f3;
  color: var(--ops-red);
}

.review-title,
.review-desc {
  display: block;
}

.review-title {
  font-size: 26rpx;
  font-weight: 800;
}

.review-desc {
  margin-top: 8rpx;
  font-size: 21rpx;
}

.section-head {
  margin: 8rpx 0 16rpx;
}

.section-title {
  display: block;
  color: var(--ops-ink);
  font-size: 28rpx;
  font-weight: 800;
}

.insight-card-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16rpx;
}

.insight-card {
  padding: 24rpx;
  border-top: 6rpx solid #b8c7d8;
}

.insight-card.low {
  border-top-color: var(--ops-green);
}

.insight-card.medium {
  border-top-color: var(--ops-amber);
}

.insight-card.high,
.insight-card.critical {
  border-top-color: var(--ops-red);
}

.card-top,
.side-card-head,
.action-head,
.source-line {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12rpx;
}

.card-type,
.card-risk,
.priority,
.deadline {
  font-size: 21rpx;
  font-weight: 800;
}

.card-type {
  color: #5c7288;
}

.card-risk {
  color: var(--ops-blue);
}

.card-title {
  display: block;
  margin-top: 14rpx;
  color: var(--ops-ink);
  font-size: 29rpx;
  font-weight: 800;
}

.card-analysis,
.action-text,
.source-event,
.task {
  display: block;
  color: #52687f;
  font-size: 24rpx;
  line-height: 1.55;
}

.card-analysis {
  margin-top: 10rpx;
}

.evidence-block,
.action-block {
  margin-top: 18rpx;
  padding: 16rpx;
  border-radius: 16rpx;
  background: #f7fafc;
}

.mini-title {
  display: block;
  margin-bottom: 8rpx;
  color: var(--ops-ink);
  font-size: 22rpx;
  font-weight: 800;
}

.evidence-item {
  display: block;
  margin-top: 6rpx;
  color: #5c7288;
  font-size: 22rpx;
  line-height: 1.45;
}

.side-card {
  padding: 24rpx;
  margin-bottom: 18rpx;
}

.copy-btn {
  height: 52rpx;
  line-height: 52rpx;
  padding: 0 18rpx;
  background: var(--ops-ink);
  color: #ffffff;
  font-size: 21rpx;
}

.action-list {
  display: flex;
  flex-direction: column;
  gap: 14rpx;
  margin-top: 16rpx;
}

.action-item {
  padding: 18rpx;
  border-radius: 16rpx;
  background: #f7fafc;
  border: 1rpx solid #e3edf5;
}

.action-item.p0,
.action-item.p1 {
  border-color: #ffd2d8;
  background: #fff7f8;
}

.priority {
  color: var(--ops-red);
}

.deadline {
  color: var(--ops-muted);
}

.task {
  margin-top: 10rpx;
  color: var(--ops-ink);
  font-weight: 800;
}

.owner,
.reason {
  margin-top: 8rpx;
}

.source-line {
  padding: 14rpx 0;
  border-bottom: 1rpx solid var(--ops-line);
  color: #52687f;
  font-size: 22rpx;
}

.source-group {
  margin-top: 18rpx;
}

.source-group-title {
  display: block;
  margin-bottom: 10rpx;
  color: var(--ops-ink);
  font-size: 23rpx;
  font-weight: 800;
}

.tag {
  display: inline-flex;
  margin: 0 8rpx 8rpx 0;
  padding: 7rpx 13rpx;
  border-radius: 999rpx;
  background: #eef5ff;
  color: #235fb8;
  font-size: 21rpx;
}

.empty-panel {
  padding: 72rpx 20rpx;
  text-align: center;
  color: var(--ops-muted);
  font-size: 26rpx;
}

.error-panel {
  margin-top: 20rpx;
  padding: 18rpx 22rpx;
  border: 1rpx solid #fecaca;
  border-radius: 16rpx;
  background: #fff1f2;
  color: #b91c1c;
  font-size: 24rpx;
}

@media (max-width: 1360rpx) {
  .hero-panel,
  .headline-card {
    flex-direction: column;
  }

  .filter-grid,
  .metric-grid,
  .insight-layout,
  .insight-card-grid {
    grid-template-columns: 1fr;
  }
}
</style>
