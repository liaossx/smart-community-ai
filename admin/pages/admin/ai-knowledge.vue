<template>
  <admin-sidebar
    :showSidebar="showSidebar"
    @update:showSidebar="showSidebar = $event"
    pageTitle="AI 知识库"
    currentPage="/admin/pages/admin/ai-knowledge"
    pageBreadcrumb="管理后台 / AI 知识库"
    :showPageBanner="false"
  >
    <view class="knowledge-page">
      <view class="toolbar-panel">
        <view>
          <text class="page-title">知识库管理</text>
          <text class="page-subtitle">维护 FAQ、物业制度和流程知识，供 RAG 客服回答时引用。</text>
        </view>
        <view class="toolbar-actions">
          <button class="ghost-btn" :loading="syncing" @click="handleSyncNotices">同步公告</button>
          <button class="ghost-btn" :loading="embeddingRebuilding" @click="handleRebuildEmbeddings">重建向量</button>
          <button class="primary-btn" @click="startCreate">新增知识</button>
        </view>
      </view>

      <view class="overview-grid">
        <view v-for="card in overviewCards" :key="card.label" class="overview-card" :class="card.tone">
          <text class="overview-label">{{ card.label }}</text>
          <text class="overview-value">{{ card.value }}</text>
          <text class="overview-desc">{{ card.desc }}</text>
        </view>
        <view class="sync-card" :class="{ empty: !lastSyncResult }">
          <view class="sync-head">
            <text class="sync-title">最近同步</text>
            <text class="sync-status">{{ lastSyncResult ? '已同步' : '暂无记录' }}</text>
          </view>
          <view v-if="lastSyncResult" class="sync-metrics">
            <view class="sync-metric">
              <text class="sync-label">扫描</text>
              <text class="sync-value">{{ lastSyncResult.scannedCount || 0 }}</text>
            </view>
            <view class="sync-metric">
              <text class="sync-label">同步</text>
              <text class="sync-value success">{{ lastSyncResult.syncedCount || 0 }}</text>
            </view>
            <view class="sync-metric">
              <text class="sync-label">禁用</text>
              <text class="sync-value">{{ lastSyncResult.disabledCount || 0 }}</text>
            </view>
            <view class="sync-metric">
              <text class="sync-label">失败</text>
              <text class="sync-value danger">{{ lastSyncResult.failedCount || 0 }}</text>
            </view>
          </view>
          <text class="sync-batch">{{ lastSyncResult ? (lastSyncResult.syncBatchNo || '-') : '点击“同步公告”后展示同步批次和结果。' }}</text>
        </view>
        <view class="embedding-card" :class="{ stale: embeddingDirty, empty: !lastEmbeddingResult }">
          <view class="sync-head">
            <text class="sync-title">向量状态</text>
            <text class="sync-status" :class="{ warning: embeddingDirty }">{{ embeddingDirty ? '待重建' : (lastEmbeddingResult ? '已重建' : '暂无记录') }}</text>
          </view>
          <view v-if="lastEmbeddingResult" class="sync-metrics">
            <view class="sync-metric">
              <text class="sync-label">扫描</text>
              <text class="sync-value">{{ lastEmbeddingResult.scannedCount || 0 }}</text>
            </view>
            <view class="sync-metric">
              <text class="sync-label">生成</text>
              <text class="sync-value success">{{ lastEmbeddingResult.embeddedCount || 0 }}</text>
            </view>
            <view class="sync-metric">
              <text class="sync-label">失败</text>
              <text class="sync-value danger">{{ lastEmbeddingResult.failedCount || 0 }}</text>
            </view>
          </view>
          <text class="sync-batch">{{ getEmbeddingStatusText() }}</text>
        </view>
      </view>

      <view class="filter-panel">
        <input v-model="query.keyword" class="filter-input" placeholder="搜索标题或关键词" />
        <input v-model="query.communityId" class="filter-input small" type="number" placeholder="社区 ID" />
        <picker :range="querySourceTypeOptions" range-key="label" @change="handleQuerySourceTypeChange">
          <view class="picker-box">{{ getQuerySourceTypeLabel() }}</view>
        </picker>
        <picker :range="statusOptions" range-key="label" @change="handleQueryStatusChange">
          <view class="picker-box">{{ query.status || '全部状态' }}</view>
        </picker>
        <button class="search-btn" :loading="loading" @click="loadDocuments">查询</button>
      </view>

      <view class="workspace">
        <view class="list-panel">
          <view class="panel-head">
            <text class="panel-title">知识列表</text>
            <text class="panel-subtitle">共 {{ total }} 条，当前 {{ documents.length }} 条</text>
          </view>
          <view v-if="documents.length" class="document-list">
            <view
              v-for="item in documents"
              :key="item.id || item.sourceId"
              class="document-item"
              :class="{ active: editingId === item.id }"
              @click="startEdit(item)"
            >
              <view class="document-head">
                <text class="document-title">{{ item.title || '未命名知识' }}</text>
                <text class="status-pill" :class="{ disabled: item.status === 'DISABLED' }">{{ getStatusLabel(item.status) }}</text>
              </view>
              <view class="document-meta">
                <text>{{ getSourceTypeLabel(item.sourceType) }}</text>
                <text>社区 {{ item.communityId || '通用' }}</text>
                <text>{{ getVisibilityLabel(item.visibility) }}</text>
                <text>{{ formatTime(item.updateTime || item.createTime) }}</text>
              </view>
              <view v-if="normalizeKeywords(item.keywords).length" class="keyword-row">
                <text v-for="keyword in normalizeKeywords(item.keywords)" :key="keyword" class="keyword-chip">{{ keyword }}</text>
              </view>
              <text class="document-content">{{ item.content || item.summary || '-' }}</text>
            </view>
          </view>
          <view v-else class="empty-state">
            <text>{{ loading ? '正在加载知识...' : '暂无知识记录' }}</text>
          </view>
        </view>

        <view class="edit-panel">
          <view class="panel-head">
            <text class="panel-title">{{ editingId ? '编辑知识' : '新增知识' }}</text>
            <button v-if="editingId && form.status !== 'DISABLED'" class="text-btn danger" @click="handleDisable">禁用</button>
          </view>

          <view class="form-grid">
            <view class="field">
              <text class="field-label">知识类型</text>
              <picker :range="sourceTypeOptions" range-key="label" @change="handleFormSourceTypeChange">
                <view class="picker-box">{{ getSourceTypeLabel(form.sourceType) }}</view>
              </picker>
            </view>
            <view class="field">
              <text class="field-label">可见范围</text>
              <picker :range="visibilityOptions" range-key="label" @change="handleVisibilityChange">
                <view class="picker-box">{{ getVisibilityLabel(form.visibility) }}</view>
              </picker>
            </view>
            <view class="field">
              <text class="field-label">社区 ID</text>
              <input v-model="form.communityId" class="field-input" type="number" placeholder="可选，空为通用" />
            </view>
            <view class="field">
              <text class="field-label">状态</text>
              <picker :range="enabledStatusOptions" range-key="label" @change="handleFormStatusChange">
                <view class="picker-box">{{ getStatusLabel(form.status) }}</view>
              </picker>
            </view>
          </view>

          <view class="field">
            <text class="field-label">标题</text>
            <input v-model="form.title" class="field-input" placeholder="例如：电动车充电管理规定" />
          </view>
          <view class="field">
            <text class="field-label">关键词</text>
            <input v-model="form.keywordsText" class="field-input" placeholder="多个关键词用逗号分隔" />
          </view>
          <view class="field">
            <text class="field-label">内容</text>
            <textarea v-model="form.content" class="content-input" maxlength="5000" placeholder="请输入知识正文" />
          </view>

          <view class="form-actions">
            <button class="ghost-btn" @click="resetForm">重置</button>
            <button class="primary-btn" :loading="saving" @click="saveDocument">保存知识</button>
          </view>

          <view class="ask-box">
            <view class="panel-head compact">
              <text class="panel-title">测试提问</text>
              <text class="panel-subtitle">保存后可立即验证命中效果</text>
            </view>
            <textarea v-model="testQuestion" class="question-input" maxlength="500" placeholder="输入一个居民可能会问的问题" />
            <button class="search-btn ask-btn" :loading="asking" :disabled="!testQuestion.trim()" @click="testAsk">测试问答</button>
            <view v-if="answer" class="answer-card">
              <text class="answer-title">AI 回答</text>
              <text class="answer-text">{{ answer.answer || '-' }}</text>
              <view class="answer-meta">
                <text>{{ answer.provider || '-' }} / {{ answer.model || answer.providerVersion || '-' }}</text>
                <text>置信度 {{ answer.confidence == null ? '-' : answer.confidence + '%' }}</text>
              </view>
              <text v-if="answer.cannotAnswer" class="danger-text">建议转人工</text>
              <view v-if="normalizeCitations(answer.citations).length" class="citation-row">
                <text class="citation-label">引用</text>
                <text v-for="citation in normalizeCitations(answer.citations)" :key="citation" class="citation-chip">{{ citation }}</text>
              </view>
              <view v-if="(answer.sources || []).length" class="source-list">
                <view v-for="source in answer.sources" :key="source.sourceId || source.title" class="source-item">
                  <view class="source-head">
                    <text class="source-title">{{ source.title || source.sourceId || '参考资料' }}</text>
                    <text class="source-score">score {{ formatScore(source.score) }}</text>
                  </view>
                  <view class="retrieval-row">
                    <text class="retrieval-pill" :class="getRetrievalModeClass(source.retrievalMode)">
                      {{ getRetrievalModeLabel(source.retrievalMode) }}
                    </text>
                    <text class="retrieval-score">keyword {{ formatScore(source.keywordScore) }}</text>
                    <text class="retrieval-score">vector {{ formatScore(source.vectorScore) }}</text>
                  </view>
                  <text class="source-excerpt">{{ source.excerpt || '-' }}</text>
                </view>
              </view>
            </view>
          </view>
        </view>
      </view>
    </view>
  </admin-sidebar>
