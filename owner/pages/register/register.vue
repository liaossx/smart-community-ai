<template>
  <view class="page">
    <view class="bg-shape bg-shape-left"></view>
    <view class="bg-shape bg-shape-right"></view>
    <view class="bg-shape bg-shape-top"></view>

    <view class="register-shell">
      <view class="brand-dot">
        <text class="brand-dot-text">社区</text>
      </view>

      <view class="login-header">
        <text class="login-title">欢迎加入！</text>
        <text class="login-subtitle">用户注册</text>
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

        <view class="field-block" :class="{ active: focusField === 'confirmPassword' }">
          <view class="field-head">
            <text class="field-label">确认密码</text>
            <text class="field-action" @click="showConfirmPassword = !showConfirmPassword">
              {{ showConfirmPassword ? '隐藏' : '显示' }}
            </text>
          </view>
          <input
            v-model="form.confirmPassword"
            class="field-input"
            :password="!showConfirmPassword"
            :type="showConfirmPassword ? 'text' : 'password'"
            placeholder="请再次输入密码"
            placeholder-class="placeholder-style"
            @focus="focusField = 'confirmPassword'"
            @blur="focusField = ''"
          />
        </view>

        <view class="field-block" :class="{ active: focusField === 'phone' }">
          <text class="field-label">手机号</text>
          <input
            v-model="form.phone"
            class="field-input"
            type="number"
            maxlength="11"
            placeholder="请输入手机号"
            placeholder-class="placeholder-style"
            @focus="focusField = 'phone'"
            @blur="focusField = ''"
          />
        </view>

        <view class="field-block" :class="{ active: focusField === 'realName' }">
          <text class="field-label">真实姓名</text>
          <input
            v-model="form.realName"
            class="field-input"
            placeholder="请输入真实姓名"
            placeholder-class="placeholder-style"
            @focus="focusField = 'realName'"
            @blur="focusField = ''"
          />
        </view>

        <view class="field-block" :class="{ active: focusField === 'role' }" @tap="focusField = 'role'">
          <text class="field-label">注册身份</text>
          <picker
            class="role-picker"
            :range="roleOptions"
            range-key="label"
            :value="roleIndex"
            @change="handleRoleChange"
          >
            <view class="picker-value">
              <text class="picker-text">{{ currentRoleLabel }}</text>
              <text class="picker-arrow">v</text>
            </view>
          </picker>
        </view>

        <text class="role-tip">
          业主账号注册后可直接登录，工作人员和管理员账号提交后需后台审核。
        </text>

        <button
          class="submit-btn"
          :class="{ disabled: !canSubmit || loading }"
          :disabled="!canSubmit || loading"
          @click="handleRegister"
        >
          {{ loading ? '注册中...' : '立即注册' }}
        </button>
      </view>

      <view class="footer-links">
        <text class="footer-link footer-link-strong" @click="goToLogin">已有账号？去登录</text>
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
        password: '',
        confirmPassword: '',
        phone: '',
        realName: '',
        role: 'owner'
      },
      roleOptions: [
        { label: '业主', value: 'owner' },
        { label: '工作人员', value: 'worker' },
        { label: '管理员', value: 'admin' }
      ],
      roleIndex: 0,
      focusField: '',
      showPassword: false,
      showConfirmPassword: false,
      loading: false
    }
  },
  computed: {
    canSubmit() {
      return Boolean(
        this.form.username &&
          this.form.password &&
          this.form.confirmPassword &&
          this.form.phone &&
          this.form.realName
      )
    },
    currentRoleLabel() {
      const found = this.roleOptions.find(item => item.value === this.form.role)
      return found ? found.label : '业主'
    }
  },
  methods: {
    validateForm() {
      if (!this.form.username.trim()) {
        uni.showToast({ title: '请输入用户名', icon: 'none' })
        return false
      }
      if (!this.form.password) {
        uni.showToast({ title: '请输入密码', icon: 'none' })
        return false
      }
      if (this.form.password.length < 6) {
        uni.showToast({ title: '密码长度至少 6 位', icon: 'none' })
        return false
      }
      if (!this.form.confirmPassword) {
        uni.showToast({ title: '请再次输入密码', icon: 'none' })
        return false
      }
      if (this.form.password !== this.form.confirmPassword) {
        uni.showToast({ title: '两次输入的密码不一致', icon: 'none' })
        return false
      }
      if (!this.form.phone) {
        uni.showToast({ title: '请输入手机号', icon: 'none' })
        return false
      }
      if (!/^1[3-9]\d{9}$/.test(this.form.phone)) {
        uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
        return false
      }
      if (!this.form.realName.trim()) {
        uni.showToast({ title: '请输入真实姓名', icon: 'none' })
        return false
      }
      return true
    },

    handleRoleChange(e) {
      const idx = Number(e?.detail?.value ?? 0)
      this.roleIndex = Number.isNaN(idx) ? 0 : idx
      this.form.role = this.roleOptions[this.roleIndex]?.value || 'owner'
      this.focusField = ''
    },

    async handleRegister() {
      if (!this.validateForm() || this.loading) {
        return
      }

      this.loading = true

      try {
        const role = this.form.role || 'owner'
        await request({
          url: '/api/user/register',
          method: 'POST',
          data: {
            username: this.form.username.trim(),
            password: this.form.password,
            phone: this.form.phone,
            realName: this.form.realName.trim(),
            role
          }
        })

        const successText = role === 'owner' ? '注册成功' : '已提交审核'
        uni.showToast({ title: successText, icon: 'success' })

        setTimeout(() => {
          this.goToLogin()
        }, 1500)
      } catch (err) {
        const errorMessage = err?.message || '注册失败，请稍后重试'
        uni.showToast({
          title: errorMessage,
          icon: 'none'
        })
      } finally {
        this.loading = false
      }
    },

    goToLogin() {
      const pages = getCurrentPages()
      if (pages.length > 1) {
        uni.navigateBack({
          delta: 1
        })
        return
      }

      uni.redirectTo({
        url: '/owner/pages/login/login'
      })
    }
  }
}
</script>

<style scoped>
.page {
  position: relative;
  min-height: 100vh;
  overflow: hidden;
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

.register-shell {
  position: relative;
  z-index: 2;
  width: 100%;
  max-width: 760rpx;
  margin: 0 auto;
  padding: 52rpx 58rpx 44rpx;
  box-sizing: border-box;
  border-radius: 36rpx;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 24rpx 80rpx rgba(79, 98, 181, 0.16);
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
  margin-top: 72rpx;
}

.field-block {
  margin-bottom: 40rpx;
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
  width: 100%;
  height: 64rpx;
  font-size: 30rpx;
  color: #3e4674;
}

.placeholder-style {
  color: #c1c3d3;
  font-size: 30rpx;
}

.role-picker {
  display: block;
}

.picker-value {
  height: 64rpx;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.picker-text {
  font-size: 30rpx;
  color: #3e4674;
}

.picker-arrow {
  font-size: 24rpx;
  color: #6c73e1;
}

.role-tip {
  display: block;
  margin-top: -8rpx;
  color: #8e93bc;
  font-size: 24rpx;
  line-height: 1.7;
}

.submit-btn {
  width: 240rpx;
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

.submit-btn::after {
  border: none;
}

.submit-btn.disabled {
  background: linear-gradient(90deg, #b6b7dc 0%, #cad8e7 100%);
  box-shadow: none;
}

.footer-links {
  padding-top: 52rpx;
  display: flex;
  align-items: center;
  justify-content: center;
}

.footer-link {
  font-size: 26rpx;
  color: #6570df;
}

.footer-link-strong {
  font-weight: 600;
}
</style>
