<template>
  <admin-sidebar
    :showSidebar="showSidebar"
    @update:showSidebar="showSidebar = $event"
    pageTitle="客服测试台"
    currentPage="/admin/pages/admin/ai-customer-service"
    pageBreadcrumb="管理后台 / 客服测试台"
    :showPageBanner="false"
  >
    <view class="ai-page">
      <view class="top-panel">
        <view class="title-group">
          <text class="page-title">客服 RAG 测试台</text>
          <text class="page-subtitle">供管理员验证知识库命中、引用来源和无法回答场景；居民正式入口在业主端 AI 客服。</text>
        </view>
        <view class="service-chip">
          <text>ai-service</text>
          <text>{{ aiServiceBaseUrl }}</text>
        </view>
      </view>

      <view class="workspace">
        <view class="chat-panel">
          <scroll-view class="message-list" scroll-y>
            <view v-for="(message, index) in messages" :key="index" class="message-row" :class="message.role">
              <view class="message-bubble">
                <text class="message-role">{{ message.role === 'user' ? '居民提问' : 'AI 回答' }}</text>
                <text class="message-text">{{ message.content }}</text>
                <view v-if="message.meta" class="answer-meta">
                  <text class="meta-pill" :class="getConfidenceClass(message.meta.confidence)">
                    {{ getConfidenceLabel(message.meta) }}
                  </text>
                  <text v-if="message.meta.cannotAnswer" class="meta-pill danger">建议转人工</text>
                  <text class="meta-text">{{ message.meta.provider || '-' }} / {{ message.meta.model || '-' }}</text>
                </view>
                <view v-if="message.actions && message.actions.length" class="follow-actions">
                  <text v-for="action in message.actions" :key="action" class="follow-action">{{ action }}</text>
                </view>
              </view>
            </view>
          </scroll-view>

          <view class="ask-form">
            <view class="form-row">
              <view class="field compact">
                <text class="field-label">社区 ID</text>
                <input v-model="communityId" class="field-input" type="number" placeholder="可选" />
              </view>
              <view class="field compact">
                <text class="field-label">TopK</text>
                <input v-model="topK" class="field-input" type="number" placeholder="3" />
              </view>
            </view>
            <textarea
              v-model="question"
              class="question-input"
              maxlength="500"
              placeholder="输入居民问题，例如：小区电动车在哪里充电？"
            />
            <view class="form-actions">
              <button class="action-btn ghost" @click="clearChat">清空</button>
              <button class="action-btn primary" :loading="asking" :disabled="!question.trim()" @click="askQuestion">发送提问</button>
            </view>
          </view>
        </view>

        <view class="source-panel">
          <view class="panel-header">
            <text class="panel-title">参考资料</text>
            <text class="panel-subtitle">{{ latestSources.length }} 条</text>
          </view>
          <view v-if="latestSources.length" class="source-list">
            <view v-for="source in latestSources" :key="source.sourceId || source.title" class="source-item">
              <view class="source-head">
                <text class="source-title">{{ source.title || source.sourceId || '未命名来源' }}</text>
                <text class="source-score">score {{ source.score || '-' }}</text>
              </view>
              <text class="source-type">{{ source.sourceType || source.sourceId || '-' }}</text>
              <text class="source-excerpt">{{ source.excerpt || '-' }}</text>
            </view>
          </view>
          <view v-else class="empty-state">
            <text>发送问题后，这里会展示 RAG 命中的公告、制度或 FAQ。</text>
          </view>
        </view>
      </view>
    </view>
  </admin-sidebar>
</template>

<script>
import { askCustomerService } from '@/api/ai'
import { getAiErrorMessage } from '@/utils/request'
import { getAiBaseUrl } from '@/config/env'
import adminSidebar from '@/admin/components/admin-sidebar/admin-sidebar'

export default {
  components: { adminSidebar },
  data() {
    return {
      showSidebar: false,
      communityId: '',
      topK: 3,
      question: '',
      asking: false,
      messages: [
        {
          role: 'assistant',
          content: '请输入居民问题，我会基于社区知识库回答，并展示引用来源。',
          meta: { confidence: 0, provider: 'RAG', model: '-' }
        }
      ],
      latestSources: []
    }
  },
  computed: {
    aiServiceBaseUrl() {
      return getAiBaseUrl()
    }
  },
  methods: {
    async askQuestion() {
      const question = this.question.trim()
      if (!question || this.asking) return

      this.messages.push({ role: 'user', content: question })
      this.question = ''
      this.asking = true

      try {
        const data = await askCustomerService({
          communityId: this.communityId ? Number(this.communityId) : undefined,
          question,
          topK: Number(this.topK) || 3
        })

        this.latestSources = Array.isArray(data.sources) ? data.sources : []
        this.messages.push({
          role: 'assistant',
          content: data.answer || '暂未返回答案。',
          actions: Array.isArray(data.followUpActions) ? data.followUpActions : [],
          meta: data
        })
      } catch (error) {
        console.error('AI 客服问答失败:', error)
        this.messages.push({
          role: 'assistant',
          content: getAiErrorMessage(error),
          meta: { cannotAnswer: true, confidence: 0, provider: 'LOCAL_FALLBACK', model: '-' }
        })
      } finally {
        this.asking = false
      }
    },
    clearChat() {
      this.messages = []
      this.latestSources = []
    },
    getConfidenceLabel(meta) {
      const confidence = Number(meta && meta.confidence)
      if (meta && meta.cannotAnswer) return '无法回答'
      if (!Number.isFinite(confidence)) return '待确认'
      if (confidence >= 85) return '高可信'
      if (confidence >= 65) return '建议人工确认'
      return '低可信，仅供参考'
    },
    getConfidenceClass(confidence) {
      const value = Number(confidence)
      return {
        good: value >= 85,
        warn: value >= 65 && value < 85,
        danger: value < 65
      }
    }
  }
}
</script>

