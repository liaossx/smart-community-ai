<template>
  <admin-sidebar
    :showSidebar="showSidebar"
    @update:showSidebar="showSidebar = $event"
    pageTitle="瀹㈡湇娴嬭瘯鍙?
    currentPage="/admin/pages/admin/ai-customer-service"
    pageBreadcrumb="绠＄悊鍚庡彴 / 瀹㈡湇娴嬭瘯鍙?
    :showPageBanner="false"
  >
    <view class="ai-page">
      <view class="top-panel">
        <view class="title-group">
          <text class="page-title">瀹㈡湇 RAG 娴嬭瘯鍙?/text>
          <text class="page-subtitle">渚涚鐞嗗憳楠岃瘉鐭ヨ瘑搴撳懡涓€佸紩鐢ㄦ潵婧愬拰鏃犳硶鍥炵瓟鍦烘櫙锛涘眳姘戞寮忓叆鍙ｅ湪涓氫富绔?AI 瀹㈡湇銆?/text>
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
                <text class="message-role">{{ message.role === 'user' ? '灞呮皯鎻愰棶' : 'AI 鍥炵瓟' }}</text>
                <text class="message-text">{{ message.content }}</text>
                <view v-if="message.meta" class="answer-meta">
                  <text class="meta-pill" :class="getConfidenceClass(message.meta.confidence)">
                    {{ getConfidenceLabel(message.meta) }}
                  </text>
                  <text v-if="message.meta.cannotAnswer" class="meta-pill danger">寤鸿杞汉宸?/text>
                  <text class="meta-text">{{ message.meta.provider || '-' }} / {{ message.meta.model || '-' }}</text>
                </view>
                <view v-if="message.actions && message.actions.length" class="follow-actions">
                  <text v-for="action in message.actions" :key="action" class="follow-action">{{ action }}</text>
                </view>
                <view v-if="message.citations && message.citations.length" class="citation-row">
                  <text class="citation-label">寮曠敤</text>
                  <text v-for="citation in message.citations" :key="citation" class="citation-chip">{{ citation }}</text>
                </view>
              </view>
            </view>
          </scroll-view>

          <view class="ask-form">
            <view class="form-row">
              <view class="field compact">
                <text class="field-label">绀惧尯 ID</text>
                <input v-model="communityId" class="field-input" type="number" placeholder="鍙€? />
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
              placeholder="杈撳叆灞呮皯闂锛屼緥濡傦細灏忓尯鐢靛姩杞﹀湪鍝噷鍏呯數锛?
            />
            <view class="form-actions">
              <button class="action-btn ghost" @click="clearChat">娓呯┖</button>
              <button class="action-btn primary" :loading="asking" :disabled="!question.trim()" @click="askQuestion">鍙戦€佹彁闂?/button>
            </view>
          </view>
        </view>

        <view class="source-panel">
          <view class="panel-header">
            <text class="panel-title">鍙傝€冭祫鏂?/text>
            <text class="panel-subtitle">{{ latestSources.length }} 鏉?/text>
          </view>
          <view v-if="latestCitations.length" class="citation-row source-citations">
            <text class="citation-label">鏈寮曠敤</text>
            <text v-for="citation in latestCitations" :key="citation" class="citation-chip">{{ citation }}</text>
          </view>
          <view v-if="latestSources.length" class="source-list">
            <view v-for="source in latestSources" :key="source.sourceId || source.title" class="source-item">
              <view class="source-head">
                <text class="source-title">{{ source.title || source.sourceId || '鏈懡鍚嶆潵婧? }}</text>
                <text class="source-score">score {{ formatScore(source.score) }}</text>
              </view>
              <view class="retrieval-row">
                <text class="retrieval-pill" :class="getRetrievalModeClass(source.retrievalMode)">
                  {{ getRetrievalModeLabel(source.retrievalMode) }}
                </text>
                <text class="retrieval-score">keyword {{ formatScore(source.keywordScore) }}</text>
                <text class="retrieval-score">vector {{ formatScore(source.vectorScore) }}</text>
              </view>
              <text class="source-type">{{ source.sourceType || source.sourceId || '-' }}</text>
              <text class="source-excerpt">{{ source.excerpt || '-' }}</text>
            </view>
          </view>
          <view v-else class="empty-state">
            <text>鍙戦€侀棶棰樺悗锛岃繖閲屼細灞曠ず RAG 鍛戒腑鐨勫叕鍛娿€佸埗搴︽垨 FAQ銆?/text>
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
          content: '璇疯緭鍏ュ眳姘戦棶棰橈紝鎴戜細鍩轰簬绀惧尯鐭ヨ瘑搴撳洖绛旓紝骞跺睍绀哄紩鐢ㄦ潵婧愩€?,
          meta: { confidence: 0, provider: 'RAG', model: '-' }
        }
      ],
      latestSources: [],
      latestCitations: [],
      quickQuestions: [
        '灏忓尯鐢靛姩杞﹀湪鍝噷鍏呯數锛?,
        '鍘ㄦ埧婕忔按鎬庝箞鎶ヤ慨锛?,
        '鐗╀笟璐规€庝箞缂寸撼锛?
      ],

      // ===== 鎵撳瓧鏈烘晥鏋?=====
      typingMessage: null,    // 褰撳墠姝ｅ湪鎵撳瓧鐨勬秷鎭璞?      typingTimer: null,      // setInterval 寮曠敤
      typingSpeed: 35,        // 姣忓瓧闂撮殧(姣)锛岃秺灏忔墦瀛楄秺蹇?      typingFullText: '',     // 瀹屾暣鐨勫洖绛旀枃鏈?      typingIndex: 0,         // 褰撳墠鎵撳埌绗嚑涓瓧
    }
  },
  computed: {
    aiServiceBaseUrl() {
      return getAiBaseUrl()
    }
  },
  methods: {
    async askQuestion() {
      const text = this.question.trim()
      if (!text || this.asking) return

      this.messages.push({ role: 'user', content: text })
      this.saveConversation()
      this.question = ''
      this.asking = true
      this.bumpScroll()

      try {
        const data = await askCustomerService({
          communityId: this.communityId ? Number(this.communityId) : undefined,
          question: text,
          topK: 3
        })

        // ===== 鎵撳瓧鏈烘晥鏋滐細鍏堝垱寤虹┖娑堟伅锛岀劧鍚庨€愬瓧鏄剧ず =====
        const fullText = data.answer || '鏆傛椂娌℃湁鎵惧埌鏄庣‘绛旀锛岃鑱旂郴鐗╀笟瀹㈡湇纭銆?
        const typingMsg = {
          role: 'assistant',
          content: '',
          cannotAnswer: Boolean(data.cannotAnswer),
          sources: Array.isArray(data.sources) ? data.sources.slice(0, 3) : [],
          actions: Array.isArray(data.followUpActions) ? data.followUpActions : []
        }
        this.messages.push(typingMsg)
        this.bumpScroll()

        this.typingMessage = typingMsg
        this.typingFullText = fullText
        this.typingIndex = 0

        this.typingTimer = setInterval(() => {
          if (this.typingIndex < this.typingFullText.length) {
            this.typingMessage.content += this.typingFullText[this.typingIndex]
            this.typingIndex++
            if (this.typingIndex % 3 === 0) {
              this.bumpScroll()
            }
          } else {
            clearInterval(this.typingTimer)
            this.typingTimer = null
            this.typingMessage = null
            this.typingFullText = ''
            this.typingIndex = 0
            this.asking = false
            this.bumpScroll()
            this.saveConversation()
          }
        }, this.typingSpeed)

      } catch (error) {
        console.error('涓氫富绔?AI 瀹㈡湇闂瓟澶辫触:', error)
        this.messages.push({
          role: 'assistant',
          content: getAiErrorMessage(error),
          cannotAnswer: true
        })
      } finally {
        if (!this.typingTimer) {
          this.asking = false
          this.saveConversation()
          this.bumpScroll()
        }
      }
    },
    clearChat() {
      this.messages = []
      this.latestSources = []
      this.latestCitations = []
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
        HYBRID: 'HYBRID 娣峰悎',
        VECTOR: 'VECTOR 鍚戦噺',
        KEYWORD: 'KEYWORD 鍏抽敭璇?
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
    },
    getConfidenceLabel(meta) {
      const confidence = Number(meta && meta.confidence)
      if (meta && meta.cannotAnswer) return '鏃犳硶鍥炵瓟'
      if (!Number.isFinite(confidence)) return '寰呯‘璁?
      if (confidence >= 85) return '楂樺彲淇?
      if (confidence >= 65) return '寤鸿浜哄伐纭'
      return '浣庡彲淇★紝浠呬緵鍙傝€?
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
.citation-row,
.retrieval-row,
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

.citation-row {
  margin-top: 12rpx;
  align-items: center;
}

.citation-label,
.citation-chip {
  font-size: 20rpx;
}

.citation-label {
  color: var(--ai-muted);
}

.citation-chip {
  padding: 4rpx 10rpx;
  border-radius: 999rpx;
  background: #eef5ff;
  color: #235fb8;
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

.source-citations {
  margin-bottom: 8rpx;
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
.retrieval-score,
.empty-state {
  font-size: 21rpx;
  color: var(--ai-muted);
}

.retrieval-row {
  margin-top: 10rpx;
  align-items: center;
}

.retrieval-pill {
  padding: 4rpx 10rpx;
  border-radius: 999rpx;
  background: #f1f5f9;
  color: #475569;
  font-size: 20rpx;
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
