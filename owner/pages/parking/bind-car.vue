<template>
  <view class="container">
    <view class="form-card">
      <view class="form-title">车辆绑定申请</view>

      <view class="form-item">
        <text class="label">车牌号码</text>
        <input
          class="input"
          v-model.trim="form.plateNo"
          placeholder="请输入车牌号（如：粤A88888）"
          placeholder-class="placeholder"
        />
      </view>

      <view class="form-item">
        <text class="label">车辆品牌</text>
        <input
          class="input"
          v-model.trim="form.brand"
          placeholder="请输入车辆品牌（如：奔驰）"
          placeholder-class="placeholder"
        />
      </view>

      <view class="form-item">
        <text class="label">车辆颜色</text>
        <input
          class="input"
          v-model.trim="form.color"
          placeholder="请输入车辆颜色（如：黑色）"
          placeholder-class="placeholder"
        />
      </view>

      <view class="form-item">
        <text class="label">关联车位</text>
        <view class="picker-value" :class="{ placeholder: !form.spaceId }" @click="showSpaceSelector">
          <text>{{ form.spaceName || '请选择车位' }}</text>
          <text class="picker-arrow">›</text>
        </view>
      </view>

      <view class="modal-overlay" v-if="showSpaceModal" @click="showSpaceModal = false">
        <view class="modal-content" @click.stop>
          <view class="modal-header">
            <text class="modal-title">选择车位</text>
            <text class="modal-close" @click="showSpaceModal = false">×</text>
          </view>
          <view class="modal-body">
            <view v-if="mySpaces.length === 0" class="empty-tip">
              <text>暂无可用车位</text>
            </view>
            <view v-else class="space-list">
              <view
                v-for="space in mySpaces"
                :key="space.id || space.slot"
                class="space-item"
                :class="{ active: form.spaceId === space.id }"
                @click="selectSpace(space)"
              >
                <text class="space-slot">{{ space.slot || space.spaceNo || space.name || '未命名车位' }}</text>
                <text class="space-status">{{ getSpaceStatusText(space.status) }}</text>
              </view>
            </view>
          </view>
        </view>
      </view>

      <view class="tips">
        <text>说明：</text>
        <text>1. 请填写真实有效的车辆信息。</text>
        <text>2. 提交申请后，物业管理员将核实车辆和车位归属。</text>
        <text>3. 审核通过后，该车辆将获得车牌识别进出权限。</text>
      </view>

      <button class="submit-btn" :disabled="submitting" @click="handleSubmit">
        {{ submitting ? '提交中...' : '提交绑定申请' }}
      </button>
    </view>
  </view>
</template>

<script>
import request from '@/utils/request'