</template>

<script>
import adminSidebar from '@/admin/components/admin-sidebar/admin-sidebar'
import { getAiErrorMessage } from '@/utils/request'
import {
  askCustomerService,
  createKnowledgeDocument,
  disableKnowledgeDocument,
  listKnowledgeDocuments,
  rebuildKnowledgeEmbeddings,
  syncNoticesToKnowledge,
  updateKnowledgeDocument
} from '@/api/ai'

const DEFAULT_FORM = {
  sourceType: 'FAQ',
  sourceId: '',
  communityId: '',
  title: '',
  content: '',
  keywordsText: '',
  status: 'ENABLED',
  visibility: 'ALL',
  effectiveTime: '',
  expireTime: ''
}

export default {
  components: { adminSidebar },
  data() {
    return {
      showSidebar: false,
      loading: false,
      saving: false,
      syncing: false,
      embeddingRebuilding: false,
      asking: false,
      editingId: null,
      total: 0,
      pageNum: 1,
      pageSize: 50,
      documents: [],
      lastSyncResult: null,
      lastEmbeddingResult: null,
      embeddingDirty: false,
      answer: null,
      testQuestion: '',
      query: {
        keyword: '',
        communityId: '',
        sourceType: '',
        status: ''
      },
      form: { ...DEFAULT_FORM },
      sourceTypeOptions: [
        { label: '社区公告', value: 'COMMUNITY_NOTICE' },
        { label: '公告', value: 'NOTICE' },
        { label: 'FAQ', value: 'FAQ' },
        { label: '物业制度', value: 'PROPERTY_POLICY' },
        { label: '报修流程', value: 'REPAIR_PROCESS' },
        { label: '物业流程', value: 'PROPERTY_PROCESS' }
      ],
      querySourceTypeOptions: [
        { label: '全部类型', value: '' },
        { label: '社区公告', value: 'COMMUNITY_NOTICE' },
        { label: '公告', value: 'NOTICE' },
        { label: 'FAQ', value: 'FAQ' },
        { label: '物业制度', value: 'PROPERTY_POLICY' },
        { label: '报修流程', value: 'REPAIR_PROCESS' },
        { label: '物业流程', value: 'PROPERTY_PROCESS' }
      ],
      visibilityOptions: [
        { label: '全部', value: 'ALL' },
        { label: '业主', value: 'RESIDENT' },
        { label: '员工', value: 'STAFF' }
      ],
      statusOptions: [
        { label: '全部状态', value: '' },
        { label: '启用', value: 'ENABLED' },
        { label: '禁用', value: 'DISABLED' }
      ],
      enabledStatusOptions: [
        { label: '启用', value: 'ENABLED' },
        { label: '禁用', value: 'DISABLED' }
      ]
    }
  },
  onLoad() {
    this.applyDefaultCommunity()
    this.loadDocuments()
  },
  computed: {
    overviewStats() {
      const stats = {
        enabled: 0,
        disabled: 0,
        notices: 0,
        faq: 0
      }

      this.documents.forEach(item => {
        if (item.status === 'DISABLED') {
          stats.disabled += 1
        } else {
          stats.enabled += 1
        }

        if (item.sourceType === 'COMMUNITY_NOTICE' || item.sourceType === 'NOTICE') {
          stats.notices += 1
        }
        if (item.sourceType === 'FAQ') {
          stats.faq += 1
        }
      })

      return stats
    },
    overviewCards() {
      return [
        {
          label: '知识总数',
          value: this.total || this.documents.length,
          desc: `当前页 ${this.documents.length} 条`,
          tone: 'primary'
        },
        {
          label: '启用知识',
          value: this.overviewStats.enabled,
          desc: this.overviewStats.enabled > 0 ? '可参与 RAG 检索' : '建议新增或同步知识',
          tone: 'success'
        },
        {
          label: '禁用知识',
          value: this.overviewStats.disabled,
          desc: '不会参与问答检索',
          tone: 'muted'
        },
        {
          label: '公告 / FAQ',
          value: `${this.overviewStats.notices} / ${this.overviewStats.faq}`,
          desc: '社区公告与常见问答',
          tone: 'info'
        }
      ]
    }
  },
  methods: {
    applyDefaultCommunity() {
      const userInfo = uni.getStorageSync('userInfo') || {}
      const role = userInfo.role || ''
      const communityId = userInfo.communityId || userInfo.community_id || ''
      if (role !== 'super_admin' && communityId) {
        this.query.communityId = String(communityId)
        this.form.communityId = String(communityId)
      }
    },
    handleQuerySourceTypeChange(e) {
      const option = this.querySourceTypeOptions[Number(e.detail.value)]
      this.query.sourceType = option ? option.value : ''
    },
    handleQueryStatusChange(e) {
      const option = this.statusOptions[Number(e.detail.value)]
      this.query.status = option ? option.value : ''
    },
    handleFormSourceTypeChange(e) {
      const option = this.sourceTypeOptions[Number(e.detail.value)]
      this.form.sourceType = option ? option.value : 'FAQ'
    },
    handleVisibilityChange(e) {
      const option = this.visibilityOptions[Number(e.detail.value)]
      this.form.visibility = option ? option.value : 'ALL'
    },
    handleFormStatusChange(e) {
      const option = this.enabledStatusOptions[Number(e.detail.value)]
      this.form.status = option ? option.value : 'ENABLED'
    },
    async loadDocuments() {
      this.loading = true
      try {
        const data = await listKnowledgeDocuments({
          keyword: this.query.keyword || undefined,
          communityId: this.query.communityId ? Number(this.query.communityId) : undefined,
          sourceType: this.query.sourceType || undefined,
          status: this.query.status || undefined,
          pageNum: this.pageNum,
          pageSize: this.pageSize
        })
        const page = this.normalizePageResponse(data)
        this.documents = page.records
        this.total = page.total
        this.pageNum = page.pageNum
        this.pageSize = page.pageSize
      } catch (error) {
        uni.showToast({ title: getAiErrorMessage(error), icon: 'none' })
      } finally {
        this.loading = false
      }
    },
    startCreate() {
      this.editingId = null
      this.resetForm()
    },
    startEdit(item) {
      this.editingId = item.id
      this.form = {
        ...DEFAULT_FORM,
        ...item,
        communityId: item.communityId == null ? '' : String(item.communityId),
        keywordsText: Array.isArray(item.keywords) ? item.keywords.join(',') : (item.keywords || '')
      }
    },
    resetForm() {
      this.form = { ...DEFAULT_FORM }
      this.applyDefaultCommunity()
      this.answer = null
    },
    normalizePageResponse(data) {
      const body = data && data.data ? data.data : data
      const records = Array.isArray(body)
        ? body
        : (Array.isArray(body && body.records)
          ? body.records
          : (Array.isArray(body && body.list) ? body.list : []))
      return {
        records,
        total: Number((body && body.total) || records.length || 0),
        pageNum: Number((body && body.pageNum) || this.pageNum || 1),
        pageSize: Number((body && body.pageSize) || this.pageSize || 50)
      }
    },
    normalizeKeywords(value) {
      if (!value) return []
      if (Array.isArray(value)) return value.map(item => String(item).trim()).filter(Boolean)
      return String(value)
        .split(/[,，;；\s]+/)
        .map(item => item.trim())
        .filter(Boolean)
    },
    getSourceTypeLabel(value) {
      const option = this.sourceTypeOptions.find(item => item.value === value)
      return option ? option.label : (value || '-')
    },
    getQuerySourceTypeLabel() {
      const option = this.querySourceTypeOptions.find(item => item.value === this.query.sourceType)
      return option ? option.label : '全部类型'
    },
    getVisibilityLabel(value) {
      const option = this.visibilityOptions.find(item => item.value === value)
      return option ? option.label : (value || '全部')
    },
    getStatusLabel(value) {
      const option = this.enabledStatusOptions.find(item => item.value === value)
      return option ? option.label : (value || '-')
    },
    buildPayload() {
      return {
        sourceType: this.form.sourceType || 'FAQ',
        sourceId: this.form.sourceId || undefined,
        communityId: this.form.communityId ? Number(this.form.communityId) : undefined,
        title: this.form.title,
        content: this.form.content,
        keywords: this.normalizeKeywords(this.form.keywordsText),
        status: this.form.status || 'ENABLED',
        visibility: this.form.visibility || 'ALL',
        effectiveTime: this.form.effectiveTime || undefined,
        expireTime: this.form.expireTime || undefined
      }
    },
    async saveDocument() {
      if (!this.form.title || !this.form.content) {
        uni.showToast({ title: '请填写标题和内容', icon: 'none' })
        return
      }

      this.saving = true
      try {
        const payload = this.buildPayload()
        const result = this.editingId
          ? await updateKnowledgeDocument(this.editingId, payload)
          : await createKnowledgeDocument(payload)
        if (result && result.id) {
          this.editingId = result.id
          if (!this.form.sourceId && result.sourceId) {
            this.form.sourceId = result.sourceId
          }
          if (result.status) {
            this.form.status = result.status
          }
        }
        this.markEmbeddingDirty('保存成功，知识内容已变更。')
        this.loadDocuments()
      } catch (error) {
        uni.showToast({ title: getAiErrorMessage(error), icon: 'none' })
      } finally {
        this.saving = false
      }
    },
    async handleDisable() {
      if (!this.editingId) return
      uni.showModal({
        title: '确认禁用',
        content: '禁用后该知识不会再参与问答检索，确定继续吗？',
        success: async (res) => {
          if (!res.confirm) return
          try {
            await disableKnowledgeDocument(this.editingId)
            this.markEmbeddingDirty('已禁用，知识状态已变更。')
            this.form.status = 'DISABLED'
            this.loadDocuments()
          } catch (error) {
            uni.showToast({ title: getAiErrorMessage(error), icon: 'none' })
          }
        }
      })
    },
    async handleSyncNotices() {
      this.syncing = true
      try {
        const result = await syncNoticesToKnowledge()
        this.lastSyncResult = result || null
        const synced = result && result.syncedCount != null ? result.syncedCount : '-'
        const disabled = result && result.disabledCount != null ? result.disabledCount : '-'
        const failed = result && result.failedCount != null ? result.failedCount : '-'
        uni.showModal({
          title: '公告同步完成',
          content: `同步 ${synced} 条，禁用 ${disabled} 条，失败 ${failed} 条。\n\n公告知识已变更，是否现在重建向量？`,
          confirmText: '重建向量',
          cancelText: '稍后处理',
          success: (res) => {
            if (res.confirm) {
              this.handleRebuildEmbeddings()
            } else {
              this.embeddingDirty = true
            }
          }
        })
        this.loadDocuments()
      } catch (error) {
        uni.showToast({ title: getAiErrorMessage(error), icon: 'none' })
      } finally {
        this.syncing = false
      }
    },
    async handleRebuildEmbeddings() {
      this.embeddingRebuilding = true
      try {
        const result = await rebuildKnowledgeEmbeddings()
        this.lastEmbeddingResult = result || null
        this.embeddingDirty = false
        const scanned = result && result.scannedCount != null ? result.scannedCount : '-'
        const embedded = result && result.embeddedCount != null ? result.embeddedCount : '-'
        const failed = result && result.failedCount != null ? result.failedCount : '-'
        const provider = result && result.provider ? result.provider : '-'
        const model = result && result.model ? result.model : '-'
        uni.showModal({
          title: '向量重建完成',
          content: `Provider: ${provider}\nModel: ${model}\n扫描 ${scanned} 条，生成 ${embedded} 条，失败 ${failed} 条。`,
          showCancel: false
        })
      } catch (error) {
        uni.showToast({ title: getAiErrorMessage(error), icon: 'none' })
      } finally {
        this.embeddingRebuilding = false
      }
    },
    async testAsk() {
      const question = this.testQuestion.trim()
      if (!question) return
      this.asking = true
      this.answer = null
      try {
        this.answer = await askCustomerService({
          communityId: this.form.communityId
            ? Number(this.form.communityId)
            : (this.query.communityId ? Number(this.query.communityId) : undefined),
          question,
          topK: 3
        })
      } catch (error) {
        uni.showToast({ title: getAiErrorMessage(error), icon: 'none' })
      } finally {
        this.asking = false
      }
    },
    formatTime(value) {
      if (!value) return '-'
      return String(value).replace('T', ' ').slice(0, 19)
    },
    markEmbeddingDirty(message) {
      this.embeddingDirty = true
      uni.showModal({
        title: '需要重建向量',
        content: `${message}\n\n新知识要参与向量检索，需要重建 Embedding。是否现在重建？`,
        confirmText: '重建向量',
        cancelText: '稍后处理',
        success: (res) => {
          if (res.confirm) {
            this.handleRebuildEmbeddings()
          }
        }
      })
    },
    getEmbeddingStatusText() {
      if (this.embeddingDirty) return '知识库已发生变更，建议重建向量后再测试 RAG。'
      if (!this.lastEmbeddingResult) return '点击“重建向量”后展示 Provider、模型和生成结果。'
      const provider = this.lastEmbeddingResult.provider || '-'
      const model = this.lastEmbeddingResult.model || '-'
      const dimension = this.lastEmbeddingResult.dimension || '-'
      return `${provider} / ${model} / ${dimension}维`
    },
    normalizeCitations(value) {
      return Array.isArray(value) ? value.map(item => String(item).trim()).filter(Boolean) : []
    },
    formatScore(value) {
      if (value === null || value === undefined || value === '') return '-'
      const number = Number(value)
      if (!Number.isFinite(number)) return '-'
      return Number.isInteger(number) ? String(number) : number.toFixed(1)
    },
    getRetrievalModeLabel(mode) {
      const normalized = String(mode || '').toUpperCase()
      const labels = {
        HYBRID: 'HYBRID 混合',
        VECTOR: 'VECTOR 向量',
        KEYWORD: 'KEYWORD 关键词'
      }
      return labels[normalized] || (normalized || 'UNKNOWN')
    },
    getRetrievalModeClass(mode) {
      const normalized = String(mode || '').toLowerCase()
      return {
        hybrid: normalized === 'hybrid',
        vector: normalized === 'vector',
        keyword: normalized === 'keyword'
      }
    }
  }
}
</script>

