<template>
  <view class="owner-portal">
    <!-- 左侧导航栏 -->
    <owner-sidebar current-page="/owner/pages/communityService/complaint" />

<!-- 右侧主内容区 -->
    <view class="main-area">
      <!-- 顶部栏 -->
      <view class="top-bar">
        <view class="breadcrumb">
          <text class="breadcrumb-item">首页</text>
          <text class="breadcrumb-separator">/</text>
          <text class="breadcrumb-item active">投诉建议</text>
        </view>
      </view>

      <!-- 内容区域 -->
      <view class="content-area">
        <view class="form-container">
          <!-- 页面标题 -->
          <view class="page-header">
            <text class="page-title">投诉建议</text>
            <text class="page-subtitle">您的意见对我们很重要，我们会认真处理</text>
          </view>

          <!-- 表单卡片 -->
          <view class="form-card">
            <!-- 投诉类型 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">⚠️</text>
                <text class="label-text">投诉类型</text>
                <text class="label-required">*</text>
              </view>
              <picker
                mode="selector"
                :range="types"
                @change="bindTypeChange"
              >
                <view class="picker-box" :class="{ 'has-value': form.type }">
                  <text class="picker-text" :class="{ 'placeholder': !form.type }">
                    {{ form.type || '请选择投诉类型' }}
                  </text>
                  <text class="picker-arrow">▼</text>
                </view>
              </picker>
            </view>

            <!-- 投诉内容 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">📝</text>
                <text class="label-text">投诉内容</text>
                <text class="label-required">*</text>
              </view>
              <textarea
                v-model="form.content"
                class="form-textarea"
                placeholder="请详细描述您的问题，以便我们更好地为您服务"
                placeholder-class="input-placeholder"
                auto-height
              ></textarea>
            </view>

            <!-- 图片上传 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">🖼️</text>
                <text class="label-text">上传图片</text>
                <text class="label-tip">（选填）</text>
              </view>
              <view class="upload-area">
                <view
                  v-if="form.image"
                  class="image-item"
                >
                  <image :src="form.image" class="image-preview" mode="aspectFill" />
                  <view class="image-delete" @click="removeImage">
                    <text class="delete-icon">×</text>
                  </view>
                </view>
                <view v-if="!form.image" class="upload-box" @click="chooseImage">
                  <text class="upload-icon">+</text>
                  <text class="upload-text">添加图片</text>
                </view>
              </view>
            </view>

            <!-- 提交按钮 -->
            <view class="form-actions">
              <button
                class="submit-btn"
                :class="{ 'disabled': !isFormValid }"
                :disabled="!isFormValid"
                @click="handleSubmit"
              >
                <text class="btn-text">提交反馈</text>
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
              <text class="tips-item">• 请准确描述问题，以便我们快速处理</text>
              <text class="tips-item">• 上传图片可以帮助我们更好地了解情况</text>
              <text class="tips-item">• 我们会在24小时内回复您的反馈</text>
              <text class="tips-item">• 紧急情况请拨打物业热线：400-123-4567</text>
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
      types: ['噪音扰民', '环境卫生', '物业服务', '设施损坏', '其他'],
      form: {
        type: '',
        content: '',
        image: ''
      }
    }
  },

  computed: {
    isFormValid() {
      return this.form.type && this.form.content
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

    bindTypeChange(e) {
      this.form.type = this.types[e.detail.value]
    },

    async chooseImage() {
      try {
        const res = await uni.chooseImage({
          count: 1,
          sizeType: ['compressed'],
          sourceType: ['album', 'camera']
        })

        if (res.tempFilePaths.length > 0) {
          this.form.image = res.tempFilePaths[0]
          uni.showToast({ title: '图片已添加', icon: 'success' })
        }
      } catch (err) {
        console.error('选择图片失败:', err)
      }
    },

    removeImage() {
      this.form.image = ''
    },

    async handleSubmit() {
      try {
        uni.showLoading({ title: '提交中...' })

        const userInfo = uni.getStorageSync('userInfo')
        await request('/api/complaint/submit', {
          userId: userInfo?.id || userInfo?.userId,
          type: this.form.type,
          content: this.form.content,
          images: this.form.image
        }, 'POST')

        uni.hideLoading()
        uni.showToast({ title: '投诉提交成功', icon: 'success' })

        setTimeout(() => {
          this.resetForm()
        }, 1500)

      } catch (err) {
        uni.hideLoading()
        console.error('投诉提交失败：', err)
        uni.showToast({ title: err.message || '提交失败', icon: 'none' })
      }
    },

    resetForm() {
      this.form.type = ''
      this.form.content = ''
      this.form.image = ''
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
  background: #f0f4ff;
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

.form-textarea {
  width: 100%;
  min-height: 120px;
  padding: 12px 16px;
  background: #f8fafc;
  border: 1.5px solid #e2e8f0;
  border-radius: 10px;
  font-size: 14px;
  color: #1f2937;
  line-height: 1.6;
  transition: all 0.25s ease;
  font-weight: 500;
  font-family: inherit;
}

.form-textarea:hover {
  border-color: #cbd5e1;
  background: #f1f5f9;
}

.form-textarea:focus {
  border-color: #667eea;
  background: #f0f4ff;
  outline: none;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.input-placeholder {
  color: #a0aec0;
  font-weight: 400;
}

.upload-area {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.image-item {
  position: relative;
  width: 120px;
  height: 120px;
  border-radius: 10px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.image-preview {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-delete {
  position: absolute;
  top: -8px;
  right: -8px;
  width: 32px;
  height: 32px;
  background: #ef4444;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
  transition: all 0.2s ease;
}

.image-delete:hover {
  transform: scale(1.1);
}

.delete-icon {
  color: #ffffff;
  font-size: 20px;
  font-weight: 700;
}

.upload-box {
  width: 120px;
  height: 120px;
  border: 2px dashed #cbd5e1;
  border-radius: 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.25s ease;
  background: #f8fafc;
}

.upload-box:hover {
  border-color: #667eea;
  background: #f0f4ff;
}

.upload-icon {
  font-size: 32px;
  color: #cbd5e1;
  margin-bottom: 8px;
}

.upload-text {
  font-size: 12px;
  color: #6b7280;
  font-weight: 500;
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
