# 育种科研项目申报系统设计文档

## 1. 系统架构

### 1.1 整体架构

```
┌─────────────────────────────────────────────────────────────┐
│                         前端 (Vue 3 + Vite)                  │
├─────────────────────────────────────────────────────────────┤
│  用户管理  │  场景管理  │  内容生成  │  预算管理  │  审核管理  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼ REST API
┌─────────────────────────────────────────────────────────────┐
│                         后端 (Python)                        │
├─────────────────────────────────────────────────────────────┤
│  用户认证  │  场景模块  │  LLM 模块  │  预算模块  │  文档生成  │
│  (Auth)    │  (Scene)   │  (LLM)     │  (Budget)  │  (Doc)     │
├─────────────────────────────────────────────────────────────┤
│                      数据库 (PostgreSQL)                     │
└─────────────────────────────────────────────────────────────┘
```

### 1.2 技术栈

**前端：**
- Vue 3 + Vite
- Pinia (状态管理)
- Vue Router (路由)
- Axios (HTTP 请求)
- Element Plus (UI 组件库)
- Tinymce/Quill (富文本编辑器)
- docx/exceljs (Word/Excel 生成)

**后端：**
- Python 3.10+
- FastAPI (Web 框架)
- SQLAlchemy (ORM)
- Pydantic (数据验证)
- PostgreSQL (数据库)
- python-docx (Word 生成)
- openpyxl (Excel 生成)
- httpx (LLM 调用)

---

## 2. 数据模型