<style scoped>
.knowledge-page {
  --ai-primary: #2563eb;
  --ai-line: #e3ebf5;
  --ai-muted: #7e8fa2;
  --ai-text: #24384e;
  color: var(--ai-text);
}

.toolbar-panel,
.filter-panel,
.list-panel,
.edit-panel,
.answer-card {
  background: #ffffff;
  border: 1rpx solid var(--ai-line);
  border-radius: 18rpx;
  box-shadow: 0 12rpx 28rpx rgba(23, 49, 78, 0.06);
}

.toolbar-panel {
  display: flex;
  justify-content: space-between;
  gap: 24rpx;
  padding: 26rpx 30rpx;
  margin-bottom: 18rpx;
}

.page-title,
.panel-title {
  display: block;
  font-weight: 700;
}

.page-title {
  font-size: 36rpx;
}

.page-subtitle,
.panel-subtitle {
  display: block;
  margin-top: 8rpx;
  color: var(--ai-muted);
  font-size: 22rpx;
}

.toolbar-actions,
.form-actions {
  display: flex;
  gap: 12rpx;
  align-items: center;
}

.overview-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr)) minmax(320rpx, 1.2fr) minmax(320rpx, 1.2fr);
  gap: 14rpx;
  margin-bottom: 18rpx;
}