<style scoped>
.ai-page {
  --ai-primary: #2563eb;
  --ai-line: #e3ebf5;
  --ai-text: #24384e;
  --ai-muted: #7e8fa2;
  min-height: 100%;
  color: var(--ai-text);
}

.top-panel,
.chat-panel,
.source-panel {
  background: #ffffff;
  border: 1rpx solid var(--ai-line);
  border-radius: 18rpx;
  box-shadow: 0 12rpx 28rpx rgba(23, 49, 78, 0.06);
}

.top-panel {
  display: flex;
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
  color: var(--ai-muted);
}

.service-chip {
  min-width: 240rpx;
  padding: 14rpx 18rpx;
  border-radius: 14rpx;
  background: #f5f8fc;
  display: flex;
  flex-direction: column;
  gap: 6rpx;
  font-size: 21rpx;
  color: var(--ai-muted);
}

.workspace {
  display: grid;
  grid-template-columns: minmax(0, 1.45fr) minmax(320rpx, 0.55fr);
  gap: 20rpx;
}

.chat-panel {
  min-height: 720rpx;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.message-list {
  flex: 1;
  min-height: 0;
  max-height: 560rpx;
  padding: 24rpx;
  box-sizing: border-box;
}

.message-row {
  display: flex;
  margin-bottom: 18rpx;
}

.message-row.user {
  justify-content: flex-end;
}

.message-bubble {
  max-width: 78%;
  padding: 18rpx 20rpx;
  border-radius: 16rpx;
  background: #f5f8fc;
  border: 1rpx solid #e4ecf4;
}

.message-row.user .message-bubble {
  background: #edf5ff;
  border-color: #cfe0fb;
}

.message-role {
  display: block;
  margin-bottom: 8rpx;
  font-size: 20rpx;
  color: var(--ai-muted);
}

.message-text {
  display: block;
  font-size: 25rpx;
  line-height: 1.55;
  white-space: pre-wrap;
}

.answer-meta,
.follow-actions,
.form-row,
.form-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 10rpx;
}

.answer-meta {
  margin-top: 14rpx;
  align-items: center;
}

.meta-pill {
  padding: 5rpx 12rpx;
  border-radius: 999rpx;
  background: #fff7ea;
  color: #b97708;
  font-size: 20rpx;
  font-weight: 700;
}

.meta-pill.good {
  background: #edf9f1;
  color: #2d8c59;
}

.meta-pill.danger {
  background: #fff1f3;
  color: #c44859;
}

.meta-text {
  font-size: 20rpx;
  color: var(--ai-muted);
}

.follow-actions {
  margin-top: 12rpx;
  flex-direction: column;
}

.follow-action {
  font-size: 22rpx;
  color: #52687f;
}

.ask-form {
  padding: 20rpx 24rpx 24rpx;
  border-top: 1rpx solid var(--ai-line);
}

.field {
  min-width: 0;
}

.field.compact {
  width: 180rpx;
}

.field-label {
  display: block;
  margin-bottom: 8rpx;
  font-size: 20rpx;
  color: var(--ai-muted);
}

.field-input,
.question-input {
  width: 100%;
  border: 1rpx solid #dce6f2;
  border-radius: 12rpx;
  background: #fbfdff;
  box-sizing: border-box;
  font-size: 24rpx;
  color: var(--ai-text);
}

.field-input {
  height: 64rpx;
  padding: 0 18rpx;
}

.question-input {
  min-height: 132rpx;
  margin-top: 14rpx;
  padding: 18rpx;
}

.form-actions {
  justify-content: flex-end;
  margin-top: 14rpx;
}

.action-btn {
  margin: 0;
  height: 64rpx;
  line-height: 64rpx;
  padding: 0 24rpx;
  border-radius: 12rpx;
  border: none;
  font-size: 24rpx;
}

.action-btn.primary {
  background: var(--ai-primary);
  color: #ffffff;
}

.action-btn.ghost {
  background: #f5f8fc;
  color: var(--ai-text);
  border: 1rpx solid #dce6f2;
}

.source-panel {
  padding: 24rpx;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16rpx;
}

.panel-title {
  font-size: 28rpx;
  font-weight: 700;
}

.panel-subtitle {
  font-size: 22rpx;
  color: var(--ai-muted);
}

.source-item {
  padding: 16rpx 0;
  border-bottom: 1rpx solid var(--ai-line);
}

.source-item:last-child {
  border-bottom: none;
}

.source-head {
  display: flex;
  justify-content: space-between;
  gap: 12rpx;
}

.source-title {
  font-size: 24rpx;
  font-weight: 700;
}

.source-score,
.source-type,
.source-excerpt,
.empty-state {
  font-size: 21rpx;
  color: var(--ai-muted);
}

.source-type,
.source-excerpt {
  display: block;
  margin-top: 8rpx;
}

.source-excerpt {
  line-height: 1.5;
}

.empty-state {
  line-height: 1.55;
}

@media (max-width: 1360rpx) {
  .top-panel,
  .workspace {
    grid-template-columns: 1fr;
    flex-direction: column;
  }

  .message-bubble {
    max-width: 92%;
  }
}
</style>
