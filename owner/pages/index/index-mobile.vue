<template>
  <view class="page">
    <!-- 顶部导航栏 -->
    <view class="top-navbar">
      <view class="nav-left">
        <view class="brand-info">
          <text class="brand-name">智慧社区</text>
          <text class="brand-subtitle">业主服务平台</text>
        </view>
      </view>

      <view class="nav-right">
        <!-- 消息提醒 -->
        <view class="nav-action" @tap="gotoNoticeList" v-if="userInfo">
          <text class="nav-action-icon">🔔</text>
          <view class="nav-badge" v-if="unreadCount > 0">
            <text>{{ unreadCount > 99 ? '99+' : unreadCount }}</text>
          </view>
        </view>

        <view class="user-info" v-if="userInfo">
          <view class="user-avatar">
            <text class="avatar-text">{{ userInfo.username ? userInfo.username.charAt(0).toUpperCase() : 'U' }}</text>
          </view>
          <view class="user-block">
            <text class="user-name">{{ userInfo.username || '访客' }}</text>
            <text class="user-role">{{ (userInfo.role === 'admin' || userInfo.role === 'super_admin') ? '管理员' : '业主' }}</text>
          </view>
        </view>

        <view class="nav-action" @tap="logout">
          <text class="nav-action-text">{{ userInfo ? '退出' : '登录' }}</text>
        </view>
      </view>
    </view>

    <!-- 欢迎横幅 -->
    <view class="welcome-banner">
      <view class="banner-left">
        <text class="welcome-title">您好，{{ userInfo?.username || '访客' }}</text>
        <text class="welcome-subtitle">社区服务实时在线，为您提供便捷服务</text>
      </view>
      <view class="banner-right">
        <text class="banner-icon">🏠</text>
      </view>
    </view>

    <!-- 主内容区 -->
    <view class="main-content">
      <!-- 社区公告 -->
      <view class="panel-card">
        <view class="panel-header">
          <text class="panel-title">社区公告</text>
          <view class="panel-action" @tap="gotoNoticeList">
            <text class="action-text">查看全部</text>
            <text class="action-arrow">→</text>
          </view>
        </view>

        <view class="notice-list">
          <view
            v-for="item in notices"
            :key="item.id"
            class="notice-item"
            @tap="openNoticeDetail(item)"
          >
            <view class="notice-content">
              <text
                class="notice-title"
                :class="{ 'notice-unread': item.readFlag === 0 }"
              >
                {{ item.title }}
              </text>
              <text class="notice-time">{{ item.time }}</text>
            </view>
            <view class="notice-tag" :class="'tag-' + item.tag">
              <text>{{ item.tag }}</text>
            </view>
          </view>

          <view v-if="notices.length === 0" class="empty-state">
            <text class="empty-icon">📭</text>
            <text class="empty-text">暂无公告</text>
          </view>
        </view>
      </view>

      <!-- 快捷入口 -->
      <view class="panel-card">
        <view class="panel-header">
          <text class="panel-title">快捷入口</text>
        </view>

        <view class="shortcut-grid">
          <view
            v-for="entry in shortcuts"
            :key="entry.id"
            class="shortcut-item"
            @tap="jump(entry.path)"
          >
            <view class="shortcut-icon" :style="{ background: entry.color }">
              <text class="icon-text">{{ entry.icon }}</text>
            </view>
            <text class="shortcut-title">{{ entry.title }}</text>
            <text class="shortcut-desc">{{ entry.desc }}</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import request from '@/utils/request'
