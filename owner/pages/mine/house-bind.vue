<template>
  <view class="container">
    <view class="header">
      <text class="title">绑定房屋</text>
      <text class="sub-title">请填写真实的房屋信息以通过审核</text>
    </view>

    <view class="form-group">
      <view class="form-item">
        <text class="label">所属小区</text>
        <picker @change="onCommunityChange" :range="communities" range-key="name">
          <view class="picker-value" :class="{ placeholder: !form.communityName }">
            {{ form.communityName || '请选择小区' }}
          </view>
        </picker>
      </view>

      <view class="form-item">
        <text class="label">楼栋号</text>
        <input 
          class="input" 
          v-model="form.buildingNo" 
          placeholder="例如：1号楼 或 A栋" 
          placeholder-class="placeholder"
        />
      </view>

      <view class="form-item">
        <text class="label">房屋号</text>
        <input 
          class="input" 
          v-model="form.houseNo" 
          placeholder="例如：101室" 
          placeholder-class="placeholder"
        />
      </view>

      <view class="form-item">
        <text class="label">身份类型</text>
        <picker @change="onTypeChange" :range="identityTypes" range-key="label">
          <view class="picker-value" :class="{ placeholder: !form.typeLabel }">
            {{ form.typeLabel || '请选择您的身份' }}
          </view>
        </picker>
      </view>
    </view>

    <button class="submit-btn" @click="handleSubmit">提交绑定申请</button>

    <view class="tips">
      <text class="tips-title">温馨提示：</text>
      <text class="tips-text">1. 提交申请后，物业管理员将在24小时内进行审核。</text>
      <text class="tips-text">2. 审核通过后，您将获得该房屋的相关服务权限。</text>
    </view>
  </view>
</template>

<script>
import request from '@/utils/request'

export default {
  data() {
    return {
      communities: [], // 小区列表
      identityTypes: [
        { label: '业主', value: 'OWNER' },
        { label: '家属', value: 'FAMILY' },
        { label: '租户', value: 'TENANT' }
      ],
      form: {
        communityId: '',
        communityName: '',
        buildingNo: '',
        houseNo: '',
        type: '',
        typeLabel: ''
      }
    }
  },
  onLoad() {
    this.loadCommunities()
  },
  methods: {
    async loadCommunities() {
      try {
        const res = await request({
          url: '/api/house/community/list',
          method: 'GET'
        })
        // 兼容返回格式：可能是数组直接返回，也可能是分页对象的records
        this.communities = Array.isArray(res) ? res : (res.records || [])
      } catch (e) {
        console.error('获取小区列表失败', e)
        uni.showToast({ title: '无法获取小区列表', icon: 'none' })
      }
    },

    onCommunityChange(e) {
      const index = e.detail.value
      const selected = this.communities[index]
      this.form.communityId = selected.id
      this.form.communityName = selected.name
    },

    onTypeChange(e) {
      const index = e.detail.value
      const selected = this.identityTypes[index]
      this.form.type = selected.value
      this.form.typeLabel = selected.label
    },

    async handleSubmit() {
      if (!this.form.communityId) return uni.showToast({ title: '请选择小区', icon: 'none' })
      if (!this.form.buildingNo) return uni.showToast({ title: '请填写楼栋号', icon: 'none' })
      if (!this.form.houseNo) return uni.showToast({ title: '请填写房屋号', icon: 'none' })
      if (!this.form.type) return uni.showToast({ title: '请选择身份类型', icon: 'none' })

      try {
        uni.showLoading({ title: '查询房屋...' })
        const userInfo = uni.getStorageSync('userInfo')

        const userId = userInfo?.id || userInfo?.userId
        if (!userId) {
          uni.hideLoading()
          return uni.showToast({ title: '未获取到用户信息，请重新登录', icon: 'none' })
        }

        const buildingNo = String(this.form.buildingNo || '').trim()
        const houseNo = String(this.form.houseNo || '')
          .trim()
          .replace(/[室号]$/u, '')

        // ✅ 查询房屋时必须传入 communityId，避免查到其他小区的同名房屋
        const houseInfo = await request({
          url: '/api/house/info',
          method: 'GET',
          params: {
            communityId: this.form.communityId,  // 🔥 增加小区ID参数
            buildingNo,
            houseNo
          }
        })

        // 🔍 调试：打印完整的房屋信息
        console.log('🏠 查询房屋信息 - communityId:', this.form.communityId, 'buildingNo:', buildingNo, 'houseNo:', houseNo)
        console.log('🏠 返回的房屋信息:', JSON.stringify(houseInfo, null, 2))

        // 尝试多种可能的字段名提取 houseId
        const houseId = houseInfo?.id ?? houseInfo?.houseId ?? houseInfo?.data?.id ?? houseInfo?.data?.houseId

        console.log('🏠 提取的 houseId:', houseId)

        if (!houseId) {
          uni.hideLoading()
          console.error('❌ 未能从返回数据中提取 houseId')
          return uni.showToast({ title: '未找到对应房屋，请检查楼栋号和房屋号', icon: 'none' })
        }

        // ✅ 检查房屋是否已被绑定
        if (houseInfo.bindStatus === 1) {
          uni.hideLoading()
          return uni.showModal({
            title: '房屋已被绑定',
            content: `该房屋（${buildingNo} ${houseNo}室）已被其他用户绑定，如有疑问请联系物业管理员。`,
            showCancel: false
          })
        }

        uni.showLoading({ title: '提交中...' })
        await request({
          url: '/api/house/bind',
          method: 'POST',
          params: {
            userId,
            houseId,
            type: this.form.type
          }
        })

        uni.hideLoading()
        uni.showModal({
          title: '提交成功',
          content: '您的绑定申请已提交，请耐心等待管理员审核。',
          showCancel: false,
          success: () => {
            uni.navigateBack()
          }
        })
      } catch (e) {
        uni.hideLoading()
        uni.showToast({ title: '提交失败：' + (e.message || '请重试'), icon: 'none' })
      }
    }
  }
}
</script>

