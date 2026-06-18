# 代码审查大师 (Code Review Master)

> 桌面优先的多维度代码审查工具 —— 支持本地仓库扫描、GitHub PR 集成、AI 智能分析与可视化报告导出。

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.112%2B-009688?logo=fastapi&logoColor=white)
![Electron](https://img.shields.io/badge/Electron-33%2B-47848F?logo=electron&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 功能特性

| 功能模块 | 描述 |
|----------|------|
| **本地代码扫描** | 支持递归/非递归扫描，可配置 include/exclude glob 模式，支持多语言（Python、TypeScript、JavaScript、Java、Go、Rust） |
| **多维度 AI 审查** | 六大审查维度：Bug、安全漏洞、性能热点、代码风格、架构风险、可维护性 |
| **GitHub PR 集成** | 直接拉取 GitHub Pull Request 的 diff 进行审查，支持 Token 认证 |
| **报告导出** | 自动生成 Markdown 与 HTML 可视化报告，包含 Top 20 关键问题排行 |
| **历史与协作** | 审查记录持久化（SQLite），支持团队成员管理与审查评论 |
| **桌面客户端** | Electron 桌面壳，暗黑模式 UI，一键启动后端 + 前端 |
| **Windows 打包** | 内置 PyInstaller 打包脚本，可生成单文件 `.exe` |

---

## 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                      Electron 桌面客户端                      │
│                    (renderer/app.js + styles.css)            │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP (localhost:18900)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                      FastAPI 后端服务                          │
│  ┌──────────┐  ┌──────────┐  ┌───────────┐  ┌───────────┐  │
│  │ /api/tasks│  │/api/reviews│ │ /api/pr   │  │ /api/team │  │
│  └─────┬────┘  └─────┬────┘  └─────┬─────┘  └─────┬─────┘  │
│        │             │             │               │        │
│  ┌─────▼─────────────▼─────────────▼───────────────▼─────┐  │
│  │              输入层 (scanner / github service)         │  │
│  └───────────────────────┬───────────────────────────────┘  │
│                          ▼                                  │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              审查引擎 (review/service.py)              │  │
│  └───────────────────────┬───────────────────────────────┘  │
│                          ▼                                  │
│  ┌───────────────────────────────────────────────────────┐  │
│  │           报告引擎 (report/serialization.py)           │  │
│  │           Markdown + HTML 双格式导出                    │  │
│  └───────────────────────────────────────────────────────┘  │
│                          ▼                                  │
│  ┌───────────────────────────────────────────────────────┐  │
│  │             SQLite 持久层 (db/database.py)             │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## 技术栈

| 层 | 技术 |
|----|------|
| 后端框架 | FastAPI + Uvicorn |
| 数据模型 | Pydantic v2 |
| 持久存储 | SQLite（WAL 模式） |
| HTTP 客户端 | httpx |
| 桌面客户端 | Electron 33 |
| 打包工具 | PyInstaller |
| 测试框架 | pytest 8 |

---

## 快速开始

### 环境要求

- **Python** ≥ 3.11
- **Node.js** ≥ 18（仅桌面客户端需要）
- **Windows** 10/11（打包脚本为 Windows 优先）

### 1. 克隆项目

```bash
git clone git@github.com:NongFuShangQuan/CodesReview.git
cd CodesReview
```

### 2. 后端服务

```bash
# 创建虚拟环境
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS/Linux

# 安装依赖
pip install -r requirements.txt

# 启动后端（热重载模式）
uvicorn backend.app:app --host 127.0.0.1 --port 18900 --reload
```

启动后访问 [http://127.0.0.1:18900/api](http://127.0.0.1:18900/api) 确认服务正常。

> **Windows 快捷方式**：直接双击 `run_backend.bat`

### 3. 桌面客户端（可选）

```bash
cd desktop

# 安装 Electron 依赖
npm install

# 启动桌面客户端（会自动拉起后端）
npm run dev
```

> **Windows 快捷方式**：直接双击 `run_gui.bat`

---

## API 接口文档

后端启动后访问 [http://127.0.0.1:18900/docs](http://127.0.0.1:18900/docs) 查看完整的 Swagger UI 文档。

### 核心接口一览

| 方法 | 路径 | 描述 |
|------|------|------|
| `GET` | `/api/health` | 健康检查 |
| `POST` | `/api/tasks` | 创建文件扫描任务 |
| `GET` | `/api/tasks/{task_id}` | 查询扫描任务详情 |
| `GET` | `/api/reviews` | 查询所有审查记录 |
| `POST` | `/api/reviews` | 创建代码审查任务 |
| `GET` | `/api/reviews/{review_id}/report` | 获取审查报告 |
| `POST` | `/api/reviews/{review_id}/comments` | 添加审查评论 |
| `GET` | `/api/reviews/{review_id}/comments` | 获取评论列表 |
| `POST` | `/api/pr/review` | 审查 GitHub PR |
| `GET` | `/api/team/members` | 查询团队成员 |
| `POST` | `/api/team/members` | 添加团队成员 |

### 请求示例

**创建本地审查：**

```bash
curl -X POST http://127.0.0.1:18900/api/reviews \
  -H "Content-Type: application/json" \
  -d '{
    "target_path": "E:/your/project/src",
    "recursive": true,
    "include_globs": ["*.py", "*.ts", "*.js"],
    "exclude_globs": ["**/node_modules/**", "**/__pycache__/**"],
    "dimensions": ["bug", "security", "performance", "style"]
  }'
```

**审查 GitHub PR：**

```bash
curl -X POST http://127.0.0.1:18900/api/pr/review \
  -H "Content-Type: application/json" \
  -d '{
    "owner": "octocat",
    "repo": "hello-world",
    "number": 42,
    "token": "ghp_your_token_here",
    "dimensions": ["bug", "security"]
  }'
```

---

## 项目结构

```
code_review_master/
├── backend/                      # Python 后端
│   ├── api/                      # API 路由层
│   │   ├── pr.py                 #   GitHub PR 审查接口
│   │   ├── reviews.py            #   审查任务与评论接口
│   │   ├── tasks.py              #   扫描任务接口
│   │   └── team.py               #   团队成员管理接口
│   ├── config/
│   │   └── settings.py           #   全局配置（路径、服务器、CORS）
│   ├── data/
│   │   └── models.py             #   Pydantic 数据模型
│   ├── db/
│   │   └── database.py           #   SQLite 数据库管理（连接池 + schema）
│   ├── input/
│   │   └── scanner.py            #   文件扫描与语言检测
│   ├── integrations/
│   │   └── github/
│   │       └── service.py        #   GitHub API 集成（PR 拉取 + 重试）
│   ├── report/
│   │   └── serialization.py      #   报告生成（Markdown + HTML）
│   ├── review/
│   │   └── service.py            #   审查引擎核心逻辑
│   ├── app.py                    #   FastAPI 应用入口
│   ├── logging_config.py         #   日志配置（控制台 + 文件轮转）
│   └── utils.py                  #   公共工具函数
├── desktop/                      # Electron 桌面客户端
│   ├── src/
│   │   ├── renderer/
│   │   │   ├── app.js            #   前端逻辑
│   │   │   ├── index.html        #   UI 页面
│   │   │   └── styles.css        #   暗黑主题样式
│   │   ├── main.js               #   Electron 主进程
│   │   └── preload.js            #   预加载脚本
│   └── package.json
├── tests/                        # 测试套件
│   ├── conftest.py               #   pytest fixtures
│   ├── test_api.py               #   API 基础测试
│   ├── test_reviews.py           #   审查流程测试
│   ├── test_scanner.py           #   扫描器测试
│   ├── test_pr_review.py         #   PR 审查测试（mock GitHub）
│   ├── test_collaboration.py     #   协作流程测试
│   └── test_startup.py           #   启动与目录初始化测试
├── scripts/
│   └── build_windows.bat         #   Windows 打包脚本
├── docs/
│   └── ARCHITECTURE.md           #   架构设计文档
├── requirements.txt              #   Python 依赖清单
├── AGENTS.md                     #   工程治理文件
└── feature_list.json             #   功能清单与状态
```

---

## 配置说明

所有配置集中在 `backend/config/settings.py`：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| `PROJECT_ROOT` | 项目根目录 | 自动推导 |
| `DATA_DIR` | `{root}/data` | 数据存储目录 |
| `DB_PATH` | `{root}/data/app.db` | SQLite 数据库路径 |
| `REPORTS_DIR` | `{root}/output/reports` | 报告输出目录 |
| `ARTIFACTS_DIR` | `{root}/output/artifacts` | PR diff 临时文件目录 |
| `LOG_DIR` | `{root}/logs` | 日志目录 |
| `SERVER_HOST` | `127.0.0.1` | 服务监听地址 |
| `SERVER_PORT` | `18900` | 服务监听端口 |
| `CORS_ORIGINS` | `['*']` | 允许跨域来源 |

---

## 测试

```bash
# 运行全部测试
pytest tests/ -v

# 仅运行特定模块
pytest tests/test_api.py tests/test_scanner.py -v

# 静默模式
pytest tests/ -q
```

当前测试覆盖：
- API 基础接口（健康检查、任务创建/查询）
- 文件扫描器（include/exclude glob 匹配）
- 审查完整流程（创建审查 → 生成报告 → 验证产物）
- GitHub PR 审查（mock 外部依赖）
- 团队协作流程（成员管理 → 评论 → 历史查询）
- 应用启动与目录初始化

---

## 打包发布（Windows）

```bash
# 执行打包脚本
scripts\build_windows.bat
```

产物路径：`dist/CodeReviewMaster.exe`（单文件可执行程序）

### macOS / Linux

当前打包脚本为 Windows 优先。跨平台方案建议：
- 使用 `pyinstaller` 在对应平台分别构建
- 或使用 Electron + `electron-builder` 进行跨平台打包

---

## 审查维度详解

| 维度 | 关键字信号 | 说明 |
|------|-----------|------|
| **Bug** | `TODO`, `HACK`, `XXX` | 潜在缺陷与待修复标记 |
| **安全** | `password`, `secret`, `token`, `api_key` | 敏感信息硬编码检测 |
| **性能** | `sleep()`, `time.sleep`, `Thread()` | 性能热点与阻塞调用 |
| **风格** | `print()`, `pprint()` | 代码规范与调试遗留 |
| **可维护性** | `FIXME`, `REVIEW`, `NOSONAR` | 维护性债务标记 |

> 当前版本使用静态关键字信号进行占位审查，后续将接入真实 AI 分析引擎。

---

## 常见问题

**Q: 后端启动失败？**
确保 Python ≥ 3.11 且已安装所有依赖：`pip install -r requirements.txt`

**Q: Electron 桌面端无法连接后端？**
检查端口 `18900` 是否被占用，或手动运行 `run_backend.bat` 确认后端正常。

**Q: 报告生成在哪里？**
默认输出到 `output/reports/` 目录，包含 `.md` 和 `.html` 两种格式。

---

## 许可证

[MIT License](LICENSE)