export default {
  data() {
    return {
      userInfo: null,
      notices: [],
      unreadCount: 0,
      shortcuts: [
        {
          id: 1,
          title: "在线报修",
          desc: "2小时响应",
          icon: "🔧",
          path: "/owner/pages/repair/repair",
          color: "linear-gradient(135deg, #6f86a8 0%, #8fa1bf 100%)"
        },
        {
          id: 3,
          title: "费用缴纳",
          desc: "在线支付",
          icon: "💰",
          path: "/owner/pages/communityService/pay-fee",
          color: "linear-gradient(135deg, #c0a57b 0%, #d6b98f 100%)"
        },
        {
          id: 4,
          title: "访客登记",
          desc: "通行凭证",
          icon: "👤",
          path: "/owner/pages/communityService/visitor-apply",
          color: "linear-gradient(135deg, #7fa494 0%, #95b7a9 100%)"
        },
        {
          id: 5,
          title: "投诉建议",
          desc: "反馈问题",
          icon: "📝",
          path: "/owner/pages/communityService/complaint",
          color: "linear-gradient(135deg, #a98578 0%, #c29e90 100%)"
        },
        {
          id: 6,
          title: "社区活动",
          desc: "报名参与",
          icon: "🎉",
          path: "/owner/pages/communityService/activity-list",
          color: "linear-gradient(135deg, #8c96b5 0%, #adb4cb 100%)"
        },
        {
          id: 7,
          title: "停车管理",
          desc: "车位信息",
          icon: "🚗",
          path: "/owner/pages/parking/index",
          color: "linear-gradient(135deg, #7ea0ae 0%, #97b7c4 100%)"
        }
      ]
    }
  },

  onShow() {
    this.loadUser()
    this.loadNotices()
    this.loadUnreadCount()
  },

  methods: {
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
      if (url) uni.navigateTo({ url })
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
         content: n.content,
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
      uni.removeStorageSync("userInfo")
      uni.removeStorageSync("token")
      this.userInfo = null
      uni.redirectTo({ url: "/owner/pages/login/login" })
    }
  }
}
</script>

<style scoped>
.page {
  min-height: 100vh;
  background: linear-gradient(180deg, #f8fbff 0%, #eef4fa 100%);
}

/* 顶部导航栏 */
.top-navbar {
  min-height: 88rpx;
  padding: 0 32rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #ffffff;
  border-bottom: 1rpx solid #e8eef6;
}

.nav-left {
  display: flex;
  align-items: center;
  flex: 1;
}

.brand-info {
  display: flex;
  flex-direction: column;
}

.brand-name {
  font-size: 32rpx;
  color: #19324a;
  font-weight: 700;
  letter-spacing: 1rpx;
}

.brand-subtitle {
  font-size: 18rpx;
  color: #86a3c4;
  margin-top: 4rpx;
}

.nav-right {
  display: flex;
  align-items: center;
  gap: 14rpx;
}

.nav-action {
  position: relative;
  min-height: 42rpx;
  padding: 0 16rpx;
  border-radius: 12rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f3f7fb;
  border: 1rpx solid #e3ebf5;
}

.nav-action-icon {
  font-size: 24rpx;
}

.nav-action-text {
  font-size: 18rpx;
  color: #5f748b;
}

.nav-badge {
  position: absolute;
  top: -10rpx;
  right: -10rpx;
  min-width: 32rpx;
  height: 32rpx;
  padding: 0 8rpx;
  border-radius: 20rpx;
  background: #ff4d4f;
  color: #fff;
  font-size: 20rpx;
  line-height: 32rpx;
  text-align: center;
  border: 2rpx solid #fff;
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 12rpx;
}

.user-avatar {
  width: 44rpx;
  height: 44rpx;
  border-radius: 50%;
  background: #cfe1ff;
  display: flex;
  align-items: center;
  justify-content: center;
  border: 1rpx solid #b9d1f7;
}

.avatar-text {
  color: #24425f;
  font-size: 20rpx;
  font-weight: 700;
}

.user-block {
  display: flex;
  flex-direction: column;
}

.user-name {
  font-size: 18rpx;
  color: #24384e;
  font-weight: 600;
}

.user-role {
  font-size: 16rpx;
  color: #8ea1b6;
}

/* 欢迎横幅 */
.welcome-banner {
  min-height: 122rpx;
  margin: 22rpx 32rpx 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #ffffff;
  border: 1rpx solid #e7edf4;
  border-radius: 28rpx;
  box-shadow: 0 18rpx 36rpx rgba(23, 49, 78, 0.08);
  padding: 0 32rpx;
}

.banner-left {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.welcome-title {
  font-size: 40rpx;
  color: #19324a;
  font-weight: 700;
  line-height: 1.2;
}

.welcome-subtitle {
  margin-top: 10rpx;
  font-size: 18rpx;
  color: #94a4b6;
}

.banner-right {
  width: 80rpx;
  height: 80rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #5e78a2 0%, #7991b2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.banner-icon {
  font-size: 40rpx;
}

/* 主内容区 */
.main-content {
  padding: 22rpx 32rpx 120rpx;
}

/* 面板卡片 */
.panel-card {
  background: #ffffff;
  border: 1rpx solid #e4ecf4;
  border-radius: 28rpx;
  box-shadow: 0 18rpx 36rpx rgba(23, 49, 78, 0.08);
  overflow: hidden;
  margin-bottom: 20rpx;
}

.panel-header {
  min-height: 72rpx;
  padding: 0 30rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1rpx solid #edf3f8;
}

.panel-title {
  font-size: 20rpx;
  color: #6c7f94;
  letter-spacing: 1rpx;
  font-weight: 600;
}

.panel-action {
  display: flex;
  align-items: center;
  gap: 8rpx;
}

.action-text {
  font-size: 18rpx;
  color: #2c74ff;
}

.action-arrow {
  font-size: 18rpx;
  color: #2c74ff;
}

/* 公告列表 */
.notice-list {
  padding: 24rpx 30rpx 30rpx;
}

.notice-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20rpx 0;
  border-bottom: 1rpx solid #f5f7fa;
}

.notice-item:last-child {
  border-bottom: none;
}

.notice-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 8rpx;
  margin-right: 20rpx;
}