export default {
  data() {
    return {
      form: {
        plateNo: '',
        brand: '',
        color: '',
        spaceId: '',
        spaceName: ''
      },
      mySpaces: [],
      showSpaceModal: false,
      submitting: false
    }
  },

  onLoad() {
    this.loadMySpaces()
  },

  methods: {
    async loadMySpaces() {
      try {
        const userInfo = uni.getStorageSync('userInfo') || {}
        const userId = userInfo.id || userInfo.userId
        console.log('[绑定车辆] 当前登录用户信息:', userInfo)
        console.log('[绑定车辆] 车位查询前置条件 userId:', userId, 'communityId:', userInfo.communityId)
        if (!userId) {
          console.warn('[绑定车辆] 不显示车位：本地 userInfo 中没有 id/userId')
          uni.showToast({ title: '请先登录', icon: 'none' })
          return
        }

        const communityId = userInfo.communityId
        if (!communityId) {
          console.warn('[绑定车辆] 不显示车位：本地 userInfo 中没有 communityId，无法按小区查询可用车位')
          uni.showToast({ title: '未绑定小区', icon: 'none' })
          return
        }

        console.log('[绑定车辆] 请求可用车位接口:', {
          url: '/api/parking/space/available',
          method: 'GET',
          params: { communityId, pageSize: 100 }
        })
        const res = await request({
          url: '/api/parking/space/available',
          method: 'GET',
          params: { communityId, pageSize: 100 }
        })
        console.log('[绑定车辆] 可用车位接口原始返回:', res)

        const list = this.normalizeList(res)
        console.log('[绑定车辆] 解析后的车位列表:', list)
        const uniqueMap = new Map()
        list.forEach(item => {
          const key = item.id || item.slot || item.spaceNo
          if (key && !uniqueMap.has(key)) {
            uniqueMap.set(key, item)
          } else {
            console.warn('[绑定车辆] 车位被去重或缺少唯一标识:', item)
          }
        })

        const uniqueList = Array.from(uniqueMap.values())
        console.log('[绑定车辆] 去重后的车位列表:', uniqueList)
        console.log('[绑定车辆] 显示车位的过滤条件: status 为空、AVAILABLE 或 FREE')

        this.mySpaces = uniqueList.filter(space => {
          const status = String(space.status || '').toUpperCase()
          const visible = !status || status === 'AVAILABLE' || status === 'FREE'
          console.log('[绑定车辆] 车位显示判断:', {
            id: space.id,
            slot: space.slot,
            spaceNo: space.spaceNo,
            rawStatus: space.status,
            normalizedStatus: status,
            visible
          })
          return visible
        })
        console.log('[绑定车辆] 最终弹窗可显示车位:', this.mySpaces)
      } catch (e) {
        console.error('获取车位失败', e)
        uni.showToast({ title: '无法获取车位列表', icon: 'none' })
      }
    },

    normalizeList(res) {
      if (Array.isArray(res)) return res
      if (!res || typeof res !== 'object') return []
      if (Array.isArray(res.records)) return res.records
      if (Array.isArray(res.list)) return res.list
      if (Array.isArray(res.data)) return res.data
      if (res.data && Array.isArray(res.data.records)) return res.data.records
      return []
    },

    getSpaceStatusText(status) {
      const statusMap = {
        AVAILABLE: '可用',
        FREE: '可用',
        OCCUPIED: '已占用',
        PENDING: '审核中'
      }
      return statusMap[String(status || '').toUpperCase()] || '可用'
    },

    showSpaceSelector() {
      console.log('[绑定车辆] 点击关联车位，当前可显示车位数量:', this.mySpaces.length)
      console.log('[绑定车辆] 点击关联车位，当前可显示车位列表:', this.mySpaces)
      this.showSpaceModal = true
    },

    selectSpace(space) {
      this.form.spaceId = space.id
      this.form.spaceName = space.slot || space.spaceNo || space.name || ''
      this.showSpaceModal = false
    },

    async handleSubmit() {
      if (this.submitting) return
      if (!this.form.plateNo) return uni.showToast({ title: '请输入车牌号', icon: 'none' })
      if (!this.form.spaceId) return uni.showToast({ title: '请选择关联车位', icon: 'none' })

      const plateRegex = /^[\u4e00-\u9fa5][A-Z][A-Z0-9]{5,6}$/
      const plateNo = this.form.plateNo.toUpperCase()
      if (!plateRegex.test(plateNo)) {
        return uni.showToast({ title: '车牌号格式不正确', icon: 'none' })
      }

      this.submitting = true
      try {
        uni.showLoading({ title: '提交申请中...' })

        await request('/api/vehicle/bind', {
          plateNo,
          brand: this.form.brand,
          color: this.form.color,
          spaceId: this.form.spaceId
        }, 'POST')

        uni.showModal({
          title: '提交成功',
          content: '您的车辆绑定申请已提交，请耐心等待管理员审核。',
          showCancel: false,
          success: () => {
            uni.navigateBack()
          }
        })
      } catch (e) {
        uni.showToast({ title: `提交失败：${e.message || '请重试'}`, icon: 'none' })
      } finally {
        this.submitting = false
        uni.hideLoading()
      }
    }
  }
}
</script>

