# 育种科研项目申报系统 - 前端重构实施计划

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将前端页面重构为具有高级感的科技绿主题设计，包括登录页、注册页、首页仪表盘和所有管理页面

**Architecture:** 基于 Vue 3 + Vite + Pinia，使用 CSS 变量管理主题色，采用组件化设计

**Tech Stack:** Vue 3, Vite, Pinia, Vue Router, Axios

---

## 文件结构

### 需要修改的文件

| 文件 | 职责 |
|------|------|
| `frontend/src/assets/main.css` | 全局CSS变量和基础样式 |
| `frontend/src/App.vue` | 主布局（侧边栏+内容区） |
| `frontend/src/views/Login.vue` | 登录页 |
| `frontend/src/views/Register.vue` | 注册页 |
| `frontend/src/views/Dashboard.vue` | 首页仪表盘 |
| `frontend/src/views/Projects.vue` | 项目管理页 |
| `frontend/src/views/Scenes.vue` | 场景管理页 |
| `frontend/src/views/Equipment.vue` | 设备管理页 |
| `frontend/src/views/Data.vue` | 数据管理页 |
| `frontend/src/views/AIModels.vue` | AI模型页 |
| `frontend/src/views/Budget.vue` | 预算管理页 |
| `frontend/src/views/Reviews.vue` | 审核管理页 |
| `frontend/src/views/LLMConfigs.vue` | LLM配置页 |

---

## Chunk 1: 基础样式系统

### Task 1: 创建CSS变量主题系统

**Files:**
- Modify: `frontend/src/assets/main.css`

- [ ] **Step 1: 更新 main.css 添加完整CSS变量**