.notice-title {
  font-size: 24rpx;
  color: #1f2430;
  line-height: 1.4;
}

.notice-unread {
  font-weight: 600;
  color: #ff4d4f;
}

.notice-time {
  font-size: 20rpx;
  color: #a0a4ac;
}

.notice-tag {
  font-size: 20rpx;
  padding: 6rpx 16rpx;
  border-radius: 999rpx;
  white-space: nowrap;
}

.tag-通知 {
  color: #2c74ff;
  background: rgba(44, 116, 255, 0.12);
}

.tag-小区 {
  color: #52c41a;
  background: rgba(82, 196, 26, 0.12);
}

.tag-楼栋 {
  color: #fa8c16;
  background: rgba(250, 140, 22, 0.12);
}

.tag-提醒 {
  color: #ff4d4f;
  background: rgba(255, 77, 79, 0.12);
}

.tag-公告 {
  color: #722ed1;
  background: rgba(114, 46, 209, 0.12);
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60rpx 0;
}

.empty-icon {
  font-size: 80rpx;
  margin-bottom: 20rpx;
}

.empty-text {
  font-size: 24rpx;
  color: #a0a4ac;
}

/* 快捷入口 */
.shortcut-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 18rpx;
  padding: 24rpx 30rpx 30rpx;
}

.shortcut-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 150rpx;
  border: 1rpx solid #eaf0f7;
  border-radius: 22rpx;
  background: linear-gradient(180deg, #ffffff 0%, #fafbfc 100%);
  padding: 24rpx;
}

.shortcut-icon {
  width: 70rpx;
  height: 70rpx;
  border-radius: 22rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 16rpx;
}

.icon-text {
  font-size: 32rpx;
}

.shortcut-title {
  font-size: 20rpx;
  color: #1f2430;
  font-weight: 600;
  margin-bottom: 6rpx;
}

.shortcut-desc {
  font-size: 18rpx;
  color: #8a9aae;
}
</style>
