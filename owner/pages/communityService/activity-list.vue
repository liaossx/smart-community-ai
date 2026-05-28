<template>
  <view class="owner-portal">
    <!-- 左侧导航栏 -->
    <owner-sidebar current-page="/owner/pages/communityService/activity-list" />

<!-- 右侧主内容区 -->
    <view class="main-area">
      <!-- 顶部栏 -->
      <view class="top-bar">
        <view class="breadcrumb">
          <text class="breadcrumb-item">首页</text>
          <text class="breadcrumb-separator">/</text>
          <text class="breadcrumb-item active">社区活动</text>
        </view>
      </view>

      <!-- 内容区域 -->
      <view class="content-area">
        <!-- 页面标题 -->
        <view class="page-header">
          <view class="header-left">
            <text class="page-title">社区活动</text>
            <text class="page-subtitle">参与社区活动，增进邻里感情</text>
          </view>
          <view class="header-right">
            <text class="activity-count">共 {{ activities.length }} 项活动</text>
          </view>
        </view>

        <!-- 活动列表 -->
        <view class="activity-list">
          <view
            v-for="item in activities"
            :key="item.id"
            class="activity-card"
          >
            <view class="activity-cover">
              <image :src="item.cover" mode="aspectFill" class="cover-img"></image>
              <view class="status-overlay">
                <view class="status-tag" :class="'status-' + item.status">
                  {{ getStatusText(item.status) }}
                </view>
              </view>
            </view>

            <view class="activity-content">
              <text class="activity-title">{{ item.title }}</text>

              <view class="activity-info">
                <view class="info-item">
                  <text class="info-icon">📅</text>
                  <text class="info-text">{{ item.time }}</text>
                </view>
                <view class="info-item">
                  <text class="info-icon">📍</text>
                  <text class="info-text">{{ item.location }}</text>
                </view>
                <view class="info-item">
                  <text class="info-icon">👥</text>
                  <text class="info-text">报名：{{ item.signupCount }}/{{ item.maxCount || '不限' }}</text>
                </view>
              </view>

              <view class="activity-footer">
                <button
                  class="join-btn"
                  :class="{ 'disabled': item.status !== 'ONLINE' && item.status !== 'PUBLISHED' }"
                  :disabled="item.status !== 'ONLINE' && item.status !== 'PUBLISHED'"
                  @click="handleJoin(item)"
                >
                  {{ getBtnText(item.status) }}
                </button>
              </view>
            </view>
          </view>

          <view v-if="activities.length === 0" class="empty-state">
            <text class="empty-icon">🎉</text>
            <text class="empty-text">暂无社区活动</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import request from '@/utils/request'
import ownerSidebar from '@/components/owner-sidebar/owner-sidebar'