```css
/* 全局重置和基础样式 */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

:root {
  /* 主色调 - 科技绿 */
  --primary-color: #14b8a6;
  --primary-dark: #0f766e;
  --primary-light: #5eead4;

  /* 渐变色 */
  --gradient-primary: linear-gradient(135deg, #14b8a6, #10b981);
  --gradient-card: linear-gradient(135deg, #134e4a, #0f766e);

  /* 背景色 */
  --bg-darkest: #0f172a;
  --bg-dark: #1e293b;
  --bg-sidebar: #134e4a;
  --bg-card: #1e293b;
  --bg-input: rgba(15, 23, 42, 0.6);

  /* 边框 */
  --border-color: rgba(255, 255, 255, 0.1);
  --border-primary: rgba(20, 184, 166, 0.3);

  /* 文字色 */
  --text-primary: #ffffff;
  --text-secondary: rgba(255, 255, 255, 0.7);
  --text-muted: rgba(255, 255, 255, 0.5);
  --text-label: #5eead4;

  /* 功能色 */
  --success: #10b981;
  --warning: #f59e0b;
  --error: #f87171;
  --info: #3b82f6;

  /* 间距 */
  --space-xs: 4px;
  --space-sm: 8px;
  --space-md: 12px;
  --space-lg: 16px;
  --space-xl: 20px;
  --space-2xl: 24px;
  --space-3xl: 32px;

  /* 圆角 */
  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-xl: 16px;
  --radius-full: 20px;

  /* 阴影 */
  --shadow-sm: 0 2px 4px rgba(0, 0, 0, 0.1);
  --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.2);
  --shadow-lg: 0 12px 32px rgba(0, 0, 0, 0.3);
  --shadow-glow: 0 4px 14px rgba(20, 184, 166, 0.4);

  /* 过渡 */
  --transition-fast: 0.15s ease;
  --transition-normal: 0.2s ease;
  --transition-slow: 0.3s ease;

  /* 侧边栏 */
  --sidebar-width: 220px;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background-color: var(--bg-darkest);
  color: var(--text-primary);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

a {
  color: var(--primary-color);
  text-decoration: none;
}

a:hover {
  color: var(--primary-light);
}

button {
  cursor: pointer;
  font-family: inherit;
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: var(--bg-darkest);
}

::-webkit-scrollbar-thumb {
  background: var(--border-color);
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: var(--text-muted);
}

/* 通用按钮样式 */
.btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-sm);
  padding: var(--space-md) var(--space-lg);
  border-radius: var(--radius-md);
  font-size: 14px;
  font-weight: 500;
  transition: all var(--transition-normal);
  border: none;
  cursor: pointer;
}

.btn-primary {
  background: var(--gradient-primary);
  color: white;
  box-shadow: var(--shadow-glow);
}

.btn-primary:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 20px rgba(20, 184, 166, 0.5);
}

.btn-secondary {
  background: transparent;
  border: 2px solid var(--border-primary);
  color: var(--text-label);
}

.btn-secondary:hover {
  background: rgba(20, 184, 166, 0.1);
}

/* 通用卡片样式 */
.card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: var(--space-xl);
  transition: all var(--transition-normal);
}

.card:hover {
  border-color: var(--border-primary);
}

/* 状态标签 */
.status-tag {
  display: inline-block;
  padding: 4px 10px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 500;
}

.status-tag.success {
  background: rgba(16, 185, 129, 0.15);
  color: var(--success);
}

.status-tag.warning {
  background: rgba(245, 158, 11, 0.15);
  color: var(--warning);
}

.status-tag.error {
  background: rgba(248, 113, 113, 0.15);
  color: var(--error);
}

.status-tag.info {
  background: rgba(59, 130, 246, 0.15);
  color: var(--info);
}

.status-tag.default {
  background: rgba(148, 163, 184, 0.15);
  color: #94a3b8;
}

/* 页面容器 */
.page-container {
  padding: var(--space-3xl);
  max-width: 1400px;
  margin: 0 auto;
}

/* 页面标题 */
.page-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: var(--space-lg);
}

.page-subtitle {
  font-size: 14px;
  color: var(--text-muted);
  margin-bottom: var(--space-xl);
}

/* 表格样式 */
.data-table {
  width: 100%;
  border-collapse: collapse;
}

.data-table th,
.data-table td {
  padding: var(--space-md) var(--space-lg);
  text-align: left;
  border-bottom: 1px solid var(--border-color);
}

.data-table th {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.data-table td {
  font-size: 14px;
  color: var(--text-secondary);
}

.data-table tr:hover td {
  background: rgba(255, 255, 255, 0.02);
}

/* 输入框样式 */
.form-input {
  width: 100%;
  padding: 14px 16px;
  background: var(--bg-input);
  border: 2px solid transparent;
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: 14px;
  transition: all var(--transition-normal);
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.2);
}

.form-input:focus {
  outline: none;
  border-color: var(--primary-color);
}

.form-input::placeholder {
  color: var(--text-muted);
}

/* 表单组 */
.form-group {
  margin-bottom: var(--space-lg);
}

.form-label {
  display: block;
  font-size: 13px;
  color: var(--text-label);
  margin-bottom: var(--space-sm);
}

.form-label .required {
  color: var(--error);
  margin-left: 2px;
}
```

- [ ] **Step 2: 提交更改**

```bash
cd frontend
git add src/assets/main.css
git commit -m "feat: 添加CSS变量主题系统和通用组件样式"
```

---

## Chunk 2: 主布局重构

### Task 2: 更新 App.vue 侧边栏样式

**Files:**
- Modify: `frontend/src/App.vue:1-297`

- [ ] **Step 1: 更新 App.vue 模板和样式**

