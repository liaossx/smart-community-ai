<template>
  <view class="owner-portal">
    <!-- 左侧导航栏 -->
    <owner-sidebar current-page="/owner/pages/communityService/visitor-apply" />

<!-- 右侧主内容区 -->
    <view class="main-area">
      <!-- 顶部栏 -->
      <view class="top-bar">
        <view class="breadcrumb">
          <text class="breadcrumb-item">首页</text>
          <text class="breadcrumb-separator">/</text>
          <text class="breadcrumb-item active">访客登记</text>
        </view>
      </view>

      <!-- 内容区域 -->
      <view class="content-area">
        <view class="form-container">
          <!-- 页面标题 -->
          <view class="page-header">
            <text class="page-title">访客登记</text>
            <text class="page-subtitle">为访客生成通行凭证，方便进出社区</text>
          </view>

          <!-- 表单卡片 -->
          <view class="form-card">
            <!-- 访客姓名 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">👤</text>
                <text class="label-text">访客姓名</text>
                <text class="label-required">*</text>
              </view>
              <input
                v-model="form.visitorName"
                class="form-input"
                placeholder="请输入访客姓名"
                placeholder-class="input-placeholder"
              />
            </view>

            <!-- 访客电话 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">📱</text>
                <text class="label-text">访客电话</text>
                <text class="label-required">*</text>
              </view>
              <input
                v-model="form.visitorPhone"
                type="number"
                class="form-input"
                placeholder="请输入访客电话"
                placeholder-class="input-placeholder"
              />
            </view>

            <!-- 访问事由 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">📋</text>
                <text class="label-text">访问事由</text>
                <text class="label-required">*</text>
              </view>
              <picker
                mode="selector"
                :range="reasons"
                @change="bindReasonChange"
              >
                <view class="picker-box" :class="{ 'has-value': form.reason }">
                  <text class="picker-text" :class="{ 'placeholder': !form.reason }">
                    {{ form.reason || '请选择访问事由' }}
                  </text>
                  <text class="picker-arrow">▼</text>
                </view>
              </picker>
            </view>

            <!-- 访问日期 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">📅</text>
                <text class="label-text">访问日期</text>
                <text class="label-required">*</text>
              </view>
              <picker mode="date" @change="bindDateChange">
                <view class="picker-box" :class="{ 'has-value': form.visitDate }">
                  <text class="picker-text" :class="{ 'placeholder': !form.visitDate }">
                    {{ form.visitDate || '请选择日期' }}
                  </text>
                  <text class="picker-arrow">▼</text>
                </view>
              </picker>
            </view>

            <!-- 访问时间 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">🕐</text>
                <text class="label-text">访问时间</text>
                <text class="label-required">*</text>
              </view>
              <picker mode="time" @change="bindTimeChange">
                <view class="picker-box" :class="{ 'has-value': form.visitTime }">
                  <text class="picker-text" :class="{ 'placeholder': !form.visitTime }">
                    {{ form.visitTime || '请选择时间' }}
                  </text>
                  <text class="picker-arrow">▼</text>
                </view>
              </picker>
            </view>

            <!-- 车牌号 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">🚗</text>
                <text class="label-text">车牌号</text>
                <text class="label-tip">（选填）</text>
              </view>
              <input
                v-model="form.carNo"
                class="form-input"
                placeholder="如有车辆请输入车牌号"
                placeholder-class="input-placeholder"
              />
            </view>

            <!-- 提交按钮 -->
            <view class="form-actions">
              <button
                class="submit-btn"
                :class="{ 'disabled': !isFormValid }"
                :disabled="!isFormValid"
                @click="handleSubmit"
              >
                <text class="btn-text">生成通行凭证</text>
              </button>
            </view>
          </view>

          <!-- 温馨提示 -->
          <view class="tips-card">
            <view class="tips-header">
              <text class="tips-icon">💡</text>
              <text class="tips-title">温馨提示</text>
            </view>
            <view class="tips-list">
              <text class="tips-item">• 通行凭证将通过短信发送给访客</text>
              <text class="tips-item">• 请确保访客电话号码正确</text>
              <text class="tips-item">• 访客需在指定时间内使用凭证</text>
              <text class="tips-item">• 如有问题请联系物业：400-123-4567</text>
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
      reasons: ['亲友来访', '快递送货', '装修服务', '其他'],
      form: {
        visitorName: '',
        visitorPhone: '',
        reason: '',
        visitDate: '',
        visitTime: '',
        carNo: ''
      }
    }
  },

  computed: {
    isFormValid() {
      return this.form.visitorName && this.form.visitorPhone && this.form.reason && this.form.visitDate && this.form.visitTime
    }
  },

  onLoad() {
    this.loadUser()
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

    bindReasonChange(e) {
      this.form.reason = this.reasons[e.detail.value]
    },

    bindDateChange(e) {
      this.form.visitDate = e.detail.value
    },

    bindTimeChange(e) {
      this.form.visitTime = e.detail.value
    },

    async handleSubmit() {
      try {
        uni.showLoading({ title: '提交中...' })

        let timeStr = this.form.visitTime || '00:00'
        if (timeStr.length === 5) {
          timeStr += ':00'
        }
        const visitTime = `${this.form.visitDate} ${timeStr}`

        const userInfo = uni.getStorageSync('userInfo')
        await request('/api/visitor/apply', {
          userId: userInfo?.id || userInfo?.userId,
          visitorName: this.form.visitorName,
          visitorPhone: this.form.visitorPhone,
          reason: this.form.reason,
          visitTime: visitTime.replace(' ', 'T'),
          carNo: this.form.carNo
        }, 'POST')

        uni.hideLoading()
        uni.showToast({ title: '访客登记成功', icon: 'success' })

        setTimeout(() => {
          this.resetForm()
        }, 1500)

      } catch (err) {
        uni.hideLoading()
        console.error('访客登记失败：', err)
        uni.showToast({ title: err.message || '提交失败', icon: 'none' })
      }
    },

    resetForm() {
      this.form.visitorName = ''
      this.form.visitorPhone = ''
      this.form.reason = ''
      this.form.visitDate = ''
      this.form.visitTime = ''
      this.form.carNo = ''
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

.form-container {
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 32px;
}

.page-title {
  font-size: 32px;
  color: #1f2937;
  font-weight: 700;
  display: block;
  margin-bottom: 8px;
  letter-spacing: 0.3px;
}

.page-subtitle {
  font-size: 14px;
  color: #6b7280;
  font-weight: 500;
}

.form-card {
  background: #ffffff;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  margin-bottom: 24px;
  border: 1px solid #e5e7eb;
}

.form-item {
  margin-bottom: 28px;
}

.form-item:last-child {
  margin-bottom: 0;
}

.form-label {
  display: flex;
  align-items: center;
  margin-bottom: 10px;
}

.label-icon {
  font-size: 18px;
  margin-right: 8px;
  color: #667eea;
}

.label-text {
  font-size: 15px;
  color: #1f2937;
  font-weight: 600;
  letter-spacing: 0.3px;
}

.label-required {
  color: #ef4444;
  margin-left: 4px;
  font-size: 15px;
  font-weight: 700;
}

.label-tip {
  font-size: 12px;
  color: #9ca3af;
  margin-left: 6px;
  font-weight: 400;
}

.picker-box {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
  background: #f8fafc;
  border: 1.5px solid #e2e8f0;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.25s ease;
}

.picker-box:hover {
  border-color: #cbd5e1;
  background: #f1f5f9;
}

.picker-box:active {
  border-color: #667eea;
  background: #eff6ff;
}

.picker-box.has-value {
  border-color: #667eea;
  background: #f0f4ff;
}

.picker-text {
  font-size: 14px;
  color: #1f2937;
  font-weight: 500;
}

.picker-text.placeholder {
  color: #a0aec0;
  font-weight: 400;
}

.picker-arrow {
  font-size: 11px;
  color: #cbd5e1;
  margin-left: 8px;
}

.form-input {
  width: 100%;
  padding: 12px 16px;
  background: #f8fafc;
  border: 1.5px solid #e2e8f0;
  border-radius: 10px;
  font-size: 14px;
  color: #1f2937;
  transition: all 0.25s ease;
  font-weight: 500;
}

.form-input:hover {
  border-color: #cbd5e1;
  background: #f1f5f9;
}

.form-input:focus {
  border-color: #667eea;
  background: #f0f4ff;
  outline: none;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.input-placeholder {
  color: #a0aec0;
  font-weight: 400;
}

.form-actions {
  margin-top: 36px;
  padding-top: 28px;
  border-top: 1px solid #e5e7eb;
}

.submit-btn {
  width: 100%;
  height: 48px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.25);
  border: none;
  font-weight: 600;
}

.submit-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.35);
}

.submit-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
}

.submit-btn.disabled {
  background: #cbd5e1;
  cursor: not-allowed;
  box-shadow: none;
  transform: none;
}

.submit-btn.disabled:hover {
  transform: none;
}

.btn-text {
  font-size: 15px;
  color: #ffffff;
  font-weight: 600;
  letter-spacing: 0.3px;
}

.tips-card {
  background: linear-gradient(135deg, #fef3c7 0%, #fef08a 100%);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #fde047;
}

.tips-header {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
}

.tips-icon {
  font-size: 22px;
  margin-right: 10px;
}

.tips-title {
  font-size: 16px;
  color: #854d0e;
  font-weight: 600;
  letter-spacing: 0.3px;
}

.tips-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.tips-item {
  font-size: 13px;
  color: #78350f;
  line-height: 1.6;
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
