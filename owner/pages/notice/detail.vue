<template>
  <view class="owner-portal">
    <!-- 左侧导航栏 -->
    <owner-sidebar current-page="/owner/pages/notice/list" />

<!-- 右侧主内容区 -->
    <view class="main-area">
      <!-- 顶部栏 -->
      <view class="top-bar">
        <view class="breadcrumb">
          <text class="breadcrumb-item" @tap="jump('/owner/pages/index/index')">首页</text>
          <text class="breadcrumb-separator">/</text>
          <text class="breadcrumb-item" @tap="goBack">社区公告</text>
          <text class="breadcrumb-separator">/</text>
          <text class="breadcrumb-item active">公告详情</text>
        </view>
        <view class="top-actions">
          <view class="back-btn" @tap="goBack">
            <text class="back-icon">←</text>
            <text class="back-text">返回列表</text>
          </view>
        </view>
      </view>

      <!-- 内容区域 -->
      <view class="content-area" v-if="notice">
        <!-- 公告详情卡片 -->
        <view class="detail-card">
          <view class="detail-header">
            <view class="header-top">
              <view class="notice-tag" :class="'tag-' + notice.tag">{{ notice.tag }}</view>
              <text class="notice-time">{{ notice.publishTime }}</text>
            </view>
            <text class="notice-title">{{ notice.title }}</text>
          </view>

          <view class="detail-content">
            <text class="content-text">{{ notice.content }}</text>
          </view>

          <!-- 缴费快捷入口 -->
          <view class="action-area" v-if="isFeeNotice">
            <view class="action-card">
              <view class="action-icon">💰</view>
              <view class="action-info">
                <text class="action-title">需要缴费？</text>
                <text class="action-desc">点击按钮快速前往缴费页面</text>
              </view>
              <view class="action-btn" @tap="gotoPay">
                <text class="btn-text">立即缴费</text>
                <text class="btn-arrow">→</text>
              </view>
            </view>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import ownerSidebar from '@/components/owner-sidebar/owner-sidebar'
export default {
  components: { ownerSidebar },
  data() {
    return {
      userInfo: null,
      notice: null
    }
  },

  computed: {
    isFeeNotice() {
      if (!this.notice) return false
      const title = this.notice.title || ''
      const content = this.notice.content || ''
      return title.includes('缴费') || title.includes('催缴') || content.includes('物业费')
    }
  },

  onLoad(options) {
    this.loadUser()
    if (options.notice) {
      try {
        this.notice = JSON.parse(decodeURIComponent(options.notice))
      } catch (e) {
        console.error("解析公告失败", e)
      }
    }
  },

  methods: {
    loadUser() {
      const u = uni.getStorageSync("userInfo")
      if (u && u.userId && !u.id) {
        u.id = u.userId
      }
      this.userInfo = u
    },

    jump(url) {
      if (url) uni.navigateTo({ url })
    },

    goBack() {
      uni.navigateBack()
    },

    gotoPay() {
      uni.navigateTo({
        url: '/owner/pages/communityService/pay-fee'
      })
    },

    logout() {
      uni.showModal({
        title: '确认退出',
        content: '确定要退出登录吗？',
        success: (res) => {
          if (res.confirm) {
            uni.removeStorageSync("userInfo")
            uni.removeStorageSync("token")
            this.userInfo = null
            uni.redirectTo({ url: "/owner/pages/login/login" })
          }
        }
      })
    }
  }
}
</script>

<style scoped>
.owner-portal {
  display: flex;
  width: 100vw;
  height: 100vh;
  background: #f5f7fa;
  overflow: hidden;
}

/* 左侧导航栏 */
.sidebar {
  width: 280px;
  height: 100vh;
  background: linear-gradient(180deg, #1e3a8a 0%, #1e40af 100%);
  display: flex;
  flex-direction: column;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.1);
}

.sidebar-header {
  padding: 32px 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.logo-section {
  display: flex;
  align-items: center;
  gap: 16px;
}

.logo-icon {
  font-size: 48px;
}

.logo-text {
  display: flex;
  flex-direction: column;
}

.logo-title {
  font-size: 24px;
  font-weight: 700;
  color: #ffffff;
  line-height: 1.2;
}

.logo-subtitle {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.7);
  margin-top: 4px;
}

.user-card {
  padding: 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  border-bottom: 1px solid rgba(255, 255, 255, 0.1);
}

.user-avatar-large {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16px;
  border: 3px solid rgba(255, 255, 255, 0.2);
}

.avatar-text {
  font-size: 32px;
  color: #ffffff;
  font-weight: 700;
}