```vue
<template>
  <div id="app" :class="{ 'has-sidebar': showSidebar }">
    <!-- Login/Register pages without sidebar -->
    <router-view v-if="!showSidebar" />

    <!-- Main layout with sidebar -->
    <div v-else class="main-layout">
      <!-- Sidebar -->
      <aside class="sidebar">
        <div class="sidebar-header">
          <div class="logo">
            <div class="logo-icon">🌾</div>
            <div class="logo-text">
              <div class="logo-name">智慧育种</div>
              <div class="logo-subtitle">科研申报平台</div>
            </div>
          </div>
        </div>

        <nav class="sidebar-nav">
          <router-link
            v-for="item in navItems"
            :key="item.path"
            :to="item.path"
            class="nav-item"
            :class="{ active: isActive(item.path) }"
          >
            <span class="nav-icon">{{ item.icon }}</span>
            <span class="nav-text">{{ item.name }}</span>
          </router-link>
        </nav>

        <div class="sidebar-footer">
          <div class="user-info">
            <div class="user-avatar">{{ userInitial }}</div>
            <div class="user-details">
              <div class="user-name">{{ authStore.user?.username }}</div>
              <div class="user-role">{{ userRole }}</div>
            </div>
          </div>
          <button @click="handleLogout" class="logout-btn" title="退出登录">
            <span>🚪</span>
          </button>
        </div>
      </aside>

      <!-- Main content -->
      <main class="main-content">
        <router-view />
      </main>
    </div>
  </div>
</template>
```

更新 `<style>` 部分，替换为新的样式（保持 `<script setup>` 不变）:

```css
<style>
:root {
  --primary-color: #14b8a6;
  --primary-dark: #0f766e;
  --primary-light: #5eead4;
  --gradient-primary: linear-gradient(135deg, #14b8a6, #10b981);
  --gradient-card: linear-gradient(135deg, #134e4a, #0f766e);
  --bg-darkest: #0f172a;
  --bg-dark: #1e293b;
  --bg-sidebar: #134e4a;
  --bg-card: #1e293b;
  --bg-input: rgba(15, 23, 42, 0.6);
  --border-color: rgba(255, 255, 255, 0.1);
  --border-primary: rgba(20, 184, 166, 0.3);
  --text-primary: #ffffff;
  --text-secondary: rgba(255, 255, 255, 0.7);
  --text-muted: rgba(255, 255, 255, 0.5);
  --text-label: #5eead4;
  --success: #10b981;
  --warning: #f59e0b;
  --error: #f87171;
  --danger-color: #ef4444;
  --sidebar-width: 220px;
  --space-sm: 8px;
  --space-md: 12px;
  --space-lg: 16px;
  --space-xl: 20px;
  --space-2xl: 24px;
  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-xl: 16px;
  --radius-full: 20px;
  --shadow-sm: 0 2px 4px rgba(0, 0, 0, 0.1);
  --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.2);
  --shadow-lg: 0 12px 32px rgba(0, 0, 0, 0.3);
  --shadow-glow: 0 4px 14px rgba(20, 184, 166, 0.4);
  --transition-fast: 0.15s ease;
  --transition-normal: 0.2s ease;
  --transition-slow: 0.3s ease;
}

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
  background-color: var(--bg-darkest);
  color: var(--text-primary);
  -webkit-font-smoothing: antialiased;
}

#app {
  min-height: 100vh;
}

.main-layout {
  display: flex;
  min-height: 100vh;
}

/* Sidebar - 左侧完整导航 */
.sidebar {
  width: var(--sidebar-width);
  background: var(--bg-sidebar);
  display: flex;
  flex-direction: column;
  position: fixed;
  height: 100vh;
  left: 0;
  top: 0;
  z-index: 100;
}

.sidebar-header {
  padding: var(--space-xl);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.logo {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.logo-icon {
  width: 40px;
  height: 40px;
  background: var(--gradient-primary);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
}

.logo-text {
  display: flex;
  flex-direction: column;
}

.logo-name {
  font-weight: 600;
  font-size: 15px;
  color: var(--text-primary);
}

.logo-subtitle {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.5);
}

.sidebar-nav {
  flex: 1;
  padding: var(--space-lg) var(--space-sm);
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: var(--space-xs);
}

.nav-item {
  display: flex;
  align-items: center;
  gap: var(--space-md);
  padding: 10px var(--space-md);
  border-radius: 0 var(--radius-md) var(--radius-md) 0;
  color: rgba(255, 255, 255, 0.7);
  text-decoration: none;
  font-size: 13px;
  transition: all var(--transition-fast);
  border-left: 3px solid transparent;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.05);
  color: var(--text-primary);
}

.nav-item.active {
  background: rgba(20, 184, 166, 0.15);
  color: var(--primary-color);
  border-left-color: var(--primary-color);
}

.nav-icon {
  font-size: 16px;
  width: 20px;
  text-align: center;
}

.nav-text {
  font-weight: 500;
}

.sidebar-footer {
  padding: var(--space-lg);
  border-top: 1px solid rgba(255, 255, 255, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.user-info {
  display: flex;
  align-items: center;
  gap: var(--space-md);
}

.user-avatar {
  width: 40px;
  height: 40px;
  background: var(--gradient-primary);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  color: white;
  font-size: 16px;
}

.user-details {
  display: flex;
  flex-direction: column;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.user-role {
  font-size: 12px;
  color: var(--text-muted);
}

.logout-btn {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-md);
  border: none;
  background: transparent;
  color: var(--text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  transition: all var(--transition-normal);
}

.logout-btn:hover {
  background: var(--danger-color);
  color: white;
}

/* Main content */
.main-content {
  flex: 1;
  margin-left: var(--sidebar-width);
  min-height: 100vh;
  background: var(--bg-darkest);
}

/* Scrollbar */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: var(--bg-darkest);
}

::-webkit-scrollbar-thumb {
  background: var(--border-color);
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: var(--text-muted);
}
</style>
```