### 2.1 育种种类表 (Species)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| name | VARCHAR(255) | 种类名称 |
| description | TEXT | 描述 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.2 项目表 (Project)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| name | VARCHAR(255) | 项目名称 |
| created_by | UUID | 创建人 |
| organization_id | UUID | 所属组织单位 |
| status | VARCHAR(50) | 状态：草稿/进行中/已完成 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.3 场景表 (Scene)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| project_id | UUID | 所属项目 |
| species_id | UUID | 育种种类 |
| name | VARCHAR(255) | 场景名称 |
| description | TEXT | 场景描述（文本生成用） |
| output_type | VARCHAR(255) | 科研产出/成果类型 |
| data_output | VARCHAR(255) | 科研产出-数据产出 |
| data_type | VARCHAR(255) | 数据类型 |
| data_volume_tb | DECIMAL(10,2) | 数据总量(TB) |
| file_size_desc | VARCHAR(500) | 文件大小描述 |
| data_output_desc | TEXT | 数据产出说明 |
| status | VARCHAR(50) | 状态：草稿/已提交/已审核/已驳回 |
| created_by | UUID | 创建单位 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.4 设备表 (Equipment)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| project_id | UUID | 所属项目 |
| scene_id | UUID | 关联场景 |
| name | VARCHAR(255) | 设备名称 |
| type | VARCHAR(100) | 设备类型：存储/虚拟/计算等 |
| importance_level | INT | 关键星级(1-5) |
| procurement_method | VARCHAR(100) | 采购方式 |
| usage_plan | VARCHAR(255) | 使用计划情况 |
| unit_price | DECIMAL(15,2) | 单价(万元) |
| total_price | DECIMAL(15,2) | 总价(万元) |
| supplier | VARCHAR(255) | 供应商 |
| is_imported | BOOLEAN | 是否进口 |
| need_quote_seal | BOOLEAN | 是否需要报价盖章 |
| origin_type | VARCHAR(50) | 国产/进口 |
| supplier_1 | VARCHAR(255) | 供应商1 |
| supplier_2 | VARCHAR(255) | 供应商2 |
| supplier_3 | VARCHAR(255) | 供应商3 |
| selected_supplier | VARCHAR(255) | 最终选择供应商 |
| plan_usage_value | DECIMAL(10,2) | 计划使用-数值 |
| plan_usage_unit | VARCHAR(50) | 计划使用-单位 |
| plan_usage_desc | TEXT | 计划使用-说明 |
| necessity_desc | TEXT | 必要性与匹配性说明 |
| purchase_time | DATE | 计划购置时间 |
| deployment_time | DATE | 计划投用时间 |
| data_output_type | VARCHAR(100) | 数据输出类型 |
| status | VARCHAR(50) | 状态：草稿/已提交/已审核/已驳回 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.5 数据表 (Data)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| project_id | UUID | 所属项目 |
| name | VARCHAR(255) | 数据名称 |
| data_type | VARCHAR(100) | 数据类型 |
| other_type | VARCHAR(100) | 其他数据类型 |
| data_volume | DECIMAL(15,2) | 数据总量 |
| access_permission | VARCHAR(100) | 访问权限 |
| is_shared | BOOLEAN | 是否与实验室共享 |
| source_equipment_ids | UUID[] | 来源设备(多选) |
| scene_ids | UUID[] | 关联场景(多选) |
| description | TEXT | 数据描述 |
| processing_fee | DECIMAL(15,2) | 数据处理费(万元) |
| calc_cycle_unit | VARCHAR(50) | 计算周期-单位 |
| calc_cycle_value | DECIMAL(10,2) | 计算周期-数值 |
| calc_total_days | INT | 总计(天) |
| source_cycle_month | INT | 来源周期(月) |
| cycle_data_volume_gb | DECIMAL(15,2) | 周期数据量(GB) |
| need_purchase | BOOLEAN | 是否需要购买 |
| purchase_cost | DECIMAL(15,2) | 购买费用(万元) |
| processing_cost | DECIMAL(15,2) | 处理费用(万元) |
| status | VARCHAR(50) | 状态：草稿/已提交/已审核/已驳回 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.6 AI模型表 (AIModel)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| project_id | UUID | 所属项目 |
| name | VARCHAR(255) | 模型名称 |
| description | TEXT | 描述 |
| model_type | VARCHAR(100) | 模型类型：深度学习/机器学习/LLM |
| scale | VARCHAR(100) | 模型规模 |
| parameters | VARCHAR(100) | 参数量 |
| function_type | VARCHAR(100) | 功能类型：模型训练/推理 |
| scene_ids | UUID[] | 关联场景(多选) |
| data_ids | UUID[] | 关联数据(多选) |
| equipment_ids | UUID[] | 关联设备(多选) |
| total_cost | DECIMAL(15,2) | 预计总费用(万元) |
| status | VARCHAR(50) | 状态：草稿/已提交/已审核/已驳回 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.7 研发项目表 (RDProject)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| project_id | UUID | 所属项目 |
| scene_id | UUID | 关联场景 |
| name | VARCHAR(255) | 项目名称 |
| direction | VARCHAR(255) | 研发方向 |
| content | TEXT | 研发内容 |
| expected_output | TEXT | 预期成果 |
| estimated_cost | DECIMAL(15,2) | 预估费用(万元) |
| status | VARCHAR(50) | 状态：草稿/已提交/已审核/已驳回 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.8 定制软件表 (CustomSoftware)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| project_id | UUID | 所属项目 |
| name | VARCHAR(255) | 软件名称 |
| description | TEXT | 描述 |
| development_type | VARCHAR(100) | 开发类型 |
| estimated_cost | DECIMAL(15,2) | 预估费用(万元) |
| status | VARCHAR(50) | 状态：草稿/已提交/已审核/已驳回 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.9 预算汇总表 (BudgetSummary)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| project_id | UUID | 所属项目 |
| scene_count | INT | 场景数量 |
| equipment_count | INT | 设备数量 |
| data_count | INT | 数据数量 |
| ai_model_count | INT | AI模型数量 |
| custom_software_count | INT | 定制软件数量 |
| rd_project_count | INT | 研发项目数量 |
| equipment_budget | DECIMAL(15,2) | 设备预算(万元) |
| data_cost | DECIMAL(15,2) | 数据成本(万元) |
| ai_model_cost | DECIMAL(15,2) | AI模型费用(万元) |
| custom_software_cost | DECIMAL(15,2) | 定制软件费用(万元) |
| rd_project_cost | DECIMAL(15,2) | 研发项目费用(万元) |
| total_budget | DECIMAL(15,2) | 项目总预算(万元) |
| updated_at | DATETIME | 更新时间 |