.user-name-large {
  font-size: 18px;
  color: #ffffff;
  font-weight: 600;
  margin-bottom: 8px;
}

.user-role-tag {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.8);
  background: rgba(255, 255, 255, 0.15);
  padding: 4px 16px;
  border-radius: 12px;
}

.nav-menu {
  flex: 1;
  padding: 16px 12px;
  overflow-y: auto;
}

.nav-item {
  display: flex;
  align-items: center;
  padding: 14px 16px;
  margin-bottom: 8px;
  border-radius: 12px;
  color: rgba(255, 255, 255, 0.8);
  cursor: pointer;
  transition: all 0.3s;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffffff;
}

.nav-item.active {
  background: rgba(255, 255, 255, 0.15);
  color: #ffffff;
  font-weight: 600;
}

.nav-icon {
  font-size: 20px;
  margin-right: 12px;
}

.nav-text {
  flex: 1;
  font-size: 15px;
}

.sidebar-footer {
  padding: 16px 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
}

.logout-btn {
  display: flex;
  align-items: center;
  padding: 14px 16px;
  border-radius: 12px;
  color: rgba(255, 255, 255, 0.8);
  cursor: pointer;
  transition: all 0.3s;
}

.logout-btn:hover {
  background: rgba(255, 255, 255, 0.1);
  color: #ffffff;
}

.logout-icon {
  font-size: 20px;
  margin-right: 12px;
}

.logout-text {
  font-size: 15px;
}

/* 右侧主内容区 */
.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.top-bar {
  height: 72px;
  background: #ffffff;
  border-bottom: 1px solid #e5e7eb;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 32px;
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
}

.breadcrumb-item {
  font-size: 14px;
  color: #9ca3af;
  cursor: pointer;
}

.breadcrumb-item:hover {
  color: #3b82f6;
}

.breadcrumb-item.active {
  color: #374151;
  font-weight: 500;
}

.breadcrumb-separator {
  font-size: 14px;
  color: #d1d5db;
}

.top-actions {
  display: flex;
  align-items: center;
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: #f3f4f6;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.back-btn:hover {
  background: #e5e7eb;
}

.back-icon {
  font-size: 18px;
  color: #374151;
}

.back-text {
  font-size: 14px;
  color: #374151;
  font-weight: 500;
}

/* 内容区域 */
.content-area {
  flex: 1;
  overflow-y: auto;
  padding: 32px;
}

.detail-card {
  max-width: 900px;
  margin: 0 auto;
  background: #ffffff;
  border-radius: 20px;
  padding: 48px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.detail-header {
  border-bottom: 2px solid #f3f4f6;
  padding-bottom: 32px;
  margin-bottom: 32px;
}

.header-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.notice-tag {
  font-size: 13px;
  padding: 6px 16px;
  border-radius: 16px;
  font-weight: 600;
}

.tag-通知 {
  color: #3b82f6;
  background: rgba(59, 130, 246, 0.1);
}

.tag-小区 {
  color: #10b981;
  background: rgba(16, 185, 129, 0.1);
}

.tag-楼栋 {
  color: #f59e0b;
  background: rgba(245, 158, 11, 0.1);
}

.tag-提醒 {
  color: #ef4444;
  background: rgba(239, 68, 68, 0.1);
}

.tag-公告 {
  color: #8b5cf6;
  background: rgba(139, 92, 246, 0.1);
}

.notice-time {
  font-size: 14px;
  color: #9ca3af;
}

.notice-title {
  font-size: 32px;
  color: #111827;
  font-weight: 700;
  line-height: 1.4;
}

.detail-content {
  margin-bottom: 32px;
}

.content-text {
  font-size: 16px;
  color: #374151;
  line-height: 1.8;
  white-space: pre-wrap;
  display: block;
}

.action-area {
  margin-top: 48px;
  padding-top: 32px;
  border-top: 2px solid #f3f4f6;
}

.action-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 20px;
}

.action-icon {
  width: 64px;
  height: 64px;
  background: rgba(255, 255, 255, 0.2);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
}

.action-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.action-title {
  font-size: 18px;
  color: #ffffff;
  font-weight: 600;
}

.action-desc {
  font-size: 14px;
  color: rgba(255, 255, 255, 0.8);
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: #ffffff;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.action-btn:hover {
  transform: translateX(4px);
}

.btn-text {
  font-size: 15px;
  color: #667eea;
  font-weight: 600;
}

.btn-arrow {
  font-size: 18px;
  color: #667eea;
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: #9ca3af;
}
</style>
