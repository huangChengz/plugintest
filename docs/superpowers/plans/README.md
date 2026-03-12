# 实施计划汇总

本项目分为以下子计划：

1. **后端基础设施** (`2026-03-12-backend-infrastructure.md`)
   - 项目初始化与配置
   - 数据库模型
   - 用户认证 API
   - 用户管理 API

2. **后端核心功能** (`2026-03-12-backend-core.md`)
   - 项目管理 CRUD
   - 育种种类管理 CRUD
   - 组织单位管理 CRUD

3. **数据采集模块** (`2026-03-12-data-collection.md`)
   - 场景管理 CRUD
   - 设备管理 CRUD
   - 数据管理 CRUD
   - AI模型管理 CRUD
   - 研发项目管理 CRUD
   - 定制软件管理 CRUD

4. **审核工作流** (`2026-03-12-review-workflow.md`)
   - 审核管理 API
   - 内容版本管理 API
   - 引用管理 API

5. **LLM 集成** (`2026-03-12-llm-integration.md`)
   - LLM 配置管理
   - LLM 调用适配器
   - 内容生成服务
   - 内容润色

6. **文档导出** (`2026-03-12-export.md`)
   - Word 本子导出
   - Excel 预算表导出
   - 预算汇总 API

7. **前端基础设施** (`2026-03-12-frontend-infrastructure.md`)
   - 前端项目初始化
   - 路由和状态管理
   - 登录注册页面
   - 仪表盘

---

## 执行顺序

建议按以下顺序执行：

1. 后端基础设施 → 后端核心功能 → 数据采集模块 → 审核工作流 → LLM集成 → 文档导出
2. 前端基础设施可与后端并行开发
