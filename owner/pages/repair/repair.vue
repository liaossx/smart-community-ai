<template>
  <view class="owner-portal">
    <!-- 左侧导航栏 -->
    <owner-sidebar current-page="/owner/pages/repair/repair" />

<!-- 右侧主内容区 -->
    <view class="main-area">
      <!-- 顶部栏 -->
      <view class="top-bar">
        <view class="breadcrumb">
          <text class="breadcrumb-item">首页</text>
          <text class="breadcrumb-separator">/</text>
          <text class="breadcrumb-item active">在线报修</text>
        </view>
      </view>

      <!-- 内容区域 -->
      <view class="content-area">
        <view class="form-container">
          <!-- 页面标题 -->
          <view class="page-header">
            <text class="page-title">提交报修</text>
            <text class="page-subtitle">我们将在2小时内响应您的报修请求</text>
          </view>

          <!-- 表单卡片 -->
          <view class="form-card">
            <!-- 房屋选择 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">🏠</text>
                <text class="label-text">选择房屋</text>
                <text class="label-required">*</text>
              </view>
              <picker
                mode="selector"
                :range="myHouses"
                range-key="displayText"
                @change="handleHouseChange"
                :disabled="myHouses.length === 0"
              >
                <view class="picker-box" :class="{ 'has-value': form.houseId }">
                  <text class="picker-text" :class="{ 'placeholder': !form.houseId }">
                    {{ form.houseId ? selectedHouseText : (myHouses.length > 0 ? '请选择房屋' : '暂无绑定房屋，请先去绑定') }}
                  </text>
                  <text class="picker-arrow">▼</text>
                </view>
              </picker>
            </view>

            <!-- 故障类型 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">⚠️</text>
                <text class="label-text">故障类型</text>
                <text class="label-required">*</text>
              </view>
              <input
                v-model="form.faultType"
                class="form-input"
                placeholder="请输入故障类型（如：水管漏水、电路故障）"
                placeholder-class="input-placeholder"
              />
            </view>

            <!-- 故障描述 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">📝</text>
                <text class="label-text">故障描述</text>
              </view>
              <textarea
                v-model="form.faultDesc"
                class="form-textarea"
                placeholder="请详细描述故障情况，以便我们更好地为您服务（选填）"
                placeholder-class="input-placeholder"
                auto-height
              ></textarea>
            </view>

            <!-- 图片上传 -->
            <view class="form-item">
              <view class="form-label">
                <text class="label-icon">🖼️</text>
                <text class="label-text">上传图片</text>
                <text class="label-tip">（最多3张）</text>
              </view>
              <view class="upload-area">
                <view
                  v-for="(img, index) in form.faultImgs"
                  :key="index"
                  class="image-item"
                >
                  <image :src="img" class="image-preview" mode="aspectFill" />
                  <view class="image-delete" @click="removeImage(index)">
                    <text class="delete-icon">×</text>
                  </view>
                </view>
                <view v-if="form.faultImgs.length < 3" class="upload-box" @click="chooseImage">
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
                <text class="btn-text">提交报修</text>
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
              <text class="tips-item">• 我们将在2小时内响应您的报修请求</text>
              <text class="tips-item">• 请准确填写故障类型和描述，以便维修人员准备工具</text>
              <text class="tips-item">• 上传故障图片可以帮助我们更快定位问题</text>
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
      form: {
        buildingNo: '',
        houseNo: '',
        houseId: '',
        faultType: '',
        faultDesc: '',
        faultImgs: [],
        userId: ''
      },
      myHouses: [],
      selectedHouseText: ''
    }
  },

  computed: {
    isFormValid() {
      return this.form.houseId && this.form.faultType
    }
  },

  onLoad() {
    this.loadUser()
    const userInfo = uni.getStorageSync('userInfo')
    if (userInfo && userInfo.userId) {
      this.form.userId = userInfo.userId
      this.loadMyHouses()
    } else {
      uni.redirectTo({ url: '/owner/pages/login/login' })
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

    navTo(url) {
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

    async loadMyHouses() {
      try {
        const res = await request({
          url: '/api/house/getHouseInfoByUserId',
          method: 'GET'
        })

        const list = Array.isArray(res) ? res : (res.data || [])

        if (list.length > 0) {
          this.myHouses = list.map(house => ({
            ...house,
            displayText: `${house.buildingNo}栋 ${house.houseNo}室`
          }))

          if (this.myHouses.length === 1) {
            this.selectHouse(this.myHouses[0])
          }
        }
      } catch (e) {
        console.error('加载房屋列表失败', e)
        uni.showToast({ title: '加载房屋信息失败', icon: 'none' })
      }
    },

    handleHouseChange(e) {
      const index = e.detail.value
      this.selectHouse(this.myHouses[index])
    },

    selectHouse(house) {
      this.form.houseId = house.id
      this.form.buildingNo = house.buildingNo
      this.form.houseNo = house.houseNo
      this.selectedHouseText = house.displayText
    },

    async handleSubmit() {
      try {
        uni.showLoading({ title: '提交中...' })

        const submitData = {
          ...this.form,
          faultImgs: this.form.faultImgs.join(',')
        }

        await request({
          url: '/api/repair/submit',
          method: 'POST',
          data: submitData
        })

        uni.hideLoading()
        uni.showToast({ title: '报修提交成功', icon: 'success' })

        setTimeout(() => {
          this.resetForm()
        }, 1500)

      } catch (err) {
        uni.hideLoading()
        console.error('提交报修失败：', err)
        uni.showToast({ title: err.message || '提交失败', icon: 'none' })
      }
    },

    async chooseImage() {
      try {
        const res = await uni.chooseImage({
          count: 3 - this.form.faultImgs.length,
          sizeType: ['compressed'],
          sourceType: ['album', 'camera']
        })

        if (res.tempFilePaths.length > 0) {
          for (let tempPath of res.tempFilePaths) {
            this.form.faultImgs.push(tempPath)
          }
          uni.showToast({ title: '图片已添加', icon: 'success' })
        }
      } catch (err) {
        console.error('选择图片失败:', err)
      }
    },

    removeImage(index) {
      this.form.faultImgs.splice(index, 1)
    },

    resetForm() {
      this.form.faultType = ''
      this.form.faultDesc = ''
      this.form.faultImgs = []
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

/* 左侧导航栏 - 复用样式 */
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

.form-container {
  max-width: 800px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 32px;
}

.page-title {
  font-size: 32px;
  color: #111827;
  font-weight: 700;
  display: block;
  margin-bottom: 8px;
}

.page-subtitle {
  font-size: 14px;
  color: #6b7280;
}

/* 表单卡片 */
.form-card {
  background: #ffffff;
  border-radius: 20px;
  padding: 40px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
  margin-bottom: 24px;
}

.form-item {
  margin-bottom: 32px;
}

.form-item:last-child {
  margin-bottom: 0;
}

.form-label {
  display: flex;
  align-items: center;
  margin-bottom: 12px;
}

.label-icon {
  font-size: 20px;
  margin-right: 8px;
}

.label-text {
  font-size: 16px;
  color: #374151;
  font-weight: 600;
}

.label-required {
  color: #ef4444;
  margin-left: 4px;
  font-size: 16px;
}

.label-tip {
  font-size: 13px;
  color: #9ca3af;
  margin-left: 8px;
}

.picker-box {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 20px;
  background: #f9fafb;
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.picker-box:hover {
  border-color: #3b82f6;
  background: #eff6ff;
}

.picker-box.has-value {
  border-color: #3b82f6;
}

.picker-text {
  font-size: 15px;
  color: #111827;
}

.picker-text.placeholder {
  color: #9ca3af;
}

.picker-arrow {
  font-size: 12px;
  color: #9ca3af;
}

.form-input {
  width: 100%;
  padding: 14px 20px;
  background: #f9fafb;
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  font-size: 15px;
  color: #111827;
  transition: all 0.3s;
}

.form-input:focus {
  border-color: #3b82f6;
  background: #eff6ff;
}

.form-textarea {
  width: 100%;
  min-height: 120px;
  padding: 14px 20px;
  background: #f9fafb;
  border: 2px solid #e5e7eb;
  border-radius: 12px;
  font-size: 15px;
  color: #111827;
  line-height: 1.6;
  transition: all 0.3s;
}

.form-textarea:focus {
  border-color: #3b82f6;
  background: #eff6ff;
}

.input-placeholder {
  color: #9ca3af;
}

/* 图片上传 */
.upload-area {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.image-item {
  position: relative;
  width: 120px;
  height: 120px;
  border-radius: 12px;
  overflow: hidden;
}

.image-preview {
  width: 100%;
  height: 100%;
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
}

.delete-icon {
  color: #ffffff;
  font-size: 20px;
  font-weight: 700;
}

.upload-box {
  width: 120px;
  height: 120px;
  border: 2px dashed #d1d5db;
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
}

.upload-box:hover {
  border-color: #3b82f6;
  background: #eff6ff;
}

.upload-icon {
  font-size: 32px;
  color: #9ca3af;
  margin-bottom: 8px;
}

.upload-text {
  font-size: 13px;
  color: #6b7280;
}

/* 提交按钮 */
.form-actions {
  margin-top: 40px;
  padding-top: 32px;
  border-top: 2px solid #f3f4f6;
}

.submit-btn {
  width: 100%;
  height: 56px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
  border: none;
}

.submit-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(102, 126, 234, 0.4);
}

.submit-btn.disabled {
  background: #d1d5db;
  cursor: not-allowed;
  box-shadow: none;
}

.submit-btn.disabled:hover {
  transform: none;
}

.btn-text {
  font-size: 16px;
  color: #ffffff;
  font-weight: 600;
}

/* 温馨提示 */
.tips-card {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  border-radius: 16px;
  padding: 24px;
}

.tips-header {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.tips-icon {
  font-size: 24px;
  margin-right: 8px;
}

.tips-title {
  font-size: 18px;
  color: #92400e;
  font-weight: 600;
}

.tips-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.tips-item {
  font-size: 14px;
  color: #78350f;
  line-height: 1.6;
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