.overview-card,
.sync-card,
.embedding-card {
  min-height: 132rpx;
  padding: 20rpx;
  border: 1rpx solid var(--ai-line);
  border-radius: 16rpx;
  background: #ffffff;
  box-shadow: 0 10rpx 24rpx rgba(23, 49, 78, 0.05);
}

.overview-card {
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  border-left: 6rpx solid #93c5fd;
}

.overview-card.success {
  border-left-color: #22c55e;
}

.overview-card.muted {
  border-left-color: #94a3b8;
}

.overview-card.info {
  border-left-color: #14b8a6;
}

.overview-label,
.sync-label {
  color: var(--ai-muted);
  font-size: 21rpx;
}

.overview-value {
  color: #0f172a;
  font-size: 38rpx;
  font-weight: 800;
  line-height: 1.1;
}

.overview-desc,
.sync-batch {
  color: #64748b;
  font-size: 21rpx;
  line-height: 1.5;
}

.sync-card,
.embedding-card {
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 12rpx;
}

.sync-card.empty,
.embedding-card.empty {
  background: #fbfdff;
}

.embedding-card.stale {
  border-color: #fed7aa;
  background: #fffaf3;
}

.sync-head,
.sync-metrics {
  display: flex;
  justify-content: space-between;
  gap: 12rpx;
}

