# 缠论量化交易系统（多Agent协作）

## 系统架构

本系统由4个专业Agent协同组成，通过多维度分析提供专业的投资建议。

```
┌─────────────────┐
│  缠论形态Agent  │ ← 全市场扫描
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌─────────────────┐
│ 政策解读Agent  │ ←── │ 市场经济Agent   │
│ (政策匹配度)    │     │ (宏观择时)       │
└────────┬────────┘     └────────┬────────┘
         │                       │
         └───────────┬───────────┘
                     ▼
           ┌─────────────────┐
           │ 信号聚合Agent   │
           │ (综合评分+决策)  │
           └────────┬────────┘
                     ▼
           ┌─────────────────┐
           │ 邮箱提醒通知     │
           └─────────────────┘
```

## 四个Agent介绍

### 1. 政策解读 Agent

**职责**：深度解读国家重大经济战略，建立政策-行业-标的映射库

**分析维度**：
- 顶层设计：国家战略级产业（AI、航天、新能源等）
- 产业链位置：上游/中游/下游/终端
- 民生关联度：CPI传导链、消费复苏逻辑

**输出**：政策匹配度评分（0-100）+ 政策支持/中性/利空标签

---

### 2. 市场经济 Agent

**职责**：实时监控宏观经济指标，跟踪行业高频数据与市场情绪

**监控指标**：
- GDP、CPI、PPI、PMI、M2、社融
- 行业景气度、产销数据、价格指数
- 政策吹风会、行业新闻、卖方研报

**输出**：宏观经济周期定位 + 行业轮动建议 + 风险预警

---

### 3. 缠论形态 Agent

**职责**：精通缠论108课，精准识别买卖点信号

**核心能力**：
- 分型、笔、线段识别
- 中枢级别判断
- 1/2/3类买卖点识别
- 背驰（盘整/趋势）、小转大识别

**输出**：缠论形态评分 + 买卖点价位 + 仓位建议

---

### 4. 信号聚合 Agent

**职责**：融合三个Agent的分析结果，生成综合交易建议

**加权评分机制**：
```
综合得分 = 政策得分×0.3 + 经济得分×0.2 + 形态得分×0.5
```

**输出格式示例**：
```json
{
  "symbol": "600519",
  "标的名称": "贵州茅台",
  "综合得分": 85,
  "政策匹配": {
    "得分": 90,
    "标签": "符合政策",
    "解读": "消费复苏核心标的，契合促内需政策导向"
  },
  "经济周期": {
    "得分": 75,
    "定位": "复苏期",
    "建议": "可选消费板块轮动中"
  },
  "缠论形态": {
    "形态": "二类买点",
    "中枢级别": "日线级别",
    "入场价": 1650.00,
    "止损价": 1580.00,
    "止盈价": 1850.00,
    "推荐仓位": "30%"
  },
  "交易建议": "强烈推荐",
  "风险提示": "白酒板块估值处于历史中位"
}
```

---

## 项目结构

```
.
├── src/
│   ├── agents/                      # Agent 定义
│   │   ├── policy_agent.py         # 政策解读 Agent
│   │   ├── economy_agent.py        # 市场经济 Agent
│   │   ├── chunlun_agent.py        # 缠论形态 Agent
│   │   ├── signal_aggregator.py    # 信号聚合 Agent
│   │   └── agent.py                # 原始单Agent（保留）
│   │
│   ├── tools/                       # 工具定义
│   │   ├── stock_data_tool.py      # 股票数据工具
│   │   ├── chan_lun_analysis_tool.py # 缠论分析工具
│   │   ├── policy_analysis_tool.py  # 政策分析工具
│   │   ├── economic_tool.py        # 经济指标工具
│   │   └── email_alert_tool.py      # 邮件提醒工具
│   │
│   ├── multi_agent_orchestrator.py # 多Agent协调器
│   ├── storage/                     # 存储（记忆、数据库）
│   └── main.py                      # 运行入口
│
├── config/                           # 配置文件
│   ├── policy_agent_config.json     # 政策解读Agent配置
│   ├── economy_agent_config.json    # 市场经济Agent配置
│   ├── chunlun_agent_config.json    # 缠论形态Agent配置
│   ├── signal_aggregator_config.json # 信号聚合Agent配置
│   └── agent_llm_config.json       # 原始Agent配置（保留）
│
├── tests/                            # 测试文件
├── assets/                           # 资源文件
├── README.md                         # 项目说明
└── MULTI_AGENT_README.md           # 本文档
```

