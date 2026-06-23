# X Finance Agent

[English README](README.md)

X Finance Agent 是一个面向单用户的开源金融信息研究 Agent，用来把高噪音的 X 时间线转成结构化、可回看、可验证的金融信号。

它会从 `Following`、`For You`、重点作者池以及选定评论线程中采集内容，然后完成过滤、抽取、聚合、验证，并输出可持续复盘的研究结果。

## 为什么要做

X 上的金融信息有几个典型问题：

- 信息量大
- 噪音高
- 价值常常藏在评论区
- 很多判断需要过几天甚至几周才能验证

大多数工具只能做“摘要”，这个项目的目标更进一步：

- 识别高价值金融帖子
- 抽取结构化投资事件
- 分析评论区中的补充与纠错
- 生成日报
- 建立事件记忆与后续验证链路

## 当前范围

- 仅支持单用户
- 通过 Playwright 和 X 登录态抓取
- 以 Markdown 输出为主
- 使用 PostgreSQL + pgvector 持久化
- 用结构化 LLM 流程做过滤和抽取

## 规划能力

- 每日日报
- 主题聚类与叙事跟踪
- 事件记忆库与验证状态机
- Telegram / Notion 输出
- 每周认知变化报告

## 架构概览

```text
Scheduler -> Collector -> Normalizer -> Filter Agent -> Extractor Agent
          -> Comment Analyzer -> Aggregation -> Memory -> Validation -> Digest
```

## 快速开始

### 1. 克隆仓库

```bash
git clone <your-repo-url>
cd x-finance-agent
```

### 2. 安装依赖

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -U pip
python -m pip install -e .[dev]
playwright install chromium
```

### 3. 配置环境变量

```bash
copy .env.example .env
```

至少配置：

- `DATABASE_URL`
- `OPENAI_API_KEY`
- `X_CDP_ENDPOINT`
- `X_USER_DATA_DIR`
- `REPORTS_DIR`

### 4. 启动 PostgreSQL

```bash
docker compose up -d
```

### 5. 运行测试

```bash
python -m pytest -v
```

### 6. 启动 API

```bash
uvicorn x_finance_agent.main:app --reload
```

### 7. 连接已登录的 Chrome 执行一次采集

先用 remote debugging 模式启动 Chrome，并保证 X 已登录，然后执行：

```bash
python -m x_finance_agent.scripts.collect_once
```

### 8. 在正式采集前检查 CDP 连接是否可用

如果你想先确认 agent 能否看到当前已经登录的 Chrome 和已有的 X 页面，可以先执行：

```bash
python -m x_finance_agent.scripts.check_cdp
```

如果采集连续失败，collector 会把诊断截图写入 `X_DIAGNOSTICS_DIR`。

## 仓库结构

```text
x_finance_agent/
  collector/
  normalizer/
  filtering/
  extraction/
  comments/
  aggregation/
  validation/
  digest/
  delivery/
  workflows/
tests/
alembic/
```

## 当前状态

仓库当前处于第一阶段搭建中。第一版公开里程碑是跑通完整的“采集 -> 过滤 -> 抽取 -> 日报输出”链路，并保证结构化输出可测试、可追踪。

## 贡献方式

欢迎提 Issue 和 PR。请尽量保持变更聚焦、带测试，并围绕项目核心目标推进：做结构化金融信号提取，而不是泛化的社交媒体摘要工具。

## 许可证

MIT，见 [LICENSE](LICENSE)。
