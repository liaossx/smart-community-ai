export const API_BASE_URL = 'http://localhost:80'

export function getApiBaseUrl() {
  const customBaseUrl = uni.getStorageSync('apiBaseUrl')
  return String(customBaseUrl || API_BASE_URL).replace(/\/+$/, '')
}

export function getAiBaseUrl() {
  const customAiBaseUrl = uni.getStorageSync('aiServiceBaseUrl')
  const customApiBaseUrl = uni.getStorageSync('apiBaseUrl')
  return String(customAiBaseUrl || customApiBaseUrl || API_BASE_URL).replace(/\/+$/, '')
}
