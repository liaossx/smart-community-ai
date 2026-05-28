<template>
  <view class="page">
    <view class="bg-shape bg-shape-left"></view>
    <view class="bg-shape bg-shape-right"></view>
    <view class="bg-shape bg-shape-top"></view>

    <view class="login-shell">
      <view class="brand-dot">
        <text class="brand-dot-text">社区</text>
      </view>

      <view class="login-header">
        <text class="login-title">欢迎回来！</text>
        <text class="login-subtitle">用户登录</text>
      </view>

      <view class="form-area">
        <view class="field-block" :class="{ active: focusField === 'username' }">
          <text class="field-label">用户名</text>
          <input
            v-model="form.username"
            class="field-input"
            placeholder="请输入用户名"
            placeholder-class="placeholder-style"
            @focus="focusField = 'username'"
            @blur="focusField = ''"
          />
        </view>

        <view class="field-block" :class="{ active: focusField === 'password' }">
          <view class="field-head">
            <text class="field-label">密码</text>
            <text class="field-action" @click="showPassword = !showPassword">
              {{ showPassword ? '隐藏' : '显示' }}
            </text>
          </view>
          <input
            v-model="form.password"
            class="field-input"
            :password="!showPassword"
            :type="showPassword ? 'text' : 'password'"
            placeholder="请输入密码"
            placeholder-class="placeholder-style"
            @focus="focusField = 'password'"
            @blur="focusField = ''"
          />
        </view>

        <button
          class="login-btn"
          :class="{ disabled: !canSubmit || loading }"
          :disabled="!canSubmit || loading"
          @click="handleLogin"
        >
          {{ loading ? '登录中...' : '登录' }}
        </button>
      </view>

      <view class="footer-links">
        <text class="footer-link" @click="handleForgotPassword">忘记密码？</text>
        <text class="footer-link footer-link-strong" @click="goToRegister">立即注册</text>
      </view>
    </view>
  </view>
</template>

<script>
import request from '@/utils/request'