.sync-title {
  font-size: 26rpx;
  font-weight: 700;
}

.sync-status {
  color: var(--ai-primary);
  font-size: 21rpx;
}

.sync-status.warning {
  color: #b97708;
}

.sync-metric {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4rpx;
}

.sync-value {
  color: #0f172a;
  font-size: 28rpx;
  font-weight: 800;
}

.sync-value.success {
  color: #16a34a;
}

.sync-value.danger {
  color: #dc2626;
}

.filter-panel {
  display: grid;
  grid-template-columns: minmax(260rpx, 1fr) 160rpx 180rpx 180rpx 140rpx;
  gap: 12rpx;
  padding: 18rpx;
  margin-bottom: 18rpx;
}

.filter-input,
.field-input,
.picker-box,
.content-input,
.question-input {
  box-sizing: border-box;
  border: 1rpx solid #dce6f2;
  border-radius: 12rpx;
  background: #fbfdff;
  color: var(--ai-text);
  font-size: 24rpx;
}

.filter-input,
.field-input,
.picker-box {
  height: 64rpx;
  padding: 0 18rpx;
  line-height: 64rpx;
}

.workspace {
  display: grid;
  grid-template-columns: minmax(420rpx, 0.9fr) minmax(520rpx, 1.1fr);
  gap: 18rpx;
}