<style scoped>
.container {
  padding: 40rpx;
  background-color: #f5f7fa;
  min-height: 100vh;
}

.header {
  margin-bottom: 50rpx;
}

.title {
  font-size: 40rpx;
  font-weight: bold;
  color: #333;
  display: block;
  margin-bottom: 10rpx;
}

.sub-title {
  font-size: 26rpx;
  color: #999;
}

.form-group {
  background: white;
  border-radius: 20rpx;
  padding: 0 30rpx;
  box-shadow: 0 4rpx 20rpx rgba(0,0,0,0.03);
  margin-bottom: 50rpx;
}

.form-item {
  padding: 36rpx 0;
  border-bottom: 1rpx solid #f5f5f5;
  display: flex;
  align-items: center;
}

.form-item:last-child {
  border-bottom: none;
}

.label {
  width: 160rpx;
  font-size: 30rpx;
  color: #333;
  font-weight: 500;
}

.input, .picker-value {
  flex: 1;
  font-size: 30rpx;
  color: #333;
}

.placeholder {
  color: #ccc;
}

.submit-btn {
  background: #2D81FF;
  color: white;
  border-radius: 50rpx;
  height: 90rpx;
  line-height: 90rpx;
  font-size: 32rpx;
  font-weight: bold;
  box-shadow: 0 8rpx 20rpx rgba(45, 129, 255, 0.3);
}

.submit-btn:active {
  transform: scale(0.98);
}

.tips {
  margin-top: 50rpx;
  padding: 30rpx;
}

.tips-title {
  font-size: 26rpx;
  color: #666;
  font-weight: bold;
  display: block;
  margin-bottom: 10rpx;
}

.tips-text {
  font-size: 24rpx;
  color: #999;
  display: block;
  line-height: 1.6;
  margin-bottom: 6rpx;
}
</style>