export default {
  components: { ownerSidebar },
  data() {
    return {
      userInfo: null,
      activities: []
    }
  },

  onShow() {
    this.loadUser()
    this.loadData()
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
      if (!url) return
      const tabbarPages = [
        'owner/pages/index/index',
        'owner/pages/parking/index',
        'owner/pages/topic/index',
        'owner/pages/mine/index'
      ]
      const isTabbar = tabbarPages.some(page => url.includes(page))
      if (isTabbar) {
        uni.switchTab({ url })
      } else {
        uni.navigateTo({ url })
      }
    },

    async loadData() {
      try {
        const res = await request('/api/activity/list', { status: 'PUBLISHED' }, 'GET')
        const list = res.records || res || []

        this.activities = list.map(item => ({
          id: item.id,
          title: item.title,
          time: this.formatTime(item.startTime),
          location: item.location,
          status: item.status,
          signupCount: item.signupCount || 0,
          maxCount: item.maxCount,
          cover: item.cover || '/static/default-cover.png'
        }))
      } catch (e) {
        console.error('获取活动列表失败', e)
        uni.showToast({ title: '加载失败', icon: 'none' })
      }
    },

    getStatusText(status) {
      const map = {
        'PUBLISHED': '报名中',
        'ONLINE': '进行中',
        'ENDED': '已结束'
      }
      return map[status] || status
    },

    getBtnText(status) {
      if (status === 'ENDED') return '活动已结束'
      if (status === 'ONLINE') return '立即报名'
      if (status === 'PUBLISHED') return '立即报名'
      return '查看详情'
    },

    formatTime(time) {
      if (!time) return ''
      return time.replace('T', ' ')
    },

    handleJoin(item) {
      if (item.status === 'ENDED') return

      uni.showModal({
        title: '确认报名',
        content: `确认报名参加 ${item.title} 吗？`,
        success: async (res) => {
          if (res.confirm) {
            try {
              uni.showLoading({ title: '报名中...' })
              const userInfo = uni.getStorageSync('userInfo')

              const targetUrl = `/api/activity/join?activityId=${item.id}&userId=${userInfo.id || userInfo.userId}`
              await request(targetUrl, {}, 'POST')

              uni.hideLoading()
              uni.showToast({ title: '报名成功', icon: 'success' })
              this.loadData()
            } catch (e) {
              uni.hideLoading()
              const msg = e.message || ''
              if (msg.includes('已报名')) {
                uni.showToast({ title: '您已报名，无需重复操作', icon: 'none' })
              } else {
                uni.showToast({ title: msg || '报名失败', icon: 'none' })
              }
            }
          }
        }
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
}

.breadcrumb-item.active {
  color: #374151;
  font-weight: 500;
}

.breadcrumb-separator {
  font-size: 14px;
  color: #d1d5db;
}

.content-area {
  flex: 1;
  overflow-y: auto;
  padding: 32px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 32px;
}

.header-left {
  display: flex;
  flex-direction: column;
}

.page-title {
  font-size: 32px;
  color: #1f2937;
  font-weight: 700;
  margin-bottom: 8px;
  letter-spacing: 0.3px;
}

.page-subtitle {
  font-size: 14px;
  color: #6b7280;
  font-weight: 500;
}

.header-right {
  display: flex;
  align-items: center;
}

.activity-count {
  font-size: 13px;
  color: #6b7280;
  background: #f1f5f9;
  padding: 8px 16px;
  border-radius: 20px;
  font-weight: 600;
  letter-spacing: 0.2px;
}

.activity-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
}

.activity-card {
  background: #ffffff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  border: 1px solid #e5e7eb;
  transition: all 0.3s ease;
  display: flex;
  flex-direction: column;
}

.activity-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.12);
  border-color: #cbd5e1;
}

.activity-cover {
  position: relative;
  width: 100%;
  height: 180px;
  overflow: hidden;
  background: #f1f5f9;
}

.cover-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.status-overlay {
  position: absolute;
  top: 12px;
  right: 12px;
}

.status-tag {
  font-size: 11px;
  padding: 6px 12px;
  border-radius: 6px;
  font-weight: 600;
  display: inline-block;
  letter-spacing: 0.2px;
}

.status-PUBLISHED {
  background: rgba(59, 130, 246, 0.15);
  color: #1e40af;
}

.status-ONLINE {
  background: rgba(16, 185, 129, 0.15);
  color: #065f46;
}

.status-ENDED {
  background: rgba(107, 114, 128, 0.15);
  color: #374151;
}

.activity-content {
  padding: 18px;
  display: flex;
  flex-direction: column;
  flex: 1;
}

.activity-title {
  font-size: 16px;
  color: #1f2937;
  font-weight: 600;
  margin-bottom: 12px;
  line-height: 1.4;
  letter-spacing: 0.2px;
}

.activity-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
  flex: 1;
}

.info-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 12px;
  color: #6b7280;
  font-weight: 500;
}

.info-icon {
  font-size: 14px;
}

.info-text {
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.activity-footer {
  display: flex;
  gap: 12px;
  padding-top: 12px;
  border-top: 1px solid #f1f5f9;
}

.join-btn {
  flex: 1;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #ffffff;
  border: none;
  border-radius: 8px;
  padding: 10px 16px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
  letter-spacing: 0.2px;
}

.join-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.join-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 4px rgba(102, 126, 234, 0.2);
}

.join-btn.disabled {
  background: #cbd5e1;
  cursor: not-allowed;
  box-shadow: none;
}

.join-btn.disabled:hover {
  transform: none;
}

.empty-state {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 0;
}

.empty-icon {
  font-size: 80px;
  margin-bottom: 20px;
  opacity: 0.8;
}

.empty-text {
  font-size: 15px;
  color: #9ca3af;
  font-weight: 500;
}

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