**预算计算规则：**

| 字段 | 计算公式 |
|------|----------|
| scene_count | COUNT(scenes WHERE project_id = :project_id) |
| equipment_count | COUNT(equipment WHERE project_id = :project_id) |
| data_count | COUNT(data WHERE project_id = :project_id) |
| ai_model_count | COUNT(ai_models WHERE project_id = :project_id) |
| custom_software_count | COUNT(custom_software WHERE project_id = :project_id) |
| rd_project_count | COUNT(rd_projects WHERE project_id = :project_id) |
| equipment_budget | SUM(equipment.total_price WHERE project_id = :project_id) |
| data_cost | SUM(data.purchase_cost + data.processing_cost WHERE project_id = :project_id) |
| ai_model_cost | SUM(ai_models.total_cost WHERE project_id = :project_id) |
| custom_software_cost | SUM(custom_software.estimated_cost WHERE project_id = :project_id) |
| rd_project_cost | SUM(rd_projects.estimated_cost WHERE project_id = :project_id) |
| total_budget | equipment_budget + data_cost + ai_model_cost + custom_software_cost + rd_project_cost |

### 2.10 组织单位表 (Organization)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| name | VARCHAR(255) | 组织名称 |
| description | TEXT | 描述 |
| contact_email | VARCHAR(255) | 联系人邮箱 |
| contact_phone | VARCHAR(50) | 联系人电话 |
| status | VARCHAR(50) | 状态：活跃/禁用 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.11 用户表 (User)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| username | VARCHAR(100) | 用户名 |
| password_hash | VARCHAR(255) | 密码哈希(bcrypt) |
| email | VARCHAR(255) | 邮箱 |
| role | VARCHAR(50) | 角色：superadmin/organization/filler |
| organization_id | UUID | 所属组织单位(填报单位) |
| status | VARCHAR(50) | 状态：活跃/禁用 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.12 审核记录表 (ReviewRecord)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| target_type | VARCHAR(50) | 审核对象类型：scene/equipment/data/ai_model/rd_project/custom_software |
| target_id | UUID | 审核对象ID |
| reviewer_id | UUID | 审核人ID |
| status | VARCHAR(50) | 审核结果：通过/驳回 |
| comment | TEXT | 驳回原因 |
| created_at | DATETIME | 审核时间 |

### 2.13 内容版本表 (ContentVersion)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| project_id | UUID | 所属项目 |
| chapter_path | VARCHAR(100) | 章节路径，如 "1.1", "2.1.2.1.1" (对应本子结构中的章节编号) |
| content | TEXT | 内容正文 |
| version | INT | 版本号 |
| source_type | VARCHAR(50) | 来源：manual/llm |
| status | VARCHAR(50) | 状态：草稿/已确认 |
| created_by | UUID | 创建人 |
| created_at | DATETIME | 创建时间 |
| confirmed_at | DATETIME | 确认时间 |

### 2.14 LLM配置表 (LLMConfig)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| name | VARCHAR(100) | 配置名称 |
| provider | VARCHAR(50) | 提供商：openai/claude/zhipu/qwen/wenxin |
| api_key | VARCHAR(255) | API Key |
| base_url | VARCHAR(255) | API 地址 |
| model | VARCHAR(100) | 模型名称 |
| is_default | BOOLEAN | 是否默认 |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 2.15 引用表 (Reference)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| project_id | UUID | 所属项目 |
| chapter_path | VARCHAR(100) | 章节路径 |
| target_type | VARCHAR(50) | 引用类型：scene/equipment/data/ai_model/rd_project/custom_software |
| target_id | UUID | 引用对象ID |
| reference_role | VARCHAR(50) | 引用角色：core/background/budget |
| created_at | DATETIME | 创建时间 |

