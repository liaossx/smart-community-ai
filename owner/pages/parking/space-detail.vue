<template>
  <view class="page">
    <!-- 车位信息卡片 -->
    <view class="car-info-card" v-if="car && car.id">
      <view class="row">
        <text class="label">车位号：</text>
        <text class="value">{{ car.slot }}</text>
      </view>

      <view class="row">
        <text class="label">车位类型：</text>
        <text class="value">
          {{ car.leaseType === 'MONTHLY'
            ? '月卡'
            : car.leaseType === 'YEARLY'
            ? '年卡'
            : '永久'
          }}
        </text>
      </view>

      <view class="row">
        <text class="label">有效期：</text>
        <text class="value">{{ car.expire }}</text>
      </view>

      <view class="row">
        <text class="label">所属小区：</text>
        <text class="value">{{ car.communityName }}</text>
      </view>

      <view class="row">
        <text class="label">状态：</text>
        <text
          class="value"
          :class="car.active ? 'status-on' : 'status-off'"
        >
          {{ car.statusText }}
        </text>
      </view>

      <view class="row">
        <text class="label">车牌号：</text>
        <text class="value">{{ car.plateNo || '未绑定' }}</text>
      </view>
    </view>

    <!-- 没拿到数据时 -->
    <view v-else class="empty">
      <text>❌ 未获取到车位数据</text>
    </view>

    <!-- 操作按钮 -->
    <view class="action-buttons">
      <button class="btn primary" :class="{ disabled: car.leaseStatus === 'PENDING' }" @click="renew">续费</button>
      <button class="btn success" :class="{ disabled: car.leaseStatus === 'PENDING' }" @click="openGate">开闸</button>
      <button
        class="btn warning"
        :class="{ disabled: car.leaseStatus === 'PENDING' }"
        @click="bindPlate"
      >绑定车牌</button>
      <button
        class="btn danger"
        :class="{ disabled: car.leaseStatus === 'PENDING' }"
        @click="unbindPlate"
      >解绑车牌</button>
      <button class="btn default" @click="goBack">返回</button>
    </view>
  </view>
</template>

<script>
import request from '@/utils/request'