export default {
  data() {
    return {
      form: {
        username: '',
        password: ''
      },
      focusField: '',
      showPassword: false,
      loading: false
    }
  },
  computed: {
    canSubmit() {
      return Boolean(this.form.username && this.form.password)
    }
  },
  methods: {
    goToRegister() {
      uni.navigateTo({
        url: '/owner/pages/register/register'
      })
    },
    handleForgotPassword() {
      uni.showToast({
        title: '请联系管理员重置密码',
        icon: 'none'
      })
    },
    async handleLogin() {
      if (!this.canSubmit || this.loading) {
        if (!this.form.username || !this.form.password) {
          uni.showToast({ title: '请输入用户名和密码', icon: 'none' })
        }
        return
      }

      this.loading = true

      try {
        const result = await request({
          url: '/api/user/login',
          method: 'POST',
          data: this.form,
          header: {
            'Content-Type': 'application/json'
          }
        })

        let role = ''
        let fullRole = ''

        if (result.token) {
          try {
            const payload = JSON.parse(atob(result.token.split('.')[1]))
            console.log('Token payload:', payload)
            if (payload.role) {
              fullRole = payload.role
              role = payload.role.replace('ROLE_', '').toLowerCase()
            }
          } catch (e) {
            console.log('Token decode failed:', e)
          }
        }

        const userInfo = {
          id: result.userId,
          userId: result.userId,
          username: result.username,
          role,
          fullRole,
          communityId: result.communityId,
          token: result.token
        }

        uni.setStorageSync('userInfo', userInfo)
        uni.setStorageSync('token', result.token)

        console.log('Login result:', result)
        console.log('Stored userInfo:', userInfo)

        uni.showToast({ title: '登录成功', icon: 'success', duration: 1500 })

        setTimeout(() => {
          if (userInfo.role === 'admin' || userInfo.role === 'super_admin') {
            uni.redirectTo({ url: '/admin/pages/admin/dashboard/index' })
          } else if (userInfo.role === 'worker') {
            uni.redirectTo({ url: '/admin/pages/admin/worker-tasks' })
          } else {
            uni.switchTab({ url: '/owner/pages/index/index' })
          }
        }, 1500)
      } catch (err) {
        console.error('登录错误:', err)
        const errorMessage = err?.message || '登录失败，请稍后重试'
        uni.showToast({ title: errorMessage, icon: 'none' })
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.page {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40rpx;
  box-sizing: border-box;
  background: linear-gradient(135deg, #e9ebfb 0%, #d8dcf7 48%, #dfe4ff 100%);
}

.bg-shape {
  position: absolute;
  pointer-events: none;
}

.bg-shape-left {
  left: -220rpx;
  bottom: -240rpx;
  width: 720rpx;
  height: 720rpx;
  border-radius: 46% 54% 58% 42% / 52% 37% 63% 48%;
  background: linear-gradient(180deg, #63c6ff 0%, #3969eb 100%);
}

.bg-shape-right {
  top: -170rpx;
  right: -140rpx;
  width: 960rpx;
  height: 520rpx;
  border-radius: 40% 60% 52% 48% / 47% 44% 56% 53%;
  background: linear-gradient(135deg, #62c6ff 0%, #5664f0 52%, #5458d9 100%);
}

.bg-shape-top {
  top: -300rpx;
  left: -120rpx;
  width: 980rpx;
  height: 520rpx;
  border-radius: 0 0 52% 48%;
  background: rgba(255, 255, 255, 0.46);
}

.login-shell {
  position: relative;
  z-index: 2;
  width: 100%;
  max-width: 760rpx;
  min-height: 1020rpx;
  padding: 52rpx 58rpx 44rpx;
  box-sizing: border-box;
  border-radius: 36rpx;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 24rpx 80rpx rgba(79, 98, 181, 0.16);
  display: flex;
  flex-direction: column;
}

.brand-dot {
  width: 136rpx;
  height: 136rpx;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #6c64ea 0%, #5868e7 100%);
}

.brand-dot-text {
  color: #ffffff;
  font-size: 40rpx;
  font-weight: 600;
}

.login-header {
  margin-top: 78rpx;
}

.login-title {
  display: block;
  font-size: 72rpx;
  line-height: 1.08;
  font-weight: 700;
  color: #5c64df;
}

.login-subtitle {
  display: block;
  margin-top: 18rpx;
  font-size: 28rpx;
  color: #6c73e1;
}

.form-area {
  margin-top: 88rpx;
}

.field-block {
  margin-bottom: 48rpx;
  padding-bottom: 14rpx;
  border-bottom: 2rpx solid rgba(146, 151, 186, 0.28);
  transition: border-color 0.2s ease;
}

.field-block.active {
  border-bottom-color: #6b7cff;
}

.field-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.field-label {
  display: block;
  margin-bottom: 20rpx;
  font-size: 34rpx;
  color: #9c9ca5;
}

.field-action {
  font-size: 24rpx;
  color: #6c73e1;
}

.field-input {
  height: 64rpx;
  font-size: 30rpx;
  color: #3e4674;
}

.placeholder-style {
  color: #c1c3d3;
  font-size: 30rpx;
}

.login-btn {
  width: 210rpx;
  height: 84rpx;
  line-height: 84rpx;
  margin: 54rpx auto 0;
  border: none;
  border-radius: 999rpx;
  background: linear-gradient(90deg, #6c64ea 0%, #56c7f4 100%);
  color: #ffffff;
  font-size: 26rpx;
  font-weight: 600;
  box-shadow: 0 14rpx 32rpx rgba(99, 115, 241, 0.24);
}

.login-btn::after {
  border: none;
}

.login-btn.disabled {
  background: linear-gradient(90deg, #b6b7dc 0%, #cad8e7 100%);
  box-shadow: none;
}

.footer-links {
  margin-top: auto;
  padding-top: 80rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.footer-link {
  font-size: 24rpx;
  color: #6570df;
}

.footer-link-strong {
  font-size: 26rpx;
}
</style>