### 2.16 LLM调用记录表 (LLMCall)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | UUID | 主键 |
| project_id | UUID | 所属项目 |
| chapter_path | VARCHAR(100) | 生成的章节 |
| prompt | TEXT | 发送给 LLM 的提示词 |
| response | TEXT | LLM 返回的内容 |
| model | VARCHAR(100) | 使用的模型 |
| created_at | DATETIME | 调用时间 |

---

## 3. 用户权限与工作流

### 3.1 角色设计

| 角色 | 权限 | 英文标识 |
|------|------|----------|
| 超级管理员 | 系统管理、用户管理、LLM配置、查看所有项目 | superadmin |
| 组织单位 | 创建项目、审核填报单位的内容、导出文档 | organization |
| 填报单位 | 录入/编辑场景、设备、数据、AI模型、研发项目，提交审核 | filler |

### 3.2 工作流状态机

```
┌─────────┐    提交     ┌─────────┐    审核通过   ┌─────────┐
│  草稿   │ ─────────→ │ 已提交  │ ──────────→ │ 已通过  │
└─────────┘            └─────────┘               └─────────┘
       ↑                    │ 驳回                    │
       │                    ↓                         │
       │              ┌─────────┐                     │
       └───────────── │  已驳回 │ ←───────────────────┘
                      └─────────┘
                            │
                            ↓ 修改后再次提交
```

---

## 4. 内容生成与版本管理

### 4.1 本子章节结构

本子系统章节结构如下：

| 章节 | 主要内容 |
|------|----------|
| 第一章 概述 | 项目概况、项目建设单位、编制依据、主要结论和建议 |
| 第二章 项目建设背景和必要性 | 项目建设背景、规划政策符合性、项目建设必要性 |
| 第三章 项目需求分析与产出方案 | 需求分析、项目建设目标、项目建设内容和规模、项目产出方案 |
| 第四章 项目选址与要素保障 | 项目选址、项目建设条件、要素保障分析 |
| 第五章 项目建设方案 | 建设方案概述、项目技术方案、设备方案、租赁方案、数据资源建设方案、人力资源配置方案、建设管理方案 |
| 第六章 项目运营方案 | 运营模式选择、运营组织方案、运营原则、安全保障方案、项目运行经费、绩效管理方案 |
| 第七章 项目投融资与财务方案 | 投资估算、盈利能力分析、融资方案、债务清偿能力分析、财务可持续性分析 |
| 第八章 项目影响效果分析 | 科学效益分析、经济效益分析、社会效益分析、生态环境影响分析、资源和能源利用效果分析、碳达峰碳中和分析 |
| 第九章 项目风险管控方案 | 风险识别与评价、风险管控方案、风险应急预案 |
| 第十章 研究结论及建议 | 主要研究结论、相关建议 |

### 4.2 内容生成流程

```
1. 选择章节 → 2. 选择引用数据 → 3. LLM生成 → 4. 人工确认 → 5. 版本记录
```

### 4.3 引用管理

针对以下对象均可进行引用：
- 场景 (scene)
- 设备 (equipment)
- 数据 (data)
- AI模型 (ai_model)
- 研发项目 (rd_project)

引用角色：
- 核心引用：直接支撑内容
- 参考背景：辅助说明
- 预算关联：涉及预算的内容

---

## 5. 文档输出格式

### 5.1 Word输出（本子）

| 元素 | 格式 |
|------|------|
| 主标题 | 黑体 20号 加粗 不倾斜 全页居中 |
| 一级标题 | 黑体加粗 小二 居中 |
| 二级标题 | 宋体加粗 四号 首行缩进 行距固定值28磅 |
| 三级~六级标题 | 宋体加粗 四号 首行缩进 行距固定值28磅 |
| 正文 | 宋体四号 行距固定值28磅 |
| 章节 | 每章添加换页符，不添加横线 |
| 字体颜色 | 黑色，无斜体 |

### 5.2 Excel输出（预算表）

