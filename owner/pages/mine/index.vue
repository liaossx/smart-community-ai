<template>
  <view class="owner-portal">
    <!-- 左侧导航栏 -->
    <owner-sidebar current-page="/owner/pages/mine/index" />

<!-- 右侧主内容区 -->
    <view class="main-area">
      <!-- 顶部栏 -->
      <view class="top-bar">
        <view class="breadcrumb">
          <text class="breadcrumb-item">首页</text>
          <text class="breadcrumb-separator">/</text>
          <text class="breadcrumb-item active">个人中心</text>
        </view>
      </view>

      <!-- 内容区域 -->
      <view class="content-area">
        <!-- 个人信息卡片 -->
        <view class="profile-section">
          <view class="profile-card" @click="navTo('/owner/pages/mine/profile')">
            <view class="profile-left">
              <view class="avatar-large">
                <text class="avatar-text-large">{{ user.name ? user.name.charAt(0).toUpperCase() : 'U' }}</text>
              </view>
              <view class="profile-info">
                <text class="profile-name">{{ user.name || '未知用户' }}</text>
                <text class="profile-meta">{{ user.community }} · {{ user.room }}</text>
              </view>
            </view>
            <view class="profile-right">
              <view class="edit-btn">
                <text class="edit-text">编辑资料</text>
                <text class="edit-arrow">→</text>
              </view>
            </view>
          </view>
        </view>

        <!-- 房屋绑定 -->
        <view class="section">
          <view class="section-header">
            <view class="header-left">
              <text class="section-title">房屋绑定</text>
              <text class="section-subtitle">管理您的房屋信息</text>
            </view>
            <view class="section-action" @tap="navTo('/owner/pages/mine/house-bind')">
              <text class="action-text">去绑定</text>
              <text class="action-arrow">→</text>
            </view>
          </view>

          <view class="house-grid">
            <view v-for="house in houses" :key="house.id" class="house-card">
              <view class="house-icon">🏠</view>
              <view class="house-info">
                <text class="house-address">{{ house.address }}</text>
                <text class="house-status">{{ house.status }}</text>
              </view>
              <view class="house-badge" :class="house.bind ? 'verified' : 'pending'">
                <text>{{ house.bind ? '已认证' : '待认证' }}</text>
              </view>
            </view>

            <view v-if="houses.length === 0" class="empty-house">
              <text class="empty-icon">🏘️</text>
              <text class="empty-text">暂无绑定房屋</text>
              <view class="empty-btn" @tap="navTo('/owner/pages/mine/house-bind')">
                <text>立即绑定</text>
              </view>
            </view>
          </view>
        </view>

        <!-- 缴费记录 -->
        <view class="section">
          <view class="section-header">
            <view class="header-left">
              <text class="section-title">缴费记录</text>
              <text class="section-subtitle">最近3个月的缴费情况</text>
            </view>
            <view class="section-action" @tap="navTo('/owner/pages/communityService/pay-fee')">
              <text class="action-text">查看全部</text>
              <text class="action-arrow">→</text>
            </view>
          </view>

          <view class="bill-list">
            <view v-for="bill in bills" :key="bill.id" class="bill-card">
              <view class="bill-left">
                <view class="bill-icon" :class="bill.status">
                  <text>{{ bill.status === 'done' ? '✓' : '!' }}</text>
                </view>
                <view class="bill-info">
                  <text class="bill-title">{{ bill.title }}</text>
                  <text class="bill-date">{{ bill.date }}</text>
                </view>
              </view>
              <text class="bill-amount" :class="bill.status">{{ bill.amount }}</text>
            </view>

            <view v-if="bills.length === 0" class="empty-bill">
              <text class="empty-icon">💰</text>
              <text class="empty-text">暂无缴费记录</text>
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
      user: {
        name: '',
        community: '',
        room: '',
        userId: ''
      },
      houses: [],
      bills: []
    }
  },

  onShow() {
    uni.hideTabBar()
    this.fetchUserData()
    this.fetchHouseData()
    this.fetchBillData()
  },

  methods: {
    async fetchUserData() {
      try {
        uni.showLoading({ title: '加载中...' })
        const result = await request({
          url: '/api/user/info',
          method: 'GET'
        })
        this.user = {
          name: result.username || result.name || '未知用户',
          community: result.community || '未绑定社区',
          room: result.room || '未绑定房屋',
          userId: result.id || result.userId
        }
      } catch (error) {
        console.error('获取用户信息失败:', error)
        uni.showToast({ title: '获取用户信息失败', icon: 'none' })
      } finally {
        uni.hideLoading()
      }
    },

    async fetchHouseData() {
      try {
        const result = await request({
          url: '/api/house/getHouseInfoByUserId',
          method: 'GET'
        })
        this.houses = Array.isArray(result) ? result.map(house => ({
          id: house.id,
          address: `${house.communityName} ${house.buildingNo} ${house.houseNo}`,
          status: house.bindStatus === 1 ? '已绑定' : '未绑定',
          bind: house.bindStatus === 1 || house.isDefault === 1
        })) : []
      } catch (error) {
        console.error('获取房屋信息失败:', error)
        this.houses = []
      }
    },

    async fetchBillData() {
      try {
        const userInfo = uni.getStorageSync('userInfo')
        const userId = userInfo?.id || userInfo?.userId || this.user.userId

        if (!userId) {
          console.warn('获取缴费记录失败: 未找到userId')
          return
        }

        const result = await request({
          url: '/api/fee/history',
          method: 'GET',
          params: {
            userId: userId,
            startTime: this.getStartDate(3),
            endTime: new Date().toISOString().split('T')[0]
          }
        })

        const list = result.records || []

        this.bills = list.map(bill => ({
          id: bill.recordId || bill.billId,
          title: bill.feeCycle ? `物业费(${bill.feeCycle})` : '物业费',
          date: bill.payTime ? bill.payTime.split('T')[0] : '待缴',
          amount: bill.status === 'SUCCESS'
                  ? `-¥ ${bill.payAmount.toFixed(2)}`
                  : `¥ ${bill.payAmount.toFixed(2)}`,
          status: bill.status === 'SUCCESS' ? 'done' : 'pending'
        }))

      } catch (error) {
        console.error('获取缴费记录失败:', error)
        this.bills = []
      }
    },

    getStartDate(months) {
      const date = new Date()
      date.setMonth(date.getMonth() - months)
      return date.toISOString().split('T')[0]
    },

    navTo(url) {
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

/* 左侧导航栏 - 复用之前的样式 */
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

/* 内容区域 */
.content-area {
  flex: 1;
  overflow-y: auto;
  padding: 32px;
}

/* 个人信息卡片 */
.profile-section {
  margin-bottom: 32px;
}

.profile-card {
  background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
  border-radius: 20px;
  padding: 32px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 10px 30px rgba(250, 112, 154, 0.3);
}

.profile-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 15px 40px rgba(250, 112, 154, 0.4);
}

.profile-left {
  display: flex;
  align-items: center;
  gap: 24px;
}

.avatar-large {
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 3px solid rgba(255, 255, 255, 0.5);
}

.avatar-text-large {
  font-size: 40px;
  color: #ffffff;
  font-weight: 700;
}

.profile-info {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.profile-name {
  font-size: 28px;
  color: #ffffff;
  font-weight: 700;
}

.profile-meta {
  font-size: 16px;
  color: rgba(255, 255, 255, 0.9);
}

.profile-right {
  display: flex;
  align-items: center;
}

.edit-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 12px;
  transition: all 0.3s;
}

.edit-btn:hover {
  background: rgba(255, 255, 255, 0.5);
}

.edit-text {
  font-size: 15px;
  color: #ffffff;
  font-weight: 600;
}

.edit-arrow {
  font-size: 18px;
  color: #ffffff;
}

/* 区块 */
.section {
  background: #ffffff;
  border-radius: 20px;
  padding: 32px;
  margin-bottom: 24px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.header-left {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.section-title {
  font-size: 24px;
  color: #111827;
  font-weight: 700;
}

.section-subtitle {
  font-size: 14px;
  color: #6b7280;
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

.action-text {
  font-size: 14px;
  font-weight: 500;
}

.action-arrow {
  font-size: 16px;
}

/* 房屋网格 */
.house-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.house-card {
  background: #f9fafb;
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  border: 2px solid #e5e7eb;
  transition: all 0.3s;
}

.house-card:hover {
  border-color: #3b82f6;
  background: #eff6ff;
}

.house-icon {
  width: 56px;
  height: 56px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.house-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.house-address {
  font-size: 16px;
  color: #111827;
  font-weight: 600;
}

.house-status {
  font-size: 13px;
  color: #6b7280;
}

.house-badge {
  padding: 6px 16px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: 600;
}

.house-badge.verified {
  background: rgba(16, 185, 129, 0.1);
  color: #10b981;
}

.house-badge.pending {
  background: rgba(245, 158, 11, 0.1);
  color: #f59e0b;
}

.empty-house {
  grid-column: 1 / -1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 60px 0;
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.empty-text {
  font-size: 16px;
  color: #9ca3af;
  margin-bottom: 20px;
}

.empty-btn {
  padding: 12px 32px;
  background: #3b82f6;
  color: #ffffff;
  border-radius: 12px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s;
}

.empty-btn:hover {
  background: #2563eb;
}

/* 缴费列表 */
.bill-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.bill-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px;
  background: #f9fafb;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  transition: all 0.3s;
}

.bill-card:hover {
  background: #ffffff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
}

.bill-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.bill-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  font-weight: 700;
}

.bill-icon.done {
  background: rgba(16, 185, 129, 0.1);
  color: #10b981;
}

.bill-icon.pending {
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
}

.bill-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.bill-title {
  font-size: 16px;
  color: #111827;
  font-weight: 600;
}

.bill-date {
  font-size: 13px;
  color: #6b7280;
}

.bill-amount {
  font-size: 20px;
  font-weight: 700;
}

.bill-amount.done {
  color: #111827;
}

.bill-amount.pending {
  color: #ef4444;
}

.empty-bill {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 60px 0;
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