.list-panel,
.edit-panel {
  padding: 22rpx;
}

.panel-head {
  display: flex;
  justify-content: space-between;
  gap: 16rpx;
  align-items: center;
  margin-bottom: 18rpx;
}

.panel-head.compact {
  margin-bottom: 10rpx;
}

.document-list {
  display: flex;
  flex-direction: column;
  gap: 12rpx;
}

.document-item {
  padding: 18rpx;
  border: 1rpx solid #e5edf7;
  border-radius: 14rpx;
  background: #fbfdff;
}

.document-item.active {
  border-color: var(--ai-primary);
  background: #f2f7ff;
}

.document-head,
.document-meta {
  display: flex;
  justify-content: space-between;
  gap: 12rpx;
}

.document-title {
  flex: 1;
  font-size: 27rpx;
  font-weight: 700;
}

.status-pill {
  padding: 4rpx 12rpx;
  border-radius: 999rpx;
  background: #dcfce7;
  color: #166534;
  font-size: 20rpx;
}

.status-pill.disabled {
  background: #f1f5f9;
  color: #64748b;
}

.document-meta {
  margin-top: 10rpx;
  color: var(--ai-muted);
  font-size: 21rpx;
}

.keyword-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8rpx;
  margin-top: 12rpx;
}

.keyword-chip {
  padding: 4rpx 10rpx;
  border-radius: 999rpx;
  background: #eef5ff;
  color: #235fb8;
  font-size: 20rpx;
}