<style scoped>
.container {
  padding: 32px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.form-card {
  background: white;
  border-radius: 12px;
  padding: 32px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  border: 1px solid #e5e7eb;
}

.form-title {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 32px;
  text-align: center;
  color: #1f2937;
  letter-spacing: 0.3px;
}

.form-item {
  margin-bottom: 28px;
  border-bottom: 1px solid #f1f5f9;
  padding-bottom: 16px;
}

.form-item:last-child {
  border-bottom: none;
  margin-bottom: 0;
  padding-bottom: 0;
}

.label {
  font-size: 14px;
  color: #1f2937;
  margin-bottom: 10px;
  display: block;
  font-weight: 600;
  letter-spacing: 0.3px;
}

.input,
.picker-value {
  font-size: 14px;
  color: #1f2937;
  height: 44px;
  line-height: 44px;
  padding: 0 12px;
  background: #f8fafc;
  border: 1.5px solid #e2e8f0;
  border-radius: 10px;
  width: 100%;
  box-sizing: border-box;
  transition: all 0.25s ease;
  font-weight: 500;
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
}

.input:hover,
.picker-value:hover {
  border-color: #cbd5e1;
  background: #f1f5f9;
}

.input:focus {
  border-color: #667eea;
  background: #f0f4ff;
  outline: none;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.placeholder {
  color: #a0aec0;
  font-weight: 400;
}

.tips {
  margin-top: 32px;
  background: linear-gradient(135deg, #fef3c7 0%, #fef08a 100%);
  padding: 16px;
  border-radius: 10px;
  border: 1px solid #fde047;
}

.tips text {
  display: block;
  font-size: 12px;
  color: #78350f;
  line-height: 1.6;
  font-weight: 500;
}

.tips text:first-child {
  font-weight: 700;
  color: #854d0e;
  margin-bottom: 8px;
}

.submit-btn {
  margin-top: 36px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 10px;
  font-size: 15px;
  height: 48px;
  line-height: 48px;
  border: none;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.25);
  letter-spacing: 0.3px;
  width: 100%;
}

.submit-btn[disabled] {
  opacity: 0.65;
  cursor: not-allowed;
}

.submit-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.35);
}

.submit-btn:active {
  transform: translateY(0);
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: flex-end;
  z-index: 1000;
}

.modal-content {
  background: #ffffff;
  width: 100%;
  border-radius: 16px 16px 0 0;
  max-height: 70vh;
  display: flex;
  flex-direction: column;
  animation: slideUp 0.3s ease-out;
}

@keyframes slideUp {
  from {
    transform: translateY(100%);
  }
  to {
    transform: translateY(0);
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 24px;
  border-bottom: 1px solid #f1f5f9;
}

.modal-title {
  font-size: 16px;
  font-weight: 700;
  color: #1f2937;
  letter-spacing: 0.3px;
}

.modal-close {
  font-size: 28px;
  color: #9ca3af;
  cursor: pointer;
  transition: all 0.2s ease;
}

.modal-close:hover {
  color: #6b7280;
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.empty-tip {
  text-align: center;
  padding: 40px 20px;
  color: #9ca3af;
  font-size: 14px;
  font-weight: 500;
}

.space-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.space-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: #f8fafc;
  border: 1.5px solid #e2e8f0;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.25s ease;
}

.space-item:hover {
  border-color: #cbd5e1;
  background: #f1f5f9;
}

.space-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-color: #667eea;
  color: #ffffff;
}

.space-slot {
  font-size: 15px;
  font-weight: 700;
  color: #1f2937;
  letter-spacing: 0.3px;
}

.space-item.active .space-slot {
  color: #ffffff;
}

.space-status {
  font-size: 12px;
  color: #6b7280;
  font-weight: 500;
}

.space-item.active .space-status {
  color: rgba(255, 255, 255, 0.8);
}

.picker-arrow {
  margin-left: 8px;
  font-size: 22px;
  color: #94a3b8;
}
</style>
