<template>
  <view class="sidebar">
    <view class="sidebar-header">
      <view class="logo-section">
        <text class="logo-icon">🏘️</text>
        <view class="logo-text">
          <text class="logo-title">智慧社区</text>
          <text class="logo-subtitle">业主服务平台</text>
        </view>
      </view>
    </view>

    <view class="user-card">
      <view class="user-avatar-large">
        <text class="avatar-text">{{ userInitial }}</text>
      </view>
      <text class="user-name-large">{{ userName || '访客' }}</text>
      <text class="user-role-tag">{{ roleLabel }}</text>
    </view>

    <view class="nav-menu">
      <view
        v-for="item in menuList"
        :key="item.path"
        class="nav-item"
        :class="{ active: isActive(item) }"
        @tap="navigate(item.path)"
      >
        <text class="nav-icon">{{ item.icon }}</text>
        <text class="nav-text">{{ item.text }}</text>
        <view v-if="item.badge && item.badge > 0" class="nav-badge">
          {{ item.badge > 99 ? '99+' : item.badge }}
        </view>
      </view>
    </view>

    <view class="sidebar-footer">
      <view class="logout-btn" @tap="logout">
        <text class="logout-icon">🚪</text>
        <text class="logout-text">退出登录</text>
      </view>
    </view>
  </view>
</template>

<script>
export default {
  name: 'OwnerSidebar',
  props: {
    currentPage: {
      type: String,
      default: ''
    },
    unreadCount: {
      type: Number,
      default: 0
    }
  },
  data() {
    return {
      userInfo: null,
      menuList: [
        { text: '首页', icon: '🏠', path: '/owner/pages/index/index' },
        { text: '社区公告', icon: '📢', path: '/owner/pages/notice/list', badgeKey: 'notice' },
        { text: '在线报修', icon: '🔧', path: '/owner/pages/repair/repair' },
        { text: 'AI 客服', icon: '🤖', path: '/owner/pages/customerService/ai-chat' },
        { text: '费用缴纳', icon: '💰', path: '/owner/pages/communityService/pay-fee' },
        { text: '访客登记', icon: '👤', path: '/owner/pages/communityService/visitor-apply' },
        { text: '投诉建议', icon: '📝', path: '/owner/pages/communityService/complaint' },
        { text: '社区活动', icon: '🎉', path: '/owner/pages/communityService/activity-list' },
        { text: '社区话题', icon: '💬', path: '/owner/pages/topic/index' },
        { text: '停车管理', icon: '🚗', path: '/owner/pages/parking/index' },
        { text: '个人中心', icon: '⚙️', path: '/owner/pages/mine/index' }
      ]
    }
  },
  computed: {
    userName() {
      return this.userInfo?.username || this.userInfo?.name || ''
    },
    userInitial() {
      return this.userName ? this.userName.charAt(0).toUpperCase() : 'U'
    },
    roleLabel() {
      const role = this.userInfo?.role
      return role === 'admin' || role === 'super_admin' ? '管理员' : '业主'
    }
  },
  watch: {
    unreadCount: {
      immediate: true,
      handler(value) {
        this.menuList = this.menuList.map(item => ({
          ...item,
          badge: item.badgeKey === 'notice' ? Number(value || 0) : item.badge
        }))
      }
    }
  },
  mounted() {
    this.loadUserInfo()
  },
  methods: {
    loadUserInfo() {
      const user = uni.getStorageSync('userInfo')
      if (user && user.userId && !user.id) {
        user.id = user.userId
      }
      this.userInfo = user || null
    },
    normalizePath(path) {
      return String(path || '').replace(/^\/+/, '')
    },
    isActive(item) {
      return this.normalizePath(this.currentPage) === this.normalizePath(item.path)
    },
    navigate(url) {
      if (!url || this.isActive({ path: url })) return
      const tabbarPages = [
        'owner/pages/index/index',
        'owner/pages/parking/index',
        'owner/pages/topic/index',
        'owner/pages/mine/index'
      ]
      const normalized = this.normalizePath(url)
      const isTabbar = tabbarPages.some(page => normalized === page)
      if (isTabbar) {
        uni.switchTab({ url })
      } else {
        uni.navigateTo({ url })
      }
    },
    logout() {
      uni.showModal({
        title: '确认退出',
        content: '确定要退出登录吗？',
        success: (res) => {
          if (res.confirm) {
            uni.removeStorageSync('userInfo')
            uni.removeStorageSync('token')
            uni.redirectTo({ url: '/owner/pages/login/login' })
          }
        }
      })
    }
  }
}
</script>

<style scoped>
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
</style>
