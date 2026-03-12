# CLAUDE.md
## 语言规范
全程使用中文进行交流

## 项目概述

- **前端**: Vue 3 + Vite
- **后端**: Python

## 常用命令

### 前端开发
```bash
cd frontend
npm install          # 安装依赖
npm run dev          # 启动开发服务器
npm run build        # 构建生产版本
npm run preview      # 预览生产版本
npm run lint         # 代码检查
```

### 后端开发
```bash
cd backend
pip install -r requirements.txt  # 安装依赖
python main.py        # 启动后端服务
```

### 测试
```bash
# 前端单元测试
cd frontend && npm run test

# 后端测试
cd backend && pytest
```

## 项目结构

```
├── frontend/         # Vue 3 前端项目
│   ├── src/
│   │   ├── components/   # 组件
│   │   ├── views/        # 页面视图
│   │   ├── router/       # 路由配置
│   │   ├── api/          # API 请求
│   │   └── stores/       # 状态管理
│   └── package.json
│
├── backend/         # Python 后端项目
│   ├── routes/          # API 路由
│   ├── models/          # 数据模型
│   ├── services/        # 业务逻辑
│   ├── main.py          # 入口文件
│   └── requirements.txt
│
└── CLAUDE.md
```

## 开发约定

- 前端 API 请求放在 `frontend/src/api/` 目录
- 后端接口遵循 RESTful 规范
- 前后端通过 HTTP JSON 接口通信