| 表格 | 内容 |
|------|------|
| 预算汇总 | 场景数量、设备数量、数据数量、AI模型、定制软件、研发项目 |
| 设备预算明细 | 设备名称、类型、单价、总价、供应商、关联场景 |
| 数据成本明细 | 数据名称、类型、购买费用、处理费用 |
| AI模型费用明细 | 模型名称、类型、功能、预计费用 |
| 定制软件 | 软件名称、费用 |
| 研发项目费用 | 项目名称、预估费用 |
| 总计 | 项目总预算 |

### 5.3 数据验证规则

| 字段 | 验证规则 |
|------|----------|
| name | 必填，1-255字符 |
| email | 必填，邮箱格式 |
| password | 必填，最少8字符 |
| unit_price | 大于0 |
| total_price | 大于0 |
| data_volume_tb | 大于0 |
| parameters | 正整数 |
| estimated_cost | 大于0 |

---

## 6. LLM模块设计

### 6.1 支持的LLM类型

| LLM | 配置参数 |
|-----|----------|
| OpenAI | api_key, base_url, model |
| Claude | api_key, base_url, model |
| 智谱 | api_key, base_url, model |
| 通义 | api_key, base_url, model |
| 文心 | api_key, base_url, model |

### 6.2 LLM调用服务

```
用户触发生成 → 选择LLM配置 → 构建提示词 → 调用LLM API → 返回内容 → 人工确认 → 版本记录
```

### 6.3 LLM错误处理

| 场景 | 处理策略 |
|------|----------|
| API 超时 (30秒) | 返回超时错误，允许用户重试 |
| API 调用失败 | 记录错误日志，返回友好错误信息 |
| 限流 (Rate Limit) | 等待后自动重试最多3次 |
| 返回内容格式错误 | 记录原始响应，返回解析错误 |
| Token 耗尽 | 返回配额不足提示 |
| 上下文超限 | 缩短提示词或分段生成 |
| API Key 认证失败 | 返回密钥错误提示，检查配置 |
| 所有LLM均失败 | 返回服务不可用提示，记录错误日志 |

**提示词模板示例：**
```
【国内外现状生成模板】
根据以下场景信息，生成{章节}的国内外现状：
- 物种类型：{species_name}
- 场景描述：{scene_description}
- 涉及技术：{tech_stack}
- 关联设备：{equipment_list}
- 关联AI模型：{ai_model_list}
```

---

## 7. API接口设计

### 7.1 认证接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/auth/login | POST | 登录 |
| /api/auth/logout | POST | 登出 |
| /api/auth/register | POST | 用户注册 |

### 7.2 项目接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/projects | GET | 项目列表 |
| /api/projects | POST | 创建项目 |
| /api/projects/:id | GET | 项目详情 |
| /api/projects/:id | PUT | 更新项目 |
| /api/projects/:id | DELETE | 删除项目 |

### 7.3 育种种类接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/species | GET | 种类列表 |
| /api/species | POST | 创建种类 |
| /api/species/:id | PUT | 更新种类 |
| /api/species/:id | DELETE | 删除种类 |

### 7.4 场景接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/scenes | GET | 场景列表 |
| /api/scenes | POST | 创建场景 |
| /api/scenes/:id | GET | 场景详情 |
| /api/scenes/:id | PUT | 更新场景 |
| /api/scenes/:id | DELETE | 删除场景 |
| /api/scenes/:id/submit | POST | 提交审核 |

### 7.5 设备接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/equipment | GET | 设备列表 |
| /api/equipment | POST | 创建设备 |
| /api/equipment/:id | GET | 设备详情 |
| /api/equipment/:id | PUT | 更新设备 |
| /api/equipment/:id | DELETE | 删除设备 |
| /api/equipment/:id/submit | POST | 提交审核 |

### 7.6 数据接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/data | GET | 数据列表 |
| /api/data | POST | 创建数据 |
| /api/data/:id | GET | 数据详情 |
| /api/data/:id | PUT | 更新数据 |
| /api/data/:id | DELETE | 删除数据 |
| /api/data/:id/submit | POST | 提交审核 |

