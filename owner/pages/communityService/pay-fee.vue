<template>
  <view class="owner-portal">
    <!-- 左侧导航栏 -->
    <owner-sidebar current-page="/owner/pages/communityService/pay-fee" />

<!-- 右侧主内容区 -->
    <view class="main-area">
      <!-- 顶部栏 -->
      <view class="top-bar">
        <view class="breadcrumb">
          <text class="breadcrumb-item">首页</text>
          <text class="breadcrumb-separator">/</text>
          <text class="breadcrumb-item active">费用缴纳</text>
        </view>
      </view>

      <!-- 内容区域 -->
      <view class="content-area">
        <!-- 待缴费用 -->
        <view class="section">
          <view class="section-header">
            <text class="section-icon">💳</text>
            <text class="section-title">待缴费用</text>
          </view>

          <view v-if="unpaidBills.length === 0" class="empty-state">
            <text class="empty-icon">✓</text>
            <text class="empty-text">暂无待缴费用</text>
          </view>

          <view v-else class="bill-list">
            <view class="bill-card" v-for="item in unpaidBills" :key="item.id">
              <view class="bill-header">
                <view class="bill-info">
                  <text class="bill-name">{{ item.feeType || item.feeName || item.fee_name || item.title || '物业费' }}</text>
                  <text class="bill-cycle">{{ item.feeCycle || item.fee_cycle || item.period }}</text>
                </view>
                <text class="bill-amount">¥{{ item.feeAmount || item.amount || item.payAmount || item.totalAmount || 0 }}</text>
              </view>
              <view class="bill-footer">
                <text class="due-date">截止日期：{{ item.dueDate || item.due_date || item.deadline }}</text>
                <button class="pay-btn" @click="handlePay(item)">立即缴费</button>
              </view>
            </view>
          </view>
        </view>

        <!-- 历史账单 -->
        <view class="section">
          <view class="section-header">
            <text class="section-icon">📋</text>
            <text class="section-title">历史账单</text>
          </view>

          <view v-if="historyBills.length === 0" class="empty-state">
            <text class="empty-icon">📭</text>
            <text class="empty-text">暂无历史账单</text>
          </view>

          <view v-else class="bill-list">
            <view class="bill-card history-card" v-for="item in historyBills" :key="item.id">
              <view class="bill-header">
                <view class="bill-info">
                  <text class="bill-name">{{ item.feeType || item.feeName || item.fee_name || item.title || '物业费' }}</text>
                  <text class="bill-cycle">{{ item.feeCycle || item.fee_cycle || item.period }}</text>
                </view>
                <text class="bill-amount">¥{{ item.payAmount || item.amount || item.pay_amount || 0 }}</text>
              </view>
              <view class="bill-footer">
                <view class="bill-details">
                  <text class="detail-item">缴费时间：{{ item.payTime || item.pay_time }}</text>
                  <text class="detail-item">支付方式：{{ item.payType || item.pay_type || item.payMethod }}</text>
                </view>
                <view class="status-badge">
                  <text class="status-text">已缴费</text>
                </view>
              </view>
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
      unpaidBills: [],
      historyBills: []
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

    loadData() {
      this.fetchUnpaidBills()
      this.fetchHistoryBills()
    },

    async fetchUnpaidBills() {
      try {
        const userInfo = uni.getStorageSync('userInfo')
        const userId = userInfo?.id || userInfo?.userId
        if (!userId) return

        const res = await request({
          url: '/api/fee/unpaid',
          method: 'GET',
          params: { userId }
        })
        this.unpaidBills = res || []
      } catch (e) {
        console.error('获取待缴账单失败', e)
      }
    },

    async fetchHistoryBills() {
      try {
        const userInfo = uni.getStorageSync('userInfo')
        const userId = userInfo?.id || userInfo?.userId
        if (!userId) return

        const res = await request({
          url: '/api/fee/history',
          method: 'GET',
          params: { userId }
        })
        this.historyBills = Array.isArray(res) ? res : (res.records || [])
      } catch (e) {
        console.error('获取历史账单失败', e)
      }
    },

    handlePay(item) {
      uni.showActionSheet({
        itemList: ['微信支付', '支付宝支付'],
        success: async (res) => {
          const payMethod = res.tapIndex === 0 ? 'wechat' : 'alipay'
          try {
            uni.showLoading({ title: '支付中...' })
            const userInfo = uni.getStorageSync('userInfo')
            const userId = userInfo?.id || userInfo?.userId
            if (!userId) {
              uni.hideLoading()
              return uni.showToast({ title: '用户未登录', icon: 'none' })
            }

            await request(`/api/fee/pay?userId=${userId}`, {
              feeId: item.feeId,
              payType: payMethod
            }, 'PUT')

            uni.hideLoading()
            uni.showToast({ title: '支付成功', icon: 'success' })
            setTimeout(() => {
              this.loadData()
            }, 500)
          } catch (e) {
            uni.hideLoading()
            uni.showToast({ title: '支付失败', icon: 'none' })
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

.section {
  margin-bottom: 40px;
}

.section-header {
  display: flex;
  align-items: center;
  margin-bottom: 24px;
}

.section-icon {
  font-size: 28px;
  margin-right: 12px;
}

.section-title {
  font-size: 24px;
  color: #1f2937;
  font-weight: 700;
  letter-spacing: 0.3px;
}

.bill-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.bill-card {
  background: #ffffff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  border: 1px solid #e5e7eb;
  transition: all 0.3s ease;
}

.bill-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #cbd5e1;
  transform: translateY(-2px);
}

.bill-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f1f5f9;
}

.bill-info {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.bill-name {
  font-size: 16px;
  color: #1f2937;
  font-weight: 600;
  letter-spacing: 0.3px;
}

.bill-cycle {
  font-size: 12px;
  color: #9ca3af;
  font-weight: 500;
}

.bill-amount {
  font-size: 22px;
  color: #ef4444;
  font-weight: 700;
  letter-spacing: 0.5px;
}

.bill-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.due-date {
  font-size: 13px;
  color: #6b7280;
  font-weight: 500;
}

.bill-details {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.detail-item {
  font-size: 12px;
  color: #6b7280;
  display: block;
  font-weight: 500;
}

.pay-btn {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #ffffff;
  border: none;
  border-radius: 8px;
  padding: 10px 20px;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
  letter-spacing: 0.3px;
}

.pay-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.pay-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 4px rgba(102, 126, 234, 0.2);
}

.status-badge {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-text {
  font-size: 12px;
  color: #10b981;
  background: rgba(16, 185, 129, 0.1);
  padding: 4px 10px;
  border-radius: 6px;
  font-weight: 600;
  letter-spacing: 0.2px;
}

.history-card {
  opacity: 0.9;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 32px;
  background: #ffffff;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 16px;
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
