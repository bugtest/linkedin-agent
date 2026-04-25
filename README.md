# LinkedIn Networking Agent

AI-driven LinkedIn outreach that sends personalized connection requests, follow-ups, and engages with prospects — mirroring your voice.

## Prerequisites

- Python 3.11+
- Chrome or Firefox browser (for cookie export)
- LinkedIn account
- OpenAI API key (for LLM text generation)
- Optional: Anthropic API key (alternative LLM provider)

## Setup

### 1. Clone / navigate to the project

```bash
cd linkedin_agent
```

### 2. Create virtual environment and install dependencies

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

### 3. Configure environment

```bash
cp .env.example .env
# Edit .env and add your API keys:
# OPENAI_API_KEY=sk-...
```

### 4. Export LinkedIn session cookies

1. Open LinkedIn in Chrome or Firefox
2. Open DevTools (F12) → Application tab → Cookies
3. Copy the value of the `li_at` cookie
4. Create `data/cookies.json`:

```json
[
  {"name": "li_at", "value": "your-li_at-value", "domain": ".linkedin.com"},
  {"name": "session_id", "value": "your-session-id-value", "domain": ".linkedin.com"}
]
```

> **Important:** Only the `li_at` cookie is strictly required. The `session_id` is optional but recommended.

### 5. Edit config.yaml

Update `config.yaml` with your details:

```yaml
user:
  name: "Your Name"
  linkedin_url: "https://www.linkedin.com/in/your-profile"

targeting:
  industry: "SaaS / CRM"
  function: "Founder"
  geography: "Global"

outreach:
  daily_request_cap: 50
  delay_between_requests_min: 30
  delay_between_requests_max: 90

llm:
  provider: "openai"  # or "anthropic"
  model: "gpt-4"
  api_key: "env:OPENAI_API_KEY"
```

## Running the Agent

### Full mode (default — runs agent loop + dashboard)

```bash
python -m agent.main
```

### Individual modes

```bash
# Run outreach cycle only
python -m agent.main --mode outreach-only

# Run follow-up cycle only
python -m agent.main --mode follow-up-only

# Run research module only
python -m agent.main --mode research-only

# Run dashboard only (no agent)
python -m agent.main --mode dashboard-only
```

### Headless browser

```bash
python -m agent.main --headless
```

### Skip browser launch (for testing)

```bash
python -m agent.main --no-browser
```

## Dashboard

Access the local dashboard at: **http://localhost:5000**

Features:
- Overview: KPI cards (total leads, pending, accepted, acceptance rate)
- Leads: Filterable table of all prospects
- Research: Run keyword and trend analysis
- Settings: Agent pause/resume, cookie refresh instructions

## Cookie Refresh

LinkedIn session cookies expire every ~2–4 weeks. To refresh:

1. Open LinkedIn in your browser
2. DevTools → Application → Cookies → Copy fresh `li_at` value
3. Update `data/cookies.json` with the new value
4. Restart the agent

## Project Structure

```
linkedin_agent/
├── agent/
│   ├── __init__.py
│   ├── main.py              # CLI entry point
│   ├── config.py            # Config loader
│   ├── analytics_db.py      # SQLite operations
│   ├── browser_manager.py   # Playwright session
│   ├── linkedin_module.py   # LinkedIn interactions
│   ├── llm_engine.py        # Text generation
│   ├── templates.py        # Template engine
│   ├── agent_loop.py        # Orchestration
│   ├── research_module.py   # SEO/SMO research
│   └── dashboard.py         # Flask web UI
├── templates/              # Outreach message templates (YAML)
├── data/                    # SQLite DB and cookies
├── outputs/                 # Research module CSV exports
└── tests/                  # Unit tests
```

## Testing

```bash
python -m pytest tests/ -v
```

---

## 使用方法（中文）

### 快速开始

```bash
# 1. 进入项目目录
cd linkedin_agent

# 2. 创建虚拟环境
python -m venv .venv
source .venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt
playwright install chromium

# 4. 复制环境配置
cp .env.example .env
# 编辑 .env，添加你的 OPENAI_API_KEY

# 5. 导出 LinkedIn Cookie（见下方详细步骤）
# 创建 data/cookies.json

# 6. 编辑 config.yaml，填入你的用户信息

# 7. 运行
python -m agent.main
```

### 导出 LinkedIn Cookie（关键步骤）

1. 浏览器打开 LinkedIn 并登录
2. 按 `F12` → Application → Cookies → 找到 `li_at` 复制 value
3. 创建 `data/cookies.json`:

```json
[
  {"name": "li_at", "value": "这里粘贴你的li_at值", "domain": ".linkedin.com"}
]
```

### 运行模式

| 命令 | 说明 |
|------|------|
| `python -m agent.main` | 完整模式（后台循环 + 仪表盘） |
| `python -m agent.main --mode outreach-only` | 仅发送连接请求 |
| `python -m agent.main --mode follow-up-only` | 仅发送跟进消息 |
| `python -m agent.main --mode research-only` | 仅运行 SEO/SMO 研究模块 |
| `python -m agent.main --mode dashboard-only` | 仅启动仪表盘 |
| `python -m agent.main --headless` | 无头浏览器模式 |
| `python -m agent.main --no-browser` | 跳过浏览器（测试用） |

### 访问仪表盘

运行后打开浏览器访问：**http://localhost:5000**

功能：发送量统计、接受率、Pending 列表、研究模块

### Cookie 刷新

LinkedIn Cookie 每 2-4 周过期。刷新方法：
1. 重新登录 LinkedIn → DevTools → 复制新的 `li_at`
2. 更新 `data/cookies.json` 中的 value
3. 重启 Agent

### 自定义消息模板

编辑 `templates/` 下的 YAML 文件即可修改消息内容。

可用变量：
- `{first_name}` — 对方名字
- `{company}` — 对方公司
- `{title}` — 对方职位
- `{your_name}` — 你的名字

修改后重启 Agent 生效。

---

## Customizing Templates

Edit the YAML files in `templates/` to change your outreach messages. Variables available:
- `{first_name}` — prospect's first name
- `{company}` — prospect's company
- `{title}` — prospect's job title
- `{your_name}` — your name from config.yaml

Restart the agent after editing templates.
