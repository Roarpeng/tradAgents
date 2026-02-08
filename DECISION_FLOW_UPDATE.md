# 多 Agent 决策流程更新文档

## 更新时间
2024年2月

## 更新概述

根据用户需求，重新调整了多 Agent 协作系统的决策流程，确保：
1. **高层决策**（政策/战略）优先
2. **市场决策**（行业/宏观）其次
3. **缠论交易信号**（技术）最后

## 决策流程

### 三个决策阶段

#### 阶段1：高层决策（权重: 40%）
- **分析内容**: 国家重大经济战略和政策影响
- **执行Agent**: 政策解读Agent (policy_agent)
- **前置过滤**: 如果得分 < 5.0，直接跳过后续分析
- **决策依据**: 政策支持度、战略方向、政策风险

#### 阶段2：市场决策（权重: 30%）
- **分析内容**: 行业宏观经济环境和市场情绪
- **执行Agent**: 市场经济Agent (economy_agent)
- **决策依据**: 经济周期、行业景气度、市场情绪

#### 阶段3：缠论交易信号（权重: 30%）
- **分析内容**: 缠论形态、分型、买卖点
- **执行Agent**: 缠论交易信号Agent (chunlun_agent)
- **决策依据**: 技术形态、买卖点位置、风险控制

### 信号聚合

将三个阶段的得分按照权重汇总：

```
综合得分 = 高层决策得分 × 40% + 市场决策得分 × 30% + 缠论信号得分 × 30%
```

### 投资建议分级

| 综合得分 | 投资建议 | 说明 |
|---------|---------|------|
| ≥ 7.5   | 强力买入 | 高层、市场、技术三方面都优秀 |
| ≥ 7.0   | 买入     | 整体表现良好，值得投资 |
| ≥ 6.0   | 关注     | 有一定机会，需谨慎 |
| ≥ 5.0   | 观望     | 表现一般，不推荐也不反对 |
| < 5.0   | 回避     | 表现较差，建议回避 |

### 前置过滤机制

为了提高效率和质量，当高层决策得分低于阈值（5.0）时，系统会自动过滤该股票，不再进行后续的市场决策和缠论分析。

**过滤原因**：
- 政策支持不足
- 高层决策分析失败
- 其他高层因素不合格

## 代码实现

### 权重配置

```python
class MultiAgentOrchestrator:
    # 权重配置
    WEIGHTS = {
        "high_level": 0.40,  # 高层决策（政策）- 40%
        "market": 0.30,      # 市场决策（经济）- 30%
        "technical": 0.30    # 缠论交易信号 - 30%
    }

    # 前置过滤阈值
    FILTER_THRESHOLD = 5.0
```

### 数据结构

```python
result = {
    "stock_code": "600519",
    "symbol": "600519",
    "period": "daily",
    "high_level_decision": {    # 高层决策结果
        "score": 7.5,
        "reasoning": "政策环境整体偏利好"
    },
    "market_decision": {        # 市场决策结果
        "score": 6.8,
        "reasoning": "行业经济环境稳定"
    },
    "technical_signal": {       # 缠论交易信号结果
        "score": 8.2,
        "reasoning": "出现第三类买点，形态良好"
    },
    "signal_aggregation": {     # 综合评分
        "total_score": 7.50,
        "comprehensive_score": 7.50,
        "recommendation": "强力买入",
        "weights": {
            "high_level": 0.40,
            "market": 0.30,
            "technical": 0.30
        },
        "component_scores": {
            "high_level": 7.5,
            "market": 6.8,
            "technical": 8.2
        }
    },
    "filtered": False
}
```

## 使用示例

### 单只股票分析

```python
from src.agents.multi_agent_orchestrator import get_orchestrator

orchestrator = get_orchestrator()

# 分析单只股票
result = orchestrator.analyze_stock("600519", period="daily")

# 打印详细报告
orchestrator.print_report(result)

# 查看综合评分
print(f"综合得分: {result['comprehensive_score']}/10")
print(f"投资建议: {result['recommendation']}")
```

### 批量扫描

```python
# 批量扫描股票列表
stock_list = ["600519", "000001", "600036", "000858"]
batch_result = orchestrator.batch_analyze(stock_list, period="daily")

# 查看分类统计
classification = batch_result["classification"]
print("分类统计:")
for category, count in classification.items():
    if count > 0:
        print(f"  {category}: {count} 只")

# 查看推荐标的
valid_results = batch_result["results"]
valid_results.sort(key=lambda x: x["comprehensive_score"], reverse=True)

print("\n推荐标的前5名:")
for i, result in enumerate(valid_results[:5], 1):
    print(f"  {i}. {result['symbol']} - 得分: {result['comprehensive_score']:.2f} - 建议: {result['recommendation']}")
```

## 测试结果

所有测试用例通过：

```
✅ Agent初始化测试: 通过
✅ 信号聚合逻辑测试: 通过
✅ 单只股票分析测试: 通过
✅ 批量分析测试: 通过

总计：4/4 个测试用例通过
```

## 与旧版本的差异

### 权重配置对比

| 决策因素 | 旧版本权重 | 新版本权重 | 变化 |
|---------|-----------|-----------|------|
| 高层决策（政策） | 30% | 40% | +10% |
| 市场决策（经济） | 20% | 30% | +10% |
| 缠论交易信号 | 50% | 30% | -20% |

### 功能改进

1. **前置过滤机制**: 新增，提高分析效率
2. **更清晰的阶段划分**: 明确标注每个阶段的分析内容
3. **详细的分析报告**: 改进 print_report 方法，显示更多信息
4. **分类统计**: 批量扫描时自动分类统计结果

### 数据结构变化

| 旧字段名 | 新字段名 | 说明 |
|---------|---------|------|
| policy_analysis | high_level_decision | 更清晰地表达高层决策的含义 |
| economy_analysis | market_decision | 更清晰地表达市场决策的含义 |
| chunlun_analysis | technical_signal | 更清晰地表达技术信号的含义 |
| - | filtered | 新增，标识是否被前置过滤 |
| - | component_scores | 新增，显示各分项得分 |

## 注意事项

1. **前置过滤**: 高层决策得分低于 5.0 的股票会被直接过滤，不会进行后续分析
2. **权重配置**: 可以根据实际需求调整 WEIGHTS 配置
3. **过滤阈值**: 可以根据风险偏好调整 FILTER_THRESHOLD
4. **数据兼容**: 新版本的数据结构与旧版本不完全兼容，需要注意字段名的变化

## 后续优化建议

1. **动态权重**: 根据市场环境动态调整权重配置
2. **多级过滤**: 在市场决策阶段也增加过滤机制
3. **风险提示**: 根据综合得分生成不同级别的风险提示
4. **历史追踪**: 记录每只股票的历史分析结果，便于回溯和验证
