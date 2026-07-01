import request, { aiRequest } from '@/utils/request'
import { getAiBaseUrl } from '@/config/env'

function aiUrl(path) {
  return `${getAiBaseUrl()}${path}`
}

export function generateOperationsReport(params) {
  return aiRequest({
    url: aiUrl('/api/ai/operations/weekly-report/from-db'),
    method: 'GET',
    params
  })
}

export function generateOperationsInsights(params) {
  return aiRequest({
    url: aiUrl('/api/ai/operations/insights/from-db'),
    method: 'GET',
    params
  })
}

export function askCustomerService(data) {
  return aiRequest({
    url: aiUrl('/api/ai/community/customer-service/ask'),
    method: 'POST',
    data: {
      communityId: data.communityId,
      question: data.question,
      topK: data.topK || 3
    }
  })
}

export function listKnowledgeDocuments(params) {
  return aiRequest({
    url: aiUrl('/api/ai/knowledge/documents'),
    method: 'GET',
    params
  })
}

export function createKnowledgeDocument(data) {
  return aiRequest({
    url: aiUrl('/api/ai/knowledge/documents'),
    method: 'POST',
    data
  })
}

export function updateKnowledgeDocument(id, data) {
  return aiRequest({
    url: aiUrl(`/api/ai/knowledge/documents/${id}`),
    method: 'PUT',
    data
  })
}

export function disableKnowledgeDocument(id) {
  return aiRequest({
    url: aiUrl(`/api/ai/knowledge/documents/${id}/disable`),
    method: 'POST'
  })
}

export function syncNoticesToKnowledge() {
  return aiRequest({
    url: aiUrl('/api/ai/knowledge/sync/notices'),
    method: 'POST'
  })
}

export function rebuildKnowledgeEmbeddings() {
  return aiRequest({
    url: aiUrl('/api/ai/knowledge/embeddings/rebuild'),
    method: 'POST'
  })
}

export function listAiCallLogs(params) {
  return aiRequest({
    url: aiUrl('/api/ai/observability/call-logs'),
    method: 'GET',
    params
  })
}

export function analyzeRepairByAi(repairId) {
  return request({
    url: `/api/workorder/ai/repair/${repairId}/analyze`,
    method: 'POST',
    timeout: 60000
  })
}

export function getLatestRepairAiAnalysis(repairId) {
  return request({
    url: `/api/workorder/ai/repair/${repairId}/latest`,
    method: 'GET',
    suppressErrorToast: true
  })
}

export function getRepairAiAnalysisHistory(repairId) {
  return request({
    url: `/api/workorder/ai/repair/${repairId}/history`,
    method: 'GET',
    suppressErrorToast: true
  })
}