---

## 使用方法

### 方式1：单只股票分析

```python
from multi_agent_orchestrator import get_orchestrator

# 获取协调器实例
orchestrator = get_orchestrator()

# 分析单只股票
result = orchestrator.analyze_stock("600519")

# 打印报告
orchestrator.print_report(result)
```

### 方式2：批量扫描分析

```python
from multi_agent_orchestrator import get_orchestrator

# 获取协调器实例
orchestrator = get_orchestrator()

# 批量分析股票列表
stock_list = ["600519", "000001", "600036", "000858"]
recipient_emails = ["user@example.com"]

results = orchestrator.batch_analyze(stock_list, recipient_emails)

# 查看结果
for result in results:
    orchestrator.print_report(result)
```

### 方式3：直接使用单个Agent

```python
from agents.policy_agent import build_agent
from agents.economy_agent import build_agent
from agents.chunlun_agent import build_agent
from agents.signal_aggregator import build_agent

# 政策分析
policy_agent = build_agent()

# 经济分析
economy_agent = build_agent()

# 缠论分析
chunlun_agent = build_agent()

# 信号聚合
signal_agent = build_agent()
```

---

## 交易建议判定标准

| 综合得分 | 交易建议 | 操作策略 |
|---------|---------|---------|
| ≥ 85分 | 强烈推荐 | 大胆买入，仓位40%-50% |
| 75-84分 | 推荐 | 建议买入，仓位30%-40% |
| 60-74分 | 谨慎推荐 | 小仓位试错，仓位10%-20% |
| 40-59分 | 观望 | 暂不操作，保持关注 |
| < 40分 | 规避 | 不参与，规避风险 |

---

## 协作流程说明

### 完整分析流程

1. **缠论形态Agent** 扫描全市场
   ↓
2. 发现买点信号的标的
   ↓
3. **政策解读Agent** 分析标的所属行业
   ↓
4. **市场经济Agent** 分析宏观环境
   ↓
5. **信号聚合Agent** 融合三个结果
   ↓
6. 计算综合得分和交易建议
   ↓
7. 生成综合分析报告
   ↓
8. 触发邮件提醒

---

## 信号一致性检查

### 信号共振（强烈推荐）
- 政策得分 > 80
- 经济得分 > 70
- 形态得分 > 80
- 三个方向一致，可以大胆操作

### 信号分歧（谨慎推荐）
- 三个得分中有两个较高，一个较低
- 需要仔细评估低分原因
- 适当降低仓位

### 信号冲突（观望）
- 三个得分差异较大
- 政策和技术冲突
- 建议观望等待信号明确

---

## 风险控制原则

1. **止损纪律**：单票建议止损-5%
2. **仓位控制**：
   - 一类买点：20%-30%
   - 二类买点：30%-40%
   - 三类买点：40%-50%
3. **趋势跟随**：买点确认后，跟随趋势，不逆势操作
4. **风险优先**：始终把风险控制放在第一位

---

## 技术栈

- **框架**：LangChain + LangGraph
- **大模型**：Doubao (豆包) 系列模型
- **数据源**：akshare（A股数据）、联网搜索（政策/经济数据）
- **通知**：邮件提醒（SMTP）
- **存储**：内存存储（短期记忆）

---

## 注意事项

1. **数据时效性**：政策信息和经济数据必须是最新的
2. **投资风险**：所有分析仅供参考，不构成投资建议
3. **邮件配置**：邮件功能需要配置SMTP凭证
4. **实盘使用**：建议结合基本面分析和人工判断，不可完全依赖技术信号
5. **持续优化**：根据实际使用效果不断优化评分机制

---

## 开发者信息

本系统由 Coze Coding 提供，用于演示多Agent协作在量化交易中的应用。

**开发时间**：2024年
**版本**：v1.0
**技术支持**：Coze Coding Agent 搭建专家