.document-content {
  display: block;
  margin-top: 12rpx;
  color: #4d6075;
  font-size: 23rpx;
  line-height: 1.6;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14rpx;
}

.field {
  margin-bottom: 16rpx;
}

.field-label {
  display: block;
  margin-bottom: 8rpx;
  color: var(--ai-muted);
  font-size: 22rpx;
}

.content-input {
  width: 100%;
  min-height: 220rpx;
  padding: 16rpx 18rpx;
  line-height: 1.6;
}

.primary-btn,
.ghost-btn,
.search-btn,
.text-btn {
  margin: 0;
  height: 64rpx;
  line-height: 64rpx;
  border-radius: 12rpx;
  font-size: 24rpx;
}

.primary-btn,
.search-btn {
  background: var(--ai-primary);
  color: #ffffff;
}

.ghost-btn {
  border: 1rpx solid #dce6f2;
  background: #f8fbff;
  color: var(--ai-primary);
}

.text-btn {
  background: transparent;
  color: var(--ai-primary);
}

.text-btn.danger,
.danger-text {
  color: #dc2626;
}

.ask-box {
  margin-top: 24rpx;
  padding-top: 20rpx;
  border-top: 1rpx solid #eef2f7;
}

.question-input {
  width: 100%;
  min-height: 120rpx;
  padding: 16rpx 18rpx;
}