- [ ] **Step 2: 提交更改**

```bash
cd frontend
git add src/App.vue
git commit -m "refactor: 重构侧边栏为左侧完整导航样式"
```

---

## Chunk 3: 登录注册页

### Task 3: 更新 Login.vue 为深色科技风

**Files:**
- Modify: `frontend/src/views/Login.vue`

- [ ] **Step 1: 更新 Login.vue 模板和样式**

替换 `<template>` 内容:
```vue
<template>
  <div class="login-page">
    <div class="login-background">
      <div class="bg-gradient"></div>
      <div class="bg-pattern"></div>
    </div>

    <div class="login-container">
      <div class="login-card">
        <div class="login-header">
          <div class="login-logo">
            <span class="logo-icon">🌾</span>
          </div>
          <h1 class="login-title">智慧育种平台</h1>
          <p class="login-subtitle">AI驱动的农业科研申报系统</p>
        </div>

        <form @submit.prevent="handleLogin" class="login-form">
          <div class="form-group">
            <label for="username" class="form-label">
              用户名 <span class="required">*</span>
            </label>
            <input
              id="username"
              v-model="form.username"
              type="text"
              class="form-input"
              placeholder="请输入用户名"
              required
            />
          </div>

          <div class="form-group">
            <label for="password" class="form-label">
              密码 <span class="required">*</span>
            </label>
            <input
              id="password"
              v-model="form.password"
              type="password"
              class="form-input"
              placeholder="请输入密码"
              required
            />
          </div>

          <div v-if="error" class="error-message">
            <span class="error-icon">⚠️</span>
            {{ error }}
          </div>

          <button type="submit" class="submit-btn" :disabled="loading">
            <span v-if="loading" class="loading-spinner"></span>
            {{ loading ? '登录中...' : '立即登录' }}
          </button>
        </form>

        <div class="login-footer">
          <span>还没有账号？</span>
          <router-link to="/register" class="register-link">立即注册</router-link>
        </div>
      </div>

      <div class="login-tips">
        <div class="tip-item">
          <span class="tip-icon">🔒</span>
          <span>安全可靠的企业级数据保护</span>
        </div>
        <div class="tip-item">
          <span class="tip-icon">⚡</span>
          <span>AI辅助申报流程自动化</span>
        </div>
      </div>
    </div>
  </div>
</template>
```

