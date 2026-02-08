# TradAgents - 缠论量化交易分析平台

<div align="center">

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![React](https://img.shields.io/badge/react-18.2-61dafb.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

基于多Agent协作的缠论量化交易分析系统，结合AI大模型进行智能选股和技术分析。

</div>

## ✨ 核心特性

- **🤖 多Agent协作系统**
  - 政策解读Agent - 深度解读国家重大经济战略
  - 市场经济Agent - 监控宏观经济指标和市场情绪
  - 缠论技术Agent - 精准识别缠论形态和买卖点
  - 信号聚合Agent - 融合多维度信号生成交易建议

- **🧠 多LLM服务支持**
  - Coze (豆包) - 默认Provider
  - OpenAI GPT-4o
  - Anthropic Claude
  - 自定义API兼容

- **📊 专业分析能力**
  - 缠论108课理论实践
  - 分型、笔、线段、中枢识别
  - 买卖点、背驰判断
  - 政策-行业-标的映射

- **💬 现代化Web UI**
  - 深色毛玻璃主题
  - 智能对话交互
  - 可视化分析报告
  - 邮件提醒通知

## 🏗️ 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                      Web UI (React)                          │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐               │
│  │ 智能对话  │  │ 分析报告  │  │ 系统配置  │               │
│  └───────────┘  └───────────┘  └───────────┘               │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   LLM服务管理器                              │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐      │
│  │   Coze   │ │  OpenAI  │ │Anthropic │ │ Custom   │      │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘      │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   多Agent协作系统                           │
│  ┌───────────┐  ┌───────────┐  ┌───────────┐               │
│  │政策Agent │  │经济Agent │  │缠论Agent │               │
│  └───────────┘  └───────────┘  └───────────┘               │
│                         ↓                                    │
│              ┌─────────────────┐                           │
│              │  信号聚合Agent   │                           │
│              └─────────────────┘                           │
└─────────────────────────────────────────────────────────────┘
```

## 📁 项目结构

```
tradAgents/
├── config/                    # 配置文件目录
│   ├── llm_config.yaml      # LLM服务统一配置
│   ├── agent_llm_config.json
│   ├── policy_agent_config.json
│   ├── economy_agent_config.json
│   ├── chunlun_agent_config.json
│   └── signal_aggregator_config.json
│
├── src/                      # 后端源代码
│   ├── agents/               # Agent实现
│   │   ├── agent.py          # 主Agent
│   │   ├── policy_agent.py   # 政策Agent
│   │   ├── economy_agent.py   # 经济Agent
│   │   ├── chunlun_agent.py   # 缠论Agent
│   │   └── signal_aggregator.py # 信号聚合Agent
│   │
│   ├── tools/                # 工具模块
│   │   ├── policy_analysis_tool.py
│   │   ├── economic_tool.py
│   │   ├── stock_data_tool.py
│   │   ├── chan_lun_analysis_tool.py
│   │   └── email_alert_tool.py
│   │
│   └── utils/                # 工具函数
│       └── llm/              # LLM服务模块
│           ├── __init__.py
│           ├── manager.py    # LLM服务管理器
│           ├── config.py     # 配置加载器
│           ├── exceptions.py # 异常类
│           └── providers/     # Provider实现
│               ├── base.py
│               ├── coze.py
│               ├── openai.py
│               ├── anthropic.py
│               └── custom.py
│
├── ui/                       # 前端React应用
│   ├── src/
│   │   ├── components/       # React组件
│   │   │   ├── ChatArea.jsx
│   │   │   ├── InputArea.jsx
│   │   │   ├── StockCard.jsx
│   │   │   ├── StockDetail.jsx
│   │   │   ├── Sidebar.jsx
│   │   │   └── ConfigPanel.jsx
│   │   ├── context/
│   │   │   └── AppContext.jsx
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
├── requirements.txt          # Python依赖
└── README.md
```

## 🚀 快速开始

### 环境要求

- Python 3.10+
- Node.js 18+
- npm 或 yarn

### 1. 克隆项目

```bash
git clone https://github.com/Roarpeng/tradAgents.git
cd tradAgents
```

### 2. 安装Python依赖

```bash
pip install -r requirements.txt
```

### 3. 配置LLM服务

编辑 `config/llm_config.yaml`：

```yaml
# OpenAI配置示例
providers:
  openai:
    enabled: true
    api_key: "sk-xxx"  # 你的API密钥
    base_url: "https://api.openai.com/v1"
    default_model: "gpt-4o"

# Anthropic配置示例
anthropic:
  enabled: true
    api_key: "sk-ant-xxx"
    default_model: "claude-sonnet-4-20250514"

# Coze配置 (保持兼容)
coze:
  enabled: true
  api_key_env: COZE_WORKLOAD_IDENTITY_API_KEY
```

### 4. 启动后端服务

```bash
cd src
python main.py
```

### 5. 启动前端开发服务器

```bash
cd ui
npm install
npm run dev
```

访问 http://localhost:3000

## ⚙️ 配置说明

### LLM服务配置

| Provider | 模型 | 说明 |
|----------|------|------|
| Coze | doubao-seed-1-8-251228 | 默认，兼容现有系统 |
| OpenAI | gpt-4o / gpt-4 | OpenAI官方API |
| Anthropic | claude-sonnet-4 | Anthropic Claude |
| Custom | 自定义 | 任意OpenAI兼容API |

### Agent配置

每个Agent可在 `config/agent_config.json` 中独立配置：
- `provider` - 使用的LLM服务
- `model` - 具体模型名称
- `temperature` - 生成温度 (0-1)
- `timeout` - 超时时间(秒)

## 📊 功能演示

### 智能对话

```
用户: "分析半导体行业的投资机会"
助手: 正在进行多维度分析...
- 政策解读: 国家十四五规划重点支持
- 经济环境: 行业景气度上升
- 技术形态: 出现二类买点信号
发现3个符合条件的标的...
```

### 标的详情

- 综合评分
- 缠论形态识别
- 政策匹配度
- 交易建议（入场价、止损价、仓位）
- 风险提示

## 🔧 开发指南

### 添加新的Agent

1. 在 `src/agents/` 创建新的Agent文件
2. 继承 `build_agent()` 模式
3. 注册到 `multi_agent_orchestrator.py`

### 添加新的Tool

1. 在 `src/tools/` 创建新的Tool文件
2. 使用 `@tool` 装饰器
3. 在对应Agent中注册

### 自定义Provider

1. 在 `src/utils/llm/providers/` 创建新Provider
2. 继承 `BaseLLMProvider`
3. 在 `manager.py` 中注册

## 📝 API接口

### 聊天接口

```bash
POST /api/chat
Content-Type: application/json

{
  "message": "分析600519贵州茅台",
  "stream": true
}
```

### 配置热加载

修改 `config/llm_config.yaml` 后自动生效（5秒检测间隔）

## 🤝 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 发起 Pull Request

## 📄 许可证

本项目采用 MIT License

## 🙏 致谢

- [LangChain](https://github.com/langchain-ai/langchain) - LLM应用框架
- [LangGraph](https://github.com/langchain-ai/langgraph) - Agent工作流
- [Coze](https://www.coze.com/) - 豆包LLM服务
- [OpenAI](https://openai.com/) - GPT模型
- [Anthropic](https://www.anthropic.com/) - Claude模型

---

<div align="center">

**缠论量化 · AI驱动 · 智能交易**

Made with ❤️ by [Roarpeng](https://github.com/Roarpeng)

</div>