### 7.7 AI模型接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/ai-models | GET | AI模型列表 |
| /api/ai-models | POST | 创建AI模型 |
| /api/ai-models/:id | GET | AI模型详情 |
| /api/ai-models/:id | PUT | 更新AI模型 |
| /api/ai-models/:id | DELETE | 删除AI模型 |
| /api/ai-models/:id/submit | POST | 提交审核 |

### 7.8 研发项目接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/rd-projects | GET | 研发项目列表 |
| /api/rd-projects | POST | 创建研发项目 |
| /api/rd-projects/:id | GET | 研发项目详情 |
| /api/rd-projects/:id | PUT | 更新研发项目 |
| /api/rd-projects/:id | DELETE | 删除研发项目 |
| /api/rd-projects/:id/submit | POST | 提交审核 |

### 7.9 定制软件接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/custom-software | GET | 定制软件列表 |
| /api/custom-software | POST | 创建定制软件 |
| /api/custom-software/:id | GET | 定制软件详情 |
| /api/custom-software/:id | PUT | 更新定制软件 |
| /api/custom-software/:id | DELETE | 删除定制软件 |
| /api/custom-software/:id/submit | POST | 提交审核 |

### 7.10 审核接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/reviews | GET | 审核列表 |
| /api/reviews/:target_type/:target_id | POST | 审核 |
| /api/reviews/:target_type/:target_id/history | GET | 审核历史 |

### 7.11 内容生成接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/content/generate | POST | LLM生成内容 |
| /api/content/:chapter_path/versions | GET | 版本历史 (chapter_path需URL编码，如 "2.1.2.1.1" 编码为 "2.1.2.1.1") |
| /api/content/:chapter_path/confirm | POST | 确认版本 |
| /api/content/polish | POST | 润色内容 |

### 7.12 文档导出接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/export/word | POST | 导出Word |
| /api/export/excel | POST | 导出Excel |

### 7.13 LLM配置接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/llm-configs | GET | 配置列表 |
| /api/llm-configs | POST | 创建配置 |
| /api/llm-configs/:id | GET | 配置详情 |
| /api/llm-configs/:id | PUT | 更新配置 |
| /api/llm-configs/:id | DELETE | 删除配置 |

### 7.14 预算接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/budget/summary | GET | 预算汇总 |

### 7.15 引用接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/references | GET | 引用列表 |
| /api/references | POST | 添加引用 |
| /api/references/:id | DELETE | 删除引用 |

### 7.16 用户管理接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/users | GET | 用户列表 |
| /api/users | POST | 创建用户 |
| /api/users/:id | GET | 用户详情 |
| /api/users/:id | PUT | 更新用户 |
| /api/users/:id | DELETE | 删除用户 |

### 7.17 组织单位接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/organizations | GET | 组织单位列表 |
| /api/organizations | POST | 创建组织单位 |
| /api/organizations/:id | GET | 组织单位详情 |
| /api/organizations/:id | PUT | 更新组织单位 |
| /api/organizations/:id | DELETE | 删除组织单位 |

### 7.18 文件上传接口

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/upload | POST | 文件上传 (multipart/form-data) |
| /api/upload/:filename | GET | 下载文件 |
| /api/upload/:id | DELETE | 删除文件 |

**上传请求格式：**
```
Content-Type: multipart/form-data
Body: { file: File, file_type: string }
```

**响应格式：**
```json
{
  "success": true,
  "data": {
    "id": "uuid",
    "filename": "example.pdf",
    "file_path": "/uploads/xxx/example.pdf",
    "file_size": 1024000,
    "created_at": "2026-03-12T10:00:00Z"
  }
}
```

---

## 8. 前端页面结构

### 8.1 页面路由