替换 `<style scoped>` 内容:
```css
<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

.login-background {
  position: absolute;
  inset: 0;
  background: linear-gradient(135deg, #0f766e 0%, #14b8a6 50%, #0f766e 100%);
}

.bg-gradient {
  position: absolute;
  inset: 0;
  background: radial-gradient(circle at 30% 20%, rgba(20, 184, 166, 0.3) 0%, transparent 50%),
              radial-gradient(circle at 70% 80%, rgba(16, 185, 129, 0.2) 0%, transparent 50%);
}

.bg-pattern {
  position: absolute;
  inset: 0;
  opacity: 0.03;
  background-image: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='1'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
}

.login-container {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-xl);
}

.login-card {
  width: 400px;
  background: var(--bg-sidebar);
  border-radius: var(--radius-xl);
  border: 1px solid var(--border-primary);
  padding: var(--space-2xl);
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
}

.login-header {
  text-align: center;
  margin-bottom: var(--space-2xl);
}

.login-logo {
  width: 72px;
  height: 72px;
  background: var(--gradient-primary);
  border-radius: var(--radius-xl);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto var(--space-lg);
  box-shadow: 0 8px 24px rgba(20, 184, 166, 0.4);
}

.logo-icon {
  font-size: 36px;
}

.login-title {
  font-size: 22px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-sm);
}

.login-subtitle {
  font-size: 13px;
  color: var(--text-muted);
}

.login-form {
  margin-bottom: var(--space-xl);
}

.form-group {
  margin-bottom: var(--space-lg);
}

.form-label {
  display: block;
  font-size: 13px;
  color: var(--text-label);
  margin-bottom: var(--space-sm);
}

.required {
  color: var(--error);
}

.form-input {
  width: 100%;
  padding: 14px 16px;
  background: var(--bg-input);
  border: 2px solid transparent;
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: 14px;
  transition: all var(--transition-normal);
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.2);
}

.form-input:focus {
  outline: none;
  border-color: var(--primary-color);
}

.form-input::placeholder {
  color: var(--text-muted);
}

.error-message {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  padding: var(--space-md);
  background: rgba(248, 113, 113, 0.1);
  border: 1px solid rgba(248, 113, 113, 0.3);
  border-radius: var(--radius-md);
  color: var(--error);
  font-size: 13px;
  margin-bottom: var(--space-lg);
}

.error-icon {
  font-size: 16px;
}

.submit-btn {
  width: 100%;
  padding: 14px;
  background: var(--gradient-primary);
  color: white;
  border: none;
  border-radius: var(--radius-md);
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: all var(--transition-normal);
  box-shadow: var(--shadow-glow);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-sm);
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 6px 20px rgba(20, 184, 166, 0.5);
}

.submit-btn:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.loading-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.login-footer {
  text-align: center;
  font-size: 14px;
  color: var(--text-secondary);
}

.register-link {
  color: var(--primary-color);
  margin-left: var(--space-sm);
  font-weight: 500;
}

.register-link:hover {
  color: var(--primary-light);
}

.login-tips {
  display: flex;
  gap: var(--space-xl);
}

.tip-item {
  display: flex;
  align-items: center;
  gap: var(--space-sm);
  font-size: 13px;
  color: rgba(255, 255, 255, 0.7);
}

.tip-icon {
  font-size: 16px;
}
</style>
```

- [ ] **Step 2: 提交更改**

```bash
cd frontend
git add src/views/Login.vue
git commit -m "feat: 重构登录页为深色科技风格"
```

---

### Task 4: 更新 Register.vue 为深色科技风

**Files:**
- Modify: `frontend/src/views/Register.vue`

- [ ] **Step 1: 更新 Register.vue 样式（参考Login.vue）**

读取现有 Register.vue 然后更新样式部分:

```css
<style scoped>
/* 使用与 Login.vue 相同的样式结构，只需修改标题和表单字段 */
.register-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

/* ... 使用与 Login.vue 相同的背景样式 ... */

/* 注册表单特定样式 */
.register-card {
  width: 420px;
  /* ... 与 login-card 相同 ... */
}
</style>
```

- [ ] **Step 2: 提交更改**

```bash
cd frontend
git add src/views/Register.vue
git commit -m "feat: 重构注册页为深色科技风格"
```

---

## Chunk 4: 首页仪表盘

### Task 5: 更新 Dashboard.vue 使用新设计风格

**Files:**
- Modify: `frontend/src/views/Dashboard.vue`

- [ ] **Step 1: 更新统计卡片为渐变背景样式**

