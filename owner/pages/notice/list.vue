<template>
  <view class="owner-portal">
    <!-- 左侧导航栏 -->
    <owner-sidebar current-page="/owner/pages/notice/list" :unread-count="unreadCount" />

<!-- 右侧主内容区 -->
    <view class="main-area">
      <!-- 顶部栏 -->
      <view class="top-bar">
        <view class="breadcrumb">
          <text class="breadcrumb-item">首页</text>
          <text class="breadcrumb-separator">/</text>
          <text class="breadcrumb-item active">社区公告</text>
        </view>
        <view class="top-actions">
          <view class="search-box">
            <text class="search-icon">🔍</text>
            <input class="search-input" placeholder="搜索公告..." />
          </view>
        </view>
      </view>

      <!-- 内容区域 -->
      <view class="content-area">
        <!-- 页面标题 -->
        <view class="page-header">
          <view class="header-left">
            <text class="page-title">社区公告</text>
            <text class="page-subtitle">查看社区最新通知和公告信息</text>
          </view>
          <view class="header-right">
            <text class="notice-count">共 {{ notices.length }} 条公告</text>
          </view>
        </view>

        <!-- 公告列表 -->
        <view class="notice-list">
          <view
            v-for="item in notices"
            :key="item.id"
            class="notice-card"
            @tap="openNoticeDetail(item)"
          >
            <view class="notice-header">
              <view class="notice-tag-wrapper">
                <view class="notice-tag" :class="'tag-' + item.tag">{{ item.tag }}</view>
                <view class="notice-unread-dot" v-if="item.readFlag === 0"></view>
              </view>
              <text class="notice-time">{{ item.time }}</text>
            </view>
            <text class="notice-title" :class="{ 'notice-unread': item.readFlag === 0 }">
              {{ item.title }}
            </text>
            <text class="notice-preview">{{ item.content }}</text>
            <view class="notice-footer">
              <text class="read-more">查看详情 →</text>
            </view>
          </view>

          <view v-if="notices.length === 0" class="empty-state">
            <text class="empty-icon">📭</text>
            <text class="empty-text">暂无公告</text>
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
      notices: []
    }
  },

  onShow() {
    this.loadUser()
    this.loadNotices()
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

    async loadNotices() {
      const user = uni.getStorageSync("userInfo")
      if (!user?.id) return

      try {
        const params = {
          userId: user.id,
          pageNum: 1,
          pageSize: 100
        }
        const data = await request({
          url: "/api/notice/list",
          method: "GET",
          params
        })

        const records = Array.isArray(data && data.records) ? data.records : []
        const readCacheRaw = uni.getStorageSync('noticeReadIds')
        const readCacheSet = new Set((Array.isArray(readCacheRaw) ? readCacheRaw : []).map(v => String(v)))

        this.notices = records.map(item => {
          const id = item?.id
          const readFlag = readCacheSet.has(String(id))
            ? 1
            : Number(item?.readFlag ?? item?.read_flag ?? 0)
          return {
            id,
            title: item.title,
            content: item.content || '',
            publishTime: item.publishTime,
            readFlag,
            time: this.formatTime(item.publishTime),
            tag: this.getTag(item.targetType)
          }
        })

      } catch (err) {
        console.error("加载全部公告失败", err)
      }
    },

    async openNoticeDetail(item) {
      if (item.readFlag === 0) {
        try {
          const user = uni.getStorageSync('userInfo')
          const userId = user?.id || user?.userId
          await request({
            url: `/api/notice/${item.id}/read`,
            method: 'POST',
            params: userId ? { userId } : {}
          })
          const raw = uni.getStorageSync('noticeReadIds')
          const arr = Array.isArray(raw) ? raw.map(v => String(v)) : []
          const sid = String(item.id)
          if (!arr.includes(sid)) {
            arr.push(sid)
            uni.setStorageSync('noticeReadIds', arr)
          }
          item.readFlag = 1
          this.notices = [...this.notices]
        } catch (err) {
          console.error("标记已读失败", err)
        }
      }

      uni.navigateTo({
        url: `/owner/pages/notice/detail?notice=${encodeURIComponent(
          JSON.stringify(item)
        )}`
      })
    },

    formatTime(str) {
      if (!str) return ""
      const date = new Date(str.replace(" ", "T"))
      if (isNaN(date.getTime())) return ""
      return `${date.getMonth() + 1}-${date.getDate()} ${date.getHours()}:${String(
        date.getMinutes()
      ).padStart(2, "0")}`
    },

    getTag(type) {
      switch (type) {
        case "ALL": return "通知"
        case "COMMUNITY": return "小区"
        case "BUILDING": return "楼栋"
        case "USER": return "提醒"
        default: return "公告"
      }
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
  gap: 16px;
}

.search-box {
  display: flex;
  align-items: center;
  background: #f3f4f6;
  border-radius: 24px;
  padding: 0 20px;
  height: 44px;
  width: 320px;
}

.search-icon {
  font-size: 18px;
  margin-right: 12px;
}

.search-input {
  flex: 1;
  border: none;
  background: transparent;
  font-size: 14px;
  color: #374151;
}

/* 内容区域 */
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
  color: #111827;
  font-weight: 700;
  margin-bottom: 8px;
}

.page-subtitle {
  font-size: 14px;
  color: #6b7280;
}

.header-right {
  display: flex;
  align-items: center;
}

.notice-count {
  font-size: 14px;
  color: #6b7280;
  background: #f3f4f6;
  padding: 8px 16px;
  border-radius: 20px;
}

/* 公告列表 */
.notice-list {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
}

.notice-card {
  background: #ffffff;
  border-radius: 16px;
  padding: 24px;
  cursor: pointer;
  transition: all 0.3s;
  border: 1px solid #e5e7eb;
  display: flex;
  flex-direction: column;
}

.notice-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
  border-color: transparent;
}

.notice-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.notice-tag-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
}

.notice-tag {
  font-size: 12px;
  padding: 4px 12px;
  border-radius: 12px;
  font-weight: 500;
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

.notice-unread-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #ef4444;
}

.notice-time {
  font-size: 13px;
  color: #9ca3af;
}

.notice-title {
  font-size: 18px;
  color: #111827;
  font-weight: 600;
  margin-bottom: 12px;
  line-height: 1.5;
}

.notice-unread {
  color: #ef4444;
}

.notice-preview {
  font-size: 14px;
  color: #6b7280;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-bottom: 16px;
  flex: 1;
}

.notice-footer {
  display: flex;
  justify-content: flex-end;
  padding-top: 12px;
  border-top: 1px solid #f3f4f6;
}

.read-more {
  font-size: 14px;
  color: #3b82f6;
  font-weight: 500;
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
}

.empty-text {
  font-size: 16px;
  color: #9ca3af;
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