| 路径 | 页面 | 权限 |
|------|------|------|
| /login | 登录 | 公开 |
| /register | 注册 | 公开 |
| / | 首页/仪表盘 | 登录 |
| /projects | 项目列表 | 登录 |
| /projects/:id | 项目详情 | 登录 |
| /projects/:id/scenes | 场景管理 | 填报单位 |
| /projects/:id/scenes/new | 创建场景 | 填报单位 |
| /projects/:id/equipment | 设备管理 | 填报单位 |
| /projects/:id/equipment/new | 添加设备 | 填报单位 |
| /projects/:id/data | 数据管理 | 填报单位 |
| /projects/:id/ai-models | AI模型管理 | 填报单位 |
| /projects/:id/rd-projects | 研发项目管理 | 填报单位 |
| /projects/:id/budget | 预算汇总 | 登录 |
| /projects/:id/content | 内容生成 | 填报单位 |
| /projects/:id/content/:chapter | 章节编辑 | 填报单位 |
| /projects/:id/export | 文档导出 | 登录 |
| /admin/users | 用户管理 | 超级管理员 |
| /admin/llm-configs | LLM配置 | 超级管理员 |
| /reviews | 审核管理 | 组织单位 |
| /reviews/:id | 审核详情 | 组织单位 |

---

## 9. 核心业务流程

```
┌─────────────────────────────────────────────────────────────────────────┐
│                            超级管理员                                     │
│                    (创建组织单位账号、配置LLM)                            │
└─────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                            组织单位                                       │
│              (创建项目、审核填报单位内容、导出文档)                         │
└─────────────────────────────────────────────────────────────────────────┘
         │                                    │
         ▼                                    ▼
┌──────────────────────┐            ┌──────────────────────┐
│    填报单位A          │            │    填报单位B          │
│  (录入场景/设备/数据/ │            │  (录入场景/设备/数据/ │
│   AI模型/研发项目)   │            │   AI模型/研发项目)   │
└──────────────────────┘            └──────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         内容生成与审核                                    │
│  1. 选择章节 → 2. 选择引用数据 → 3. LLM生成 → 4. 人工确认 → 5. 版本记录  │
└─────────────────────────────────────────────────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                         文档导出                                          │
│            Word (本子)  |  Excel (预算表)                                │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 10. 认证与安全

### 10.1 认证机制

- **认证方式**: JWT (JSON Web Token)
- **密码加密**: bcrypt
- **Token 有效期**: 24小时
- **Refresh Token**: 7天

### 10.2 Token 结构

```
Access Token Payload:
{
  "sub": "user_id",
  "username": "xxx",
  "role": "superadmin/organization/filler",
  "organization_id": "xxx",
  "exp": 1234567890
}
```

---

## 11. API 通用规范

### 11.1 分页规范

所有列表接口支持分页：

| 参数 | 类型 | 说明 |
|------|------|------|
| page | INT | 页码，默认1 |
| page_size | INT | 每页数量，默认20，最大100 |

响应格式：
```json
{
  "success": true,
  "data": {
    "items": [],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  }
}
```

### 11.2 错误响应格式

| 状态码 | 说明 |
|--------|------|
| 400 | 请求参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器错误 |

错误响应格式：
```json
{
  "success": false,
  "message": "错误描述",
  "code": "ERROR_CODE"
}
```

### 11.3 文件上传

用于设备报价文件上传：

| 接口 | 方法 | 说明 |
|------|------|------|
| /api/upload | POST | 文件上传 |
| /api/upload/:id | DELETE | 删除文件 |

---

## 12. 数据库关系与索引

### 12.1 表关系

```
Organization (1) ──< (N) User
Organization (1) ──< (N) Project
Project (1) ──< (N) Scene
Project (1) ──< (N) Equipment
Project (1) ──< (N) Data
Project (1) ──< (N) AIModel
Project (1) ──< (N) CustomSoftware
Project (1) ──< (N) ContentVersion
Project (1) ──< (N) Reference
Scene (1) ──< (N) Equipment
Scene (1) ──< (N) RDProject
Data (N) ──< (N) Equipment (多对多)
```

### 12.2 索引建议

| 表 | 字段 | 索引类型 |
|----|------|----------|
| project | organization_id | B-tree |
| project | status | B-tree |
| scene | project_id | B-tree |
| scene | status | B-tree |
| equipment | scene_id | B-tree |
| content_version | project_id, chapter_path | B-tree |
| content_version | created_at | B-tree |
| review_record | target_type, target_id | B-tree |
