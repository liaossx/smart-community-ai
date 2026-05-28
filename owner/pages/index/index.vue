<template>
  <view class="owner-portal">
    <!-- 左侧导航栏 -->
    <owner-sidebar current-page="/owner/pages/index/index" :unread-count="unreadCount" />

<!-- 右侧主内容区 -->
    <view class="main-area">
      <!-- 顶部栏 -->
      <view class="top-bar">
        <view class="breadcrumb">
          <text class="breadcrumb-item">首页</text>
        </view>
        <view class="top-actions">
          <view class="search-box">
            <text class="search-icon">🔍</text>
            <input class="search-input" placeholder="搜索社区服务..." />
          </view>
          <view class="notification-btn" @tap="gotoNoticeList">
            <text class="notification-icon">🔔</text>
            <view class="notification-badge" v-if="unreadCount > 0">{{ unreadCount > 99 ? '99+' : unreadCount }}</view>
          </view>
        </view>
      </view>

      <!-- 内容区域 -->
      <view class="content-area">
        <!-- 欢迎卡片 -->
        <view class="welcome-card">
          <view class="welcome-content">
            <text class="welcome-greeting">您好，{{ userInfo?.username || '访客' }} 👋</text>
            <text class="welcome-message">欢迎回到智慧社区，今天是美好的一天</text>
          </view>
          <view class="welcome-decoration">
            <text class="decoration-text">{{ currentTime }}</text>
          </view>
        </view>

        <!-- 快捷服务 -->
        <view class="section">
          <view class="section-header">
            <text class="section-title">快捷服务</text>
            <text class="section-subtitle">常用功能快速入口</text>
          </view>
          <view class="service-grid">
            <view
              v-for="entry in shortcuts"
              :key="entry.id"
              class="service-card"
              @tap="jump(entry.path)"
            >
              <view class="service-icon" :style="{ background: entry.color }">
                <text class="service-emoji">{{ entry.icon }}</text>
              </view>
              <view class="service-info">
                <text class="service-title">{{ entry.title }}</text>
                <text class="service-desc">{{ entry.desc }}</text>
              </view>
              <text class="service-arrow">→</text>
            </view>
          </view>
        </view>

        <!-- 社区公告 -->
        <view class="section">
          <view class="section-header">
            <text class="section-title">社区公告</text>
            <view class="section-action" @tap="gotoNoticeList">
              <text class="action-link">查看全部</text>
              <text class="action-arrow">→</text>
            </view>
          </view>
          <view class="notice-container">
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
            </view>

            <view v-if="notices.length === 0" class="empty-state">
              <text class="empty-icon">📭</text>
              <text class="empty-text">暂无公告</text>
            </view>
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
      notices: [],
      unreadCount: 0,
      currentTime: '',
      shortcuts: [
        {
          id: 1,
          title: "在线报修",
          desc: "2小时快速响应",
          icon: "🔧",
          path: "/owner/pages/repair/repair",
          color: "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
        },
        {
          id: 2,
          title: "费用缴纳",
          desc: "在线支付更便捷",
          icon: "💰",
          path: "/owner/pages/communityService/pay-fee",
          color: "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)"
        },
        {
          id: 3,
          title: "访客登记",
          desc: "提前登记通行凭证",
          icon: "👤",
          path: "/owner/pages/communityService/visitor-apply",
          color: "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)"
        },
        {
          id: 4,
          title: "投诉建议",
          desc: "反馈问题我们倾听",
          icon: "📝",
          path: "/owner/pages/communityService/complaint",
          color: "linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)"
        },
        {
          id: 5,
          title: "社区活动",
          desc: "精彩活动报名参与",
          icon: "🎉",
          path: "/owner/pages/communityService/activity-list",
          color: "linear-gradient(135deg, #fa709a 0%, #fee140 100%)"
        },
        {
          id: 6,
          title: "AI 客服",
          desc: "公告制度智能问答",
          icon: "🤖",
          path: "/owner/pages/customerService/ai-chat",
          color: "linear-gradient(135deg, #2563eb 0%, #36c2ff 100%)"
        },
        {
          id: 7,
          title: "停车管理",
          desc: "车位信息一目了然",
          icon: "🚗",
          path: "/owner/pages/parking/index",
          color: "linear-gradient(135deg, #30cfd0 0%, #330867 100%)"
        }
      ]
    }
  },

  onShow() {
    uni.hideTabBar()
    this.loadUser()
    this.loadNotices()
    this.loadUnreadCount()
    this.updateTime()
    this.timer = setInterval(() => {
      this.updateTime()
    }, 1000)
  },

  onHide() {
    if (this.timer) {
      clearInterval(this.timer)
    }
  },

  methods: {
    updateTime() {
      const now = new Date()
      const hours = String(now.getHours()).padStart(2, '0')
      const minutes = String(now.getMinutes()).padStart(2, '0')
      const days = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
      const day = days[now.getDay()]
      this.currentTime = `${hours}:${minutes} ${day}`
    },

    async loadUnreadCount() {
      const user = uni.getStorageSync("userInfo")
      if (!user?.id) return

      try {
        const res = await request({
          url: "/api/notice/unread-count",
          method: "GET",
          params: { userId: user.id }
        })
        if (res.code === 200) {
          this.unreadCount = (typeof res.data === 'number' ? res.data : res) || 0
        } else if (typeof res === 'number') {
           this.unreadCount = res
        }
      } catch (err) {
        // 静默失败
      }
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

    gotoNoticeList() {
      uni.navigateTo({
        url: "/owner/pages/notice/list"
      })
    },

    loadUser() {
      const u = uni.getStorageSync("userInfo")
      if (u && u.userId && !u.id) {
        u.id = u.userId
      }
      this.userInfo = u
    },

   async loadNotices() {
     const user = uni.getStorageSync("userInfo")

     if (!user?.id) return

     try {
       const res = await request({
         url: "/api/notice/list",
         method: "GET",
         params: {
           userId: user.id,
           pageNum: 1,
           pageSize: 5
         }
       })

       const records = Array.isArray(res) ? res : (res.records || [])
       const readCacheRaw = uni.getStorageSync('noticeReadIds')
       const readCacheSet = new Set((Array.isArray(readCacheRaw) ? readCacheRaw : []).map(v => String(v)))

       this.notices = records.slice(0, 4).map(n => ({
         id: n.id,
         title: n.title,
         content: n.content || '',
         publishTime: n.publishTime,
         readFlag: readCacheSet.has(String(n.id))
           ? 1
           : ((n.readFlag !== undefined && n.readFlag !== null) ? Number(n.readFlag) :
              (n.read_flag !== undefined && n.read_flag !== null ? Number(n.read_flag) : 0)),
         time: this.formatTime(n.publishTime),
         tag: this.getTag(n.targetType)
       }))

     } catch (err) {
       console.error("公告加载失败", err)
       if (err.code === 403 || (err.msg && err.msg.includes('权限'))) {
          this.notices = []
       }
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
         console.error('标记已读失败', err)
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
      if (str.includes(" ") && !str.includes("T")) {
        str = str.replace(" ", "T")
      }
      const date = new Date(str)
      if (isNaN(date.getTime())) return ""
      return `${date.getMonth() + 1}-${date.getDate()} ${date.getHours()}:${String(date.getMinutes()).padStart(2, "0")}`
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
  position: relative;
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

.nav-badge {
  min-width: 20px;
  height: 20px;
  padding: 0 6px;
  background: #ef4444;
  color: #ffffff;
  font-size: 11px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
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
}

.breadcrumb-item {
  font-size: 16px;
  color: #374151;
  font-weight: 500;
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

.notification-btn {
  position: relative;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: #f3f4f6;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
}

.notification-btn:hover {
  background: #e5e7eb;
}

.notification-icon {
  font-size: 20px;
}

.notification-badge {
  position: absolute;
  top: -4px;
  right: -4px;
  min-width: 20px;
  height: 20px;
  padding: 0 6px;
  background: #ef4444;
  color: #ffffff;
  font-size: 11px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  border: 2px solid #ffffff;
}

/* 内容区域 */
.content-area {
  flex: 1;
  overflow-y: auto;
  padding: 32px;
}

.welcome-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 20px;
  padding: 40px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32px;
  box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
}

.welcome-content {
  display: flex;
  flex-direction: column;
}

.welcome-greeting {
  font-size: 32px;
  color: #ffffff;
  font-weight: 700;
  margin-bottom: 12px;
}

.welcome-message {
  font-size: 16px;
  color: rgba(255, 255, 255, 0.9);
}

.welcome-decoration {
  font-size: 48px;
  color: rgba(255, 255, 255, 0.3);
}

.decoration-text {
  font-size: 24px;
  color: rgba(255, 255, 255, 0.8);
  font-weight: 600;
}

/* 区块 */
.section {
  margin-bottom: 32px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-title {
  font-size: 24px;
  color: #111827;
  font-weight: 700;
}

.section-subtitle {
  font-size: 14px;
  color: #6b7280;
  margin-left: 12px;
}

.section-action {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  color: #3b82f6;
  transition: all 0.3s;
}

.section-action:hover {
  color: #2563eb;
}

.action-link {
  font-size: 14px;
  font-weight: 500;
}

.action-arrow {
  font-size: 16px;
}

/* 快捷服务 */
.service-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.service-card {
  background: #ffffff;
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  transition: all 0.3s;
  border: 1px solid #e5e7eb;
}

.service-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
  border-color: transparent;
}

.service-icon {
  width: 64px;
  height: 64px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.service-emoji {
  font-size: 32px;
}

.service-info {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.service-title {
  font-size: 16px;
  color: #111827;
  font-weight: 600;
  margin-bottom: 4px;
}

.service-desc {
  font-size: 13px;
  color: #6b7280;
}

.service-arrow {
  font-size: 20px;
  color: #d1d5db;
  transition: all 0.3s;
}

.service-card:hover .service-arrow {
  color: #3b82f6;
  transform: translateX(4px);
}

/* 公告容器 */
.notice-container {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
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
  font-size: 16px;
  color: #111827;
  font-weight: 600;
  margin-bottom: 8px;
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
}

.empty-state {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 0;
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 16px;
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
