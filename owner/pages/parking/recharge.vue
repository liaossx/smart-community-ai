<template>
  <view class="page">

    <!-- 余额卡片 -->
    <view class="balance-card">
      <text class="title">账户余额</text>
      <text class="amount">{{ balance }} 元</text>
    </view>

    <!-- 快捷充值 -->
    <view class="section">
      <text class="section-title">快捷充值</text>

      <view class="amount-list">
        <view
          v-for="item in presetAmounts"
          :key="item"
          class="amount-item"
          :class="{ active: selectedAmount === item }"
          @click="selectAmount(item)"
        >
          {{ item }} 元
        </view>
      </view>
    </view>

    <!-- 自定义金额 -->
    <view class="section">
      <text class="section-title">自定义金额</text>
      <input
        type="number"
        v-model="customAmount"
        placeholder="请输入充值金额"
        class="amount-input"
      />
    </view>

    <!-- 充值按钮 -->
    <button class="btn primary" @click="doRecharge">
      立即充值
    </button>

  </view>
</template>

<script>
import request from '@/utils/request'

export default {
  data() {
    return {
      balance: 0,
      presetAmounts: [100, 200, 500],
      selectedAmount: null,
      customAmount: ''
    }
  },

  onLoad(options) {
    if (options.balance) {
      this.balance = Number(options.balance)
    }
    this.loadBalance()
  },

  methods: {
    selectAmount(amount) {
      this.selectedAmount = amount
      this.customAmount = ''
    },
    
    // 监听输入框
    onInput(e) {
      this.selectedAmount = null
    },

    // 查询余额
    async loadBalance() {
      try {
        const res = await request({
          url: '/api/parking/account/balance',
          method: 'GET'
        })
        // 兼容处理：可能返回数字或对象
        if (typeof res === 'number') {
          this.balance = res
        } else if (res && typeof res.data === 'number') {
          this.balance = res.data
        }
      } catch (e) {
        console.error('获取余额失败', e)
      }
    },

    // 充值
    async doRecharge() {
      let amount = this.selectedAmount
      if (!amount && this.customAmount) {
        amount = Number(this.customAmount)
      }

      if (!amount || amount <= 0) {
        uni.showToast({ title: '请输入正确金额', icon: 'none' })
        return
      }

      try {
        uni.showLoading({ title: '充值中...' })
        // 调用充值接口
        await request('/api/parking/account/recharge', { 
          amount,
          userId: uni.getStorageSync('userInfo').id || uni.getStorageSync('userInfo').userId
        }, 'POST')

        uni.hideLoading()
        // 充值成功提示
        uni.showToast({ title: '充值成功', icon: 'success' })

        // 重置选择
        this.selectedAmount = null
        this.customAmount = ''

        // 立即刷新余额
        this.loadBalance()

      } catch (e) {
        uni.hideLoading()
        console.error('充值失败:', e)
        uni.showToast({ title: '充值失败', icon: 'none' })
      }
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

.balance-card {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 12px;
  padding: 24px;
  color: #fff;
  margin-bottom: 32px;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.25);
}

.balance-card .title {
  font-size: 14px;
  opacity: 0.9;
  font-weight: 500;
  letter-spacing: 0.2px;
}

.balance-card .amount {
  font-size: 28px;
  font-weight: 700;
  margin-top: 8px;
  letter-spacing: 0.3px;
}

.section {
  margin-bottom: 32px;
}

.section-title {
  font-size: 16px;
  margin-bottom: 16px;
  display: block;
  font-weight: 700;
  color: #1f2937;
  letter-spacing: 0.3px;
}

.amount-list {
  display: flex;
  gap: 12px;
}

.amount-item {
  flex: 1;
  text-align: center;
  padding: 16px 12px;
  border-radius: 10px;
  border: 1.5px solid #e2e8f0;
  font-size: 14px;
  font-weight: 600;
  color: #1f2937;
  cursor: pointer;
  transition: all 0.25s ease;
  background: #f8fafc;
}

.amount-item:hover {
  border-color: #cbd5e1;
  background: #f1f5f9;
}

.amount-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border-color: #667eea;
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.amount-input {
  border: 1.5px solid #e2e8f0;
  border-radius: 10px;
  padding: 12px 16px;
  font-size: 14px;
  color: #1f2937;
  background: #f8fafc;
  width: 100%;
  box-sizing: border-box;
  transition: all 0.25s ease;
  font-weight: 500;
}

.amount-input:hover {
  border-color: #cbd5e1;
  background: #f1f5f9;
}

.amount-input:focus {
  border-color: #667eea;
  background: #f0f4ff;
  outline: none;
  box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
}

.btn.primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  margin-top: 32px;
  width: 100%;
  height: 48px;
  border-radius: 10px;
  border: none;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(102, 126, 234, 0.25);
  letter-spacing: 0.3px;
}

.btn.primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(102, 126, 234, 0.35);
}

.btn.primary:active {
  transform: translateY(0);
  box-shadow: 0 2px 8px rgba(102, 126, 234, 0.2);
}
</style>