export default {
  data() {
    return {
      car: {},
      userInfo: {}
    }
  },

  onLoad() {
    const user = uni.getStorageSync('userInfo')
    this.userInfo = user

    const eventChannel = this.getOpenerEventChannel()
    eventChannel.on('carDetail', (car) => {
      this.car = car
    })
  },

  methods: {
    async renew() {
      if (this.car.leaseStatus === 'PENDING') {
        uni.showToast({ title: '车位审核中，不可续费', icon: 'none' })
        return
      }
      if (!this.car.id) {
        uni.showToast({ title: '车位数据为空', icon: 'none' })
        return
      }

      try {
        const orderId = await request(
          '/api/parking/lease/order/create',
          {
            userId: this.userInfo.id,
            spaceId: this.car.id,
            leaseType: this.car.leaseType
          },
          'POST'
        )

        await request('/api/parking/lease/order/pay', {
          orderId,
          payChannel: 'BALANCE'
        }, 'POST')

        // 前端更新有效期
        this.car.expire = this.calcNewExpire(this.car)

        if (this.car.leaseEndTime) {
          const newEnd = new Date(this.car.leaseEndTime)
          if (this.car.leaseType === 'MONTHLY') {
            newEnd.setMonth(newEnd.getMonth() + 1)
          } else if (this.car.leaseType === 'YEARLY') {
            newEnd.setFullYear(newEnd.getFullYear() + 1)
          }
          this.car.leaseEndTime = newEnd.toISOString()
        }

        uni.showToast({ title: '续费成功', icon: 'success' })
      } catch (e) {
        uni.showToast({ title: e.message || '续费失败', icon: 'none' })
      }
    },

    async openGate() {
      if (this.car.leaseStatus === 'PENDING') {
        uni.showToast({ title: '车位正在审核中，无法开闸', icon: 'none' })
        return
      }
      if (!this.car.plateNo) {
        uni.showToast({ title: '未绑定车牌', icon: 'none' })
        return
      }

      try {
        await request('/api/parking/gate/enter', {
          plateNo: this.car.plateNo
        }, 'POST')
        uni.showToast({ title: '开闸成功', icon: 'success' })
      } catch (e) {
        uni.showToast({ title: e.message || '开闸失败', icon: 'none' })
      }
    },

    calcNewExpire(car) {
      if (!car.leaseEndTime) return car.expire

      const end = new Date(car.leaseEndTime)
      if (car.leaseType === 'MONTHLY') end.setMonth(end.getMonth() + 1)
      if (car.leaseType === 'YEARLY') end.setFullYear(end.getFullYear() + 1)

      const format = (d) => {
        const y = d.getFullYear()
        const m = String(d.getMonth() + 1).padStart(2, '0')
        const day = String(d.getDate()).padStart(2, '0')
        return `${y}-${m}-${day}`
      }

      return `${format(new Date(car.leaseStartTime))} ~ ${format(end)}`
    },

    async bindPlate() {
      if (this.car.leaseStatus === 'PENDING') {
        uni.showToast({ title: '车位审核中，不可绑定', icon: 'none' })
        return
      }
      console.log('🔹 点击绑定车牌按钮', this.car, this.userInfo)
    
      if (!this.car || !this.car.id) {
        uni.showToast({ title: '车位数据为空', icon: 'none' })
        console.error('❌ car 对象为空或 car.id 未获取')
        return
      }
    
      // 用小程序兼容方式
      uni.showModal({
        title: '绑定车牌',
        content: '请输入车牌号',
        placeholderText: '例如 京A12345', // H5/小程序可以自定义弹窗组件实现
        editable: true, // 可编辑输入框
        success: async (res) => {
          console.log('🚀 showModal 返回：', res)
          if (res.confirm && res.content) {
            const plateNo = res.content.trim()
            if (!plateNo) {
              uni.showToast({ title: '车牌号不能为空', icon: 'none' })
              console.warn('❌ 用户未输入车牌号')
              return
            }
    
            console.log('绑定车牌号：', plateNo)
            try {
              const result = await request('/api/parking/plate/bind', {
                spaceId: this.car.id,
                plateNo
              }, 'POST')
              console.log('接口返回：', result)
              this.car.plateNo = plateNo
              uni.showToast({ title: '绑定成功', icon: 'success' })
            } catch (e) {
              console.error('❌ 绑定接口报错：', e)
              uni.showToast({ title: e.message || '绑定失败', icon: 'none' })
            }
          } else {
            console.log('用户取消输入')
          }
        }
      })
    },

    async unbindPlate() {
      if (this.car.leaseStatus === 'PENDING') {
        uni.showToast({ title: '车位审核中，不可解绑', icon: 'none' })
        return
      }
      if (!this.car.plateNo) {
        uni.showToast({ title: '当前未绑定车牌', icon: 'none' })
        return
      }

      try {
        await request('/api/parking/plate/unbind', {
          userId: this.userInfo.id,
          spaceId: this.car.id,
          plateNo: this.car.plateNo
        }, 'POST')
        this.car.plateNo = ''
        uni.showToast({ title: '解绑成功', icon: 'success' })
      } catch (e) {
        uni.showToast({ title: e.message || '解绑失败', icon: 'none' })
      }
    },

    goBack() {
      uni.navigateBack()
    }
  }
}
</script>

<style>
.page {
  padding: 32px;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.car-info-card {
  background: #ffffff;
  padding: 24px;
  border-radius: 12px;
  margin-bottom: 32px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  border: 1px solid #e5e7eb;
}

.row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
  font-size: 14px;
}

.row:last-child {
  margin-bottom: 0;
}

.label {
  font-weight: 600;
  color: #1f2937;
  letter-spacing: 0.2px;
}

.value {
  color: #6b7280;
  font-weight: 500;
}

.status-on {
  color: #10b981;
  font-weight: 700;
  background: rgba(16, 185, 129, 0.1);
  padding: 4px 10px;
  border-radius: 6px;
}

.status-off {
  color: #ef4444;
  font-weight: 700;
  background: rgba(239, 68, 68, 0.1);
  padding: 4px 10px;
  border-radius: 6px;
}

.empty {
  text-align: center;
  padding: 60px 32px;
  background: #ffffff;
  border-radius: 12px;
  border: 1px solid #e5e7eb;
  color: #9ca3af;
  font-size: 14px;
  font-weight: 500;
}

.action-buttons {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  justify-content: center;
}

.btn {
  padding: 12px 20px;
  border-radius: 8px;
  color: #fff;
  border: none;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  flex: 1;
  min-width: 100px;
  letter-spacing: 0.2px;
}

.btn.primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
}

.btn.primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.btn.success {
  background: linear-gradient(135deg, #10b981 0%, #059669 100%);
  box-shadow: 0 2px 8px rgba(16, 185, 129, 0.2);
}

.btn.success:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.btn.warning {
  background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
  box-shadow: 0 2px 8px rgba(245, 158, 11, 0.2);
}

.btn.warning:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);
}

.btn.danger {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  box-shadow: 0 2px 8px rgba(239, 68, 68, 0.2);
}

.btn.danger:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
}

.btn.default {
  background: #cbd5e1;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.btn.default:hover {
  background: #b0bcc4;
  transform: translateY(-2px);
}

.btn.disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none !important;
}

.btn.disabled:hover {
  transform: none !important;
}
</style>