# Agents - 代码审查大师

当前项目根目录：`E:\Harness\Project\代码审查工具\code_review_master`

## 目标
- 使用 Harness 工程方法构建桌面优先的代码审查工具。
- 以仓库内状态文件作为 system of record。

## 原则
- 先小后大：每个步骤只交付可验证的最小可运行增量。
- 状态可追溯：`progress.md` 与 `feature_list.json` 必须同步更新。
- 人类兜底：关键架构与产品决策保留人工确认。

## 约束
- 当前后端：Python + FastAPI + SQLite。
- 当前项目目录：`E:\Harness\Project\代码审查工具\code_review_master`
- AI 调用、PR 集成、桌面壳与打包脚本已落地。

## 验证方式
- 单元测试优先。
- 本地回归与打包验证并行。
