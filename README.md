# gemini-bridge

## 项目定位
运行在 iOS Minis（Alpine）环境下，通过 ChatGPT 调度网页版 Gemini（Antigravity）与 GitHub MCP 自动完成任务并回收结果的桥接工作流。

## 主要目录结构
- `bridge/`：桥接脚本、媒体上传模块与规范文档
- `orchestration/`：引导与修订记录
- `inputs/`：任务输入素材

## 核心命令
- `validate`
- `submit`
- `status`
- `collect`

## 详细规范入口
详见 [`bridge/WORKFLOW.md`](bridge/WORKFLOW.md)。