在现有样式基础上更新:

```css
/* 统计卡片 - 渐变背景 */
.stat-card {
  background: var(--gradient-card);
  border: 1px solid var(--border-primary);
  border-radius: var(--radius-xl);
  padding: var(--space-xl);
  display: flex;
  align-items: center;
  gap: var(--space-lg);
  transition: all var(--transition-normal);
}

.stat-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-lg);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  background: rgba(255, 255, 255, 0.15);
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
}

.stat-label {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.7);
  margin-top: 2px;
}

/* 列表项 - 带进度条 */
.project-card {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  padding: var(--space-lg);
  transition: all var(--transition-normal);
}

.project-card:hover {
  border-color: var(--border-primary);
}

.project-progress {
  height: 6px;
  background: rgba(255, 255, 255, 0.1);
  border-radius: 3px;
  margin-top: var(--space-md);
  overflow: hidden;
}

.project-progress-fill {
  height: 100%;
  background: var(--gradient-primary);
  border-radius: 3px;
  transition: width var(--transition-slow);
}
```

- [ ] **Step 2: 提交更改**

```bash
cd frontend
git add src/views/Dashboard.vue
git commit -m "feat: 重构Dashboard为渐变卡片+进度条风格"
```

---

## Chunk 5: 管理页面

### Task 6: 统一更新 Projects.vue ~ LLMConfigs.vue 页面样式

**Files:**
- Modify: `frontend/src/views/Projects.vue`
- Modify: `frontend/src/views/Scenes.vue`
- Modify: `frontend/src/views/Equipment.vue`
- Modify: `frontend/src/views/Data.vue`
- Modify: `frontend/src/views/AIModels.vue`
- Modify: `frontend/src/views/Budget.vue`
- Modify: `frontend/src/views/Reviews.vue`
- Modify: `frontend/src/views/LLMConfigs.vue`

- [ ] **Step 1: 更新 Projects.vue**

主要更新内容:
- 页面头部样式
- 搜索框和按钮样式
- 表格样式
- 分页组件样式
- 状态标签样式

```css
/* 页面头部 */
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: var(--space-xl);
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
}

/* 操作栏 */
.toolbar {
  display: flex;
  gap: var(--space-md);
  margin-bottom: var(--space-xl);
}

.search-input {
  flex: 1;
  max-width: 300px;
  padding: 10px 16px;
  padding-left: 40px;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  color: var(--text-primary);
  font-size: 14px;
}

.search-input:focus {
  outline: none;
  border-color: var(--primary-color);
}

/* 表格容器 */
.table-container {
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-lg);
  overflow: hidden;
}

/* 分页 */
.pagination {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: var(--space-lg);
  border-top: 1px solid var(--border-color);
}

.pagination-info {
  font-size: 13px;
  color: var(--text-muted);
}

.pagination-buttons {
  display: flex;
  gap: var(--space-sm);
}

.page-btn {
  padding: 8px 14px;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  transition: all var(--transition-normal);
}

.page-btn:hover:not(:disabled) {
  border-color: var(--primary-color);
  color: var(--primary-color);
}

.page-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.page-btn.active {
  background: var(--primary-color);
  border-color: var(--primary-color);
  color: white;
}
```

- [ ] **Step 2: 对其他页面重复类似更新**

每个页面大约需要 15-20 分钟更新:

```bash
# 依次提交每个页面的更新
cd frontend
git add src/views/Projects.vue
git commit -m "feat: 重构Projects页面样式"

git add src/views/Scenes.vue
git commit -m "feat: 重构Scenes页面样式"

# 继续其他页面...
```

---

## 执行说明

1. **顺序执行**: 按 Chunk 顺序执行，每个 Task 之间保持独立性
2. **测试验证**: 每次提交后运行 `npm run dev` 验证页面显示正常
3. **样式一致性**: 确保所有页面使用相同的 CSS 变量和设计规范
4. **响应式检查**: 测试不同屏幕宽度下的显示效果

---

**计划完成，总计约 12-15 个任务**
