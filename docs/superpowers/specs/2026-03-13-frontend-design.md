# 育种科研项目申报系统 - 前端设计规范

## 设计风格概述

**主题**: 科技绿 (Tech Green)
**定位**: AI驱动的农业科研申报系统
**目标用户**: 农业科技、生物育种领域研究人员

---

## 色彩规范

### 主色调

| 颜色 | 色值 | 用途 |
|------|------|------|
| 主色 | `#14b8a6` (Teal 500) | 按钮、链接、强调元素 |
| 主色渐变 | `#0f766e` → `#14b8a6` | 卡片背景、装饰元素 |
| 深色背景 | `#134e4a` (Teal 900) | 侧边栏、头部 |
| 最深背景 | `#0f172a` (Slate 900) | 主内容区背景 |

### 功能色

| 状态 | 颜色 | 用途 |
|------|------|------|
| 成功 | `#10b981` | 通过状态、完成 |
| 警告 | `#f59e0b` | 审核中、待处理 |
| 错误 | `#f87171` | 失败、必填提示 |
| 信息 | `#3b82f6` | 普通提示 |

### 文字色

| 层级 | 颜色 | 用途 |
|------|------|------|
| 主要 | `#ffffff` | 标题、重要内容 |
| 次要 | `rgba(255,255,255,0.7)` | 常规文字 |
| 辅助 | `rgba(255,255,255,0.5)` | 提示、占位符 |
| 禁用 | `rgba(255,255,255,0.3)` | 禁用状态 |

---

## 布局规范

### 整体布局: 左侧完整导航

```
┌─────────────────────────────────────────────────────┐
│  ┌────────┐ ┌─────────────────────────────────────┐ │
│  │        │ │                                     │ │
│  │  侧边栏 │ │           主内容区                  │ │
│  │  220px │ │           flex: 1                  │ │
│  │        │ │                                     │ │
│  │  Logo  │ │                                     │ │
│  │  菜单  │ │                                     │ │
│  │        │ │                                     │ │
│  └────────┘ └─────────────────────────────────────┘ │
└─────────────────────────────────────────────────────┘
```

### 侧边栏结构

- 宽度: 220px
- 背景: `#134e4a`
- Logo区域: 品牌标识 + 平台名称
- 菜单项: 图标(16px) + 文字(13px)，间距8px
- 激活状态: 左侧3px绿色边框 + 背景色 `rgba(20, 184, 166, 0.15)`

### 响应式断点

| 断点 | 宽度 | 侧边栏行为 |
|------|------|-----------|
| Desktop | ≥1280px | 固定显示 |
| Tablet | 768-1279px | 可折叠 |
| Mobile | <768px | 隐藏，汉堡菜单 |

---

## 组件规范

### 1. 统计卡片 (Dashboard)

**方案A: 渐变背景 + 进度条**

```css
/* 渐变卡片 */
background: linear-gradient(135deg, #134e4a, #0f766e);
border-radius: 16px;
padding: 20px;

/* 数字 */
font-size: 24px;
font-weight: 700;
color: white;

/* 图标 */
font-size: 28px;
margin-bottom: 8px;
```

### 2. 列表项

```css
background: #1e293b;
border: 1px solid rgba(255,255,255,0.1);
border-radius: 12px;
padding: 16px;

/* 进度条 */
height: 6px;
background: rgba(255,255,255,0.1);
border-radius: 3px;

.progress-fill {
  width: 60%;
  background: linear-gradient(90deg, #14b8a6, #10b981);
  border-radius: 3px;
}
```

### 3. 表单弹窗 (Modal)

**方案B: 绿色边框强调**

```css
/* 弹窗容器 */
background: #134e4a;
border-radius: 16px;
border: 1px solid rgba(20, 184, 166, 0.3);

/* 标签文字 */
color: #5eead4;
font-size: 13px;

/* 输入框 */
background: rgba(15, 23, 42, 0.6);
border: 2px solid transparent;
border-radius: 10px;
color: white;
box-shadow: inset 0 2px 4px rgba(0,0,0,0.2);

/* 主按钮 */
background: linear-gradient(135deg, #14b8a6, #0d9488);
border-radius: 10px;
box-shadow: 0 4px 14px rgba(20, 184, 166, 0.4);

/* 次按钮 */
background: transparent;
border: 2px solid rgba(20, 184, 166, 0.3);
color: #5eead4;
```

### 4. 状态标签

```css
/* 审核中 */
background: rgba(245, 158, 11, 0.15);
color: #f59e0b;

/* 已通过 */
background: rgba(16, 185, 129, 0.15);
color: #10b981;

/* 草稿 */
background: rgba(148, 163, 184, 0.15);
color: #94a3b8;

border-radius: 20px;
padding: 4px 10px;
font-size: 11px;
```

---

## 字体规范

### 字体家族

```css
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
```

### 字号体系

| 用途 | 字号 | 字重 |
|------|------|------|
| 大标题 | 24px | 700 |
| 页面标题 | 18px | 600 |
| 卡片标题 | 16px | 600 |
| 正文 | 14px | 400 |
| 辅助文字 | 13px | 400 |
| 小标签 | 12px | 400 |
| 状态标签 | 11px | 500 |

---

## 间距体系

```css
--space-xs: 4px;
--space-sm: 8px;
--space-md: 12px;
--space-lg: 16px;
--space-xl: 20px;
--space-2xl: 24px;
--space-3xl: 32px;
```

---

## 动画规范

### 过渡效果

```css
/* 通用过渡 */
transition: all 0.2s ease;

/* 按钮悬停 */
transform: translateY(-1px);
box-shadow: 0 4px 14px rgba(20, 184, 166, 0.4);

/* 侧边栏菜单 */
transition: background-color 0.15s ease, border-color 0.15s ease;
```

### 圆角体系

| 组件 | 圆角 |
|------|------|
| 按钮 | 8px / 10px |
| 卡片 | 12px / 16px |
| 输入框 | 8px / 10px |
| 标签 | 20px |

---

## 页面清单

需要重构的页面：

1. **Login.vue** - 登录页
2. **Register.vue** - 注册页
3. **Dashboard.vue** - 首页/仪表盘
4. **Projects.vue** - 项目管理
5. **Scenes.vue** - 场景管理
6. **Equipment.vue** - 设备管理
7. **Data.vue** - 数据管理
8. **AIModels.vue** - AI模型
9. **Budget.vue** - 预算管理
10. **Reviews.vue** - 审核管理
11. **LLMConfigs.vue** - LLM配置
12. **Settings.vue** - 个人设置

---

## 技术实现要点

1. **CSS变量**: 使用CSS变量管理主题色，便于维护
2. **组件化**: 将卡片、按钮、表单等抽取为公共组件
3. **图标**: 使用图标库（如 Heroicons 或 Lucide）
4. **字体图标**: 考虑使用 emoji 或 SVG 图标
5. **深色模式**: 默认深色主题，可扩展浅色主题支持
