# 业主端改造对比

## 改造目标
将业主端对齐管理员端的结构和样式，实现全面统一的设计语言。

## 设计改进

### 1. 顶部导航栏
**改造前：**
- 简单的渐变卡片
- 信息混杂在一起
- 缺少专业感

**改造后：**
- 独立的顶部导航栏
- 品牌信息、用户信息、操作按钮分离
- 与管理员端一致的设计

### 2. 欢迎区域
**改造前：**
```
┌─────────────────────────────────────┐
│ 您好，用户名                         │
│ 社区服务实时在线                     │
│ 业主账号                    🔔 [退出]│
└─────────────────────────────────────┘
```

**改造后：**
```
┌─────────────────────────────────────┐
│ 智慧社区          🔔 [头像] 用户名 [退出]│
│ 业主服务平台                         │
└─────────────────────────────────────┘

┌─────────────────────────────────────┐
│ 您好，用户名                    🏠  │
│ 社区服务实时在线，为您提供便捷服务   │
└─────────────────────────────────────┘
```

### 3. 公告列表
**改造前：**
- 简单的白色背景
- 标题直接显示

**改造后：**
- 面板卡片设计（panel-card）
- 带有标题栏和边框
- 统一的阴影效果
- 更清晰的层级结构

### 4. 快捷入口
**改造前：**
```
┌──────┐ ┌──────┐
│ 修   │ │ 费   │
│在线  │ │费用  │
│报修  │ │缴纳  │
└──────┘ └──────┘
```

**改造后：**
```
┌──────┐ ┌──────┐ ┌──────┐
│ 🔧  │ │ 💰  │ │ 👤  │
│在线  │ │费用  │ │访客  │
│报修  │ │缴纳  │ │登记  │
└──────┘ └──────┘ └──────┘
```

### 5. 配色方案
**改造前：**
- 鲜艳的蓝色渐变 (#5ba8ff, #386bff)
- 简单的白色卡片

**改造后：**
- 专业的蓝灰色调
- 渐变背景 (#f8fbff → #eef4fa)
- 统一的边框色 (#e4ecf4)
- 柔和的阴影效果

## 核心样式统一

### Panel Card（面板卡片）
```css
.panel-card {
  background: #ffffff;
  border: 1rpx solid #e4ecf4;
  border-radius: 28rpx;
  box-shadow: 0 18rpx 36rpx rgba(23, 49, 78, 0.08);
}
```

### Panel Header（面板标题）
```css
.panel-header {
  min-height: 72rpx;
  padding: 0 30rpx;
  border-bottom: 1rpx solid #edf3f8;
}

.panel-title {
  font-size: 20rpx;
  color: #6c7f94;
  letter-spacing: 1rpx;
  font-weight: 600;
}
```

### 导航栏
```css
.top-navbar {
  min-height: 88rpx;
  background: #ffffff;
  border-bottom: 1rpx solid #e8eef6;
}
```

## 下一步改造计划

### 第一阶段：核心页面
1. ✅ 首页 (index.vue)
2. 公告列表 (notice/list.vue)
3. 公告详情 (notice/detail.vue)
4. 个人中心 (mine/index.vue)

### 第二阶段：服务页面
5. 在线报修 (repair/repair.vue)
6. 费用缴纳 (communityService/pay-fee.vue)
7. 访客登记 (communityService/visitor-apply.vue)
8. 投诉建议 (communityService/complaint.vue)
9. 社区活动 (communityService/activity-list.vue)

### 第三阶段：其他页面
10. 停车管理相关页面
11. 话题讨论相关页面
12. 个人资料页面

## 技术实现

### 共享组件
考虑创建共享组件：
- `owner-navbar.vue` - 业主端导航栏
- `panel-card.vue` - 面板卡片组件
- `empty-state.vue` - 空状态组件

### 样式变量
建议在 `uni.scss` 中定义统一的设计变量：
```scss
// 颜色
$primary-color: #2c74ff;
$text-primary: #19324a;
$text-secondary: #6c7f94;
$border-color: #e4ecf4;
$bg-gradient-start: #f8fbff;
$bg-gradient-end: #eef4fa;

// 圆角
$border-radius-lg: 28rpx;
$border-radius-md: 22rpx;
$border-radius-sm: 12rpx;

// 阴影
$shadow-card: 0 18rpx 36rpx rgba(23, 49, 78, 0.08);
```

## 预期效果

改造后的业主端将：
1. 与管理员端保持一致的视觉风格
2. 提升专业感和品质感
3. 改善用户体验和可读性
4. 统一的设计语言，降低维护成本