.ask-btn {
  margin-top: 12rpx;
  width: 180rpx;
}

.answer-card {
  margin-top: 16rpx;
  padding: 18rpx;
}

.answer-title,
.source-title {
  display: block;
  font-weight: 700;
}

.answer-text,
.source-excerpt {
  display: block;
  margin-top: 8rpx;
  color: #4d6075;
  font-size: 24rpx;
  line-height: 1.6;
}

.answer-meta {
  display: flex;
  gap: 16rpx;
  flex-wrap: wrap;
  margin-top: 10rpx;
  color: var(--ai-muted);
  font-size: 21rpx;
}

.citation-row,
.retrieval-row,
.source-head {
  display: flex;
  flex-wrap: wrap;
  gap: 10rpx;
  align-items: center;
}

.citation-row {
  margin-top: 12rpx;
}

.citation-label,
.citation-chip,
.retrieval-pill,
.retrieval-score,
.source-score {
  font-size: 20rpx;
}

.citation-label,
.retrieval-score,
.source-score {
  color: var(--ai-muted);
}

.citation-chip {
  padding: 4rpx 10rpx;
  border-radius: 999rpx;
  background: #eef5ff;
  color: #235fb8;
}

.retrieval-row {
  margin-top: 8rpx;
}

.retrieval-pill {
  padding: 4rpx 10rpx;
  border-radius: 999rpx;
  background: #f1f5f9;
  color: #475569;
  font-weight: 700;
}

.retrieval-pill.hybrid {
  background: #ecfdf3;
  color: #16834a;
}

.retrieval-pill.vector {
  background: #eef5ff;
  color: #235fb8;
}

.retrieval-pill.keyword {
  background: #fff7ea;
  color: #b97708;
}

.source-list {
  margin-top: 16rpx;
}

.source-item {
  padding: 14rpx 0;
  border-top: 1rpx solid #eef2f7;
}

.empty-state {
  padding: 70rpx 20rpx;
  text-align: center;
  color: var(--ai-muted);
}

@media (max-width: 1360rpx) {
  .toolbar-panel,
  .workspace {
    grid-template-columns: 1fr;
    flex-direction: column;
  }

  .overview-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .filter-panel {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
