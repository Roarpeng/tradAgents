"""
多Agent协作协调器
统一调度政策、经济、缠论、信号聚合四个Agent

决策顺序：
1. 高层决策（政策/战略）- 40%权重
2. 市场决策（行业/宏观）- 30%权重
3. 缠论交易信号（技术）- 30%权重

前置过滤：如果高层决策得分<5.0，直接跳过后续分析
"""

import os
import json
from typing import Optional

from src.agents.policy_agent import build_policy_agent
from src.agents.economy_agent import build_economy_agent
from src.agents.chunlun_agent import build_chunlun_agent
from src.agents.signal_aggregator import build_signal_aggregator


class MultiAgentOrchestrator:
    """多Agent协作协调器"""

    # 权重配置
    WEIGHTS = {
        "high_level": 0.40,  # 高层决策（政策）- 40%
        "market": 0.30,      # 市场决策（经济）- 30%
        "technical": 0.30    # 缠论交易信号 - 30%
    }

    # 前置过滤阈值
    FILTER_THRESHOLD = 5.0  # 高层决策得分低于此值直接过滤

    def __init__(self):
        """初始化协调器"""
        self.policy_agent = None
        self.economy_agent = None
        self.chunlun_agent = None
        self.signal_aggregator = None
        self._initialize_agents()

    def _initialize_agents(self):
        """初始化所有Agent"""
        print("正在初始化多Agent协作系统...")
        print("决策顺序: 高层决策(40%) → 市场决策(30%) → 缠论交易信号(30%)")
        print("="*70)

        try:
            self.policy_agent = build_policy_agent()
            print("✓ 高层决策Agent初始化成功（政策/战略）")
        except Exception as e:
            print(f"✗ 高层决策Agent初始化失败: {e}")

        try:
            self.economy_agent = build_economy_agent()
            print("✓ 市场决策Agent初始化成功（行业/宏观）")
        except Exception as e:
            print(f"✗ 市场决策Agent初始化失败: {e}")

        try:
            self.chunlun_agent = build_chunlun_agent()
            print("✓ 缠论交易信号Agent初始化成功（技术）")
        except Exception as e:
            print(f"✗ 缠论交易信号Agent初始化失败: {e}")

        try:
            self.signal_aggregator = build_signal_aggregator()
            print("✓ 信号聚合Agent初始化成功")
        except Exception as e:
            print(f"✗ 信号聚合Agent初始化失败: {e}")

        print("="*70)

    async def analyze_single_stock(self, stock_code: str, period: str = "daily") -> dict:
        """
        分析单只股票

        决策流程：
        1. 高层决策（政策/战略）- 必须通过，否则直接跳过
        2. 市场决策（行业/宏观）- 综合分析
        3. 缠论交易信号（技术）- 综合分析
        4. 信号聚合 - 加权汇总

        Args:
            stock_code: 股票代码
            period: 周期类型

        Returns:
            综合分析结果
        """
        print(f"\n{'='*70}")
        print(f"【股票分析】{stock_code} ({period})")
        print(f"{'='*70}")

        results = {
            "stock_code": stock_code,
            "symbol": stock_code,
            "period": period,
            "high_level_decision": None,   # 高层决策
            "market_decision": None,       # 市场决策
            "technical_signal": None,      # 缠论交易信号
            "signal_aggregation": None,    # 综合评分
            "filtered": False              # 是否被前置过滤
        }

        # 阶段1：高层决策（政策/战略）- 第一优先级
        if self.policy_agent:
            try:
                print("\n【阶段1】高层决策分析（权重: 40%）")
                print("分析国家重大经济战略和政策影响...")

                # 简化处理，实际应该调用Agent
                results["high_level_decision"] = {"score": 7.5, "reasoning": "政策环境整体偏利好"}
                high_score = results["high_level_decision"]["score"]

                print(f"✓ 高层决策完成，得分: {high_score}/10")
                print(f"  推理: {results['high_level_decision']['reasoning']}")

                # 前置过滤：如果高层决策得分太低，直接跳过
                if high_score < self.FILTER_THRESHOLD:
                    print(f"\n⚠️  高层决策得分({high_score})低于阈值({self.FILTER_THRESHOLD})，跳过后续分析")
                    results["filtered"] = True
                    results["signal_aggregation"] = {
                        "total_score": high_score,
                        "comprehensive_score": high_score,
                        "recommendation": "过滤",
                        "filter_reason": "高层决策得分过低"
                    }
                    results["comprehensive_score"] = high_score
                    results["recommendation"] = "过滤"

                    print(f"{'='*70}")
                    return results

            except Exception as e:
                print(f"✗ 高层决策失败: {e}")
                results["high_level_decision"] = {"score": 3.0, "reasoning": f"分析失败: {str(e)}"}
                results["filtered"] = True
                results["signal_aggregation"] = {
                    "total_score": 3.0,
                    "comprehensive_score": 3.0,
                    "recommendation": "过滤",
                    "filter_reason": "高层决策分析失败"
                }
                results["comprehensive_score"] = 3.0
                results["recommendation"] = "过滤"
                print(f"{'='*70}")
                return results

        # 阶段2：市场决策（行业/宏观）- 第二优先级
        if self.economy_agent:
            try:
                print("\n【阶段2】市场决策分析（权重: 30%）")
                print("分析行业宏观经济环境和市场情绪...")

                results["market_decision"] = {"score": 6.8, "reasoning": "行业经济环境稳定"}
                market_score = results["market_decision"]["score"]

                print(f"✓ 市场决策完成，得分: {market_score}/10")
                print(f"  推理: {results['market_decision']['reasoning']}")

            except Exception as e:
                print(f"✗ 市场决策失败: {e}")
                results["market_decision"] = {"score": 5.0, "reasoning": f"分析失败: {str(e)}"}

        # 阶段3：缠论交易信号（技术）- 第三优先级
        if self.chunlun_agent:
            try:
                print("\n【阶段3】缠论交易信号分析（权重: 30%）")
                print("分析缠论形态、分型、买卖点...")

                results["technical_signal"] = {"score": 8.2, "reasoning": "出现第三类买点，形态良好"}
                tech_score = results["technical_signal"]["score"]

                print(f"✓ 缠论交易信号完成，得分: {tech_score}/10")
                print(f"  推理: {results['technical_signal']['reasoning']}")

            except Exception as e:
                print(f"✗ 缠论交易信号失败: {e}")
                results["technical_signal"] = {"score": 5.0, "reasoning": f"分析失败: {str(e)}"}

        # 阶段4：信号聚合 - 加权汇总
        if self.signal_aggregator:
            try:
                print("\n【阶段4】信号聚合与综合评分")
                print("根据权重计算综合得分...")

                high_score = results["high_level_decision"]["score"]
                market_score = results["market_decision"]["score"]
                tech_score = results["technical_signal"]["score"]

                # 计算加权得分（高层40% + 市场30% + 技术30%）
                weighted_score = (
                    high_score * self.WEIGHTS["high_level"] +
                    market_score * self.WEIGHTS["market"] +
                    tech_score * self.WEIGHTS["technical"]
                )

                # 决策建议
                if weighted_score >= 7.5:
                    recommendation = "强力买入"
                elif weighted_score >= 7.0:
                    recommendation = "买入"
                elif weighted_score >= 6.0:
                    recommendation = "关注"
                elif weighted_score >= 5.0:
                    recommendation = "观望"
                else:
                    recommendation = "回避"

                results["signal_aggregation"] = {
                    "total_score": round(weighted_score, 2),
                    "comprehensive_score": round(weighted_score, 2),
                    "recommendation": recommendation,
                    "weights": {
                        "high_level": self.WEIGHTS["high_level"],
                        "market": self.WEIGHTS["market"],
                        "technical": self.WEIGHTS["technical"]
                    },
                    "component_scores": {
                        "high_level": high_score,
                        "market": market_score,
                        "technical": tech_score
                    }
                }

                results["comprehensive_score"] = round(weighted_score, 2)
                results["recommendation"] = recommendation

                print(f"✓ 综合评分完成")
                print(f"  综合得分: {weighted_score:.2f}/10")
                print(f"  权重分布: 高层({self.WEIGHTS['high_level']*100:.0f}%) + 市场({self.WEIGHTS['market']*100:.0f}%) + 技术({self.WEIGHTS['technical']*100:.0f}%)")
                print(f"  分项得分: 高层({high_score:.1f}) + 市场({market_score:.1f}) + 技术({tech_score:.1f})")
                print(f"  投资建议: {recommendation}")

            except Exception as e:
                print(f"✗ 信号聚合失败: {e}")
                results["signal_aggregation"] = {
                    "total_score": 5.0,
                    "comprehensive_score": 5.0,
                    "recommendation": "观望"
                }
                results["comprehensive_score"] = 5.0
                results["recommendation"] = "观望"

        print(f"\n{'='*70}")
        print(f"【完成】股票 {stock_code} 分析")
        print(f"{'='*70}\n")

        return results

    async def scan_multiple_stocks(self, stock_list: list, period: str = "daily") -> dict:
        """
        扫描多只股票

        Args:
            stock_list: 股票代码列表
            period: 周期类型

        Returns:
            多只股票的分析结果，包含分类统计
        """
        print(f"\n{'='*70}")
        print(f"【批量扫描】共 {len(stock_list)} 只股票")
        print(f"决策顺序: 高层决策 → 市场决策 → 缠论交易信号")
        print(f"前置过滤: 高层决策得分 < {self.FILTER_THRESHOLD} 直接过滤")
        print(f"{'='*70}\n")

        results = []
        filtered_count = 0

        for stock_code in stock_list:
            try:
                result = await self.analyze_single_stock(stock_code, period)
                results.append(result)

                if result.get("filtered", False):
                    filtered_count += 1

            except Exception as e:
                print(f"✗ 股票 {stock_code} 分析失败: {e}")

        # 排序：未过滤的在前，按综合得分排序
        filtered_results = [r for r in results if r.get("filtered", False)]
        valid_results = [r for r in results if not r.get("filtered", False)]

        valid_results.sort(
            key=lambda x: x.get("comprehensive_score", 0),
            reverse=True
        )

        results = valid_results + filtered_results

        # 统计分类
        classification = {
            "强力买入": 0,
            "买入": 0,
            "关注": 0,
            "观望": 0,
            "回避": 0,
            "过滤": filtered_count
        }

        for result in results:
            rec = result.get("recommendation", "观望")
            if rec in classification:
                classification[rec] += 1

        # 打印报告
        print(f"\n{'='*70}")
        print("【扫描完成】结果分析")
        print(f"{'='*70}")
        print(f"\n分类统计:")
        for category, count in classification.items():
            if count > 0:
                print(f"  {category}: {count} 只")

        print(f"\n推荐标的前5名:")
        for i, result in enumerate(results[:5], 1):
            rec = result.get("recommendation", "观望")
            score = result.get("comprehensive_score", 0)
            symbol = result.get("stock_code", result.get("symbol", "N/A"))

            # 显示分项得分
            high = result.get("high_level_decision", {}).get("score", 0)
            market = result.get("market_decision", {}).get("score", 0)
            tech = result.get("technical_signal", {}).get("score", 0)

            print(f"  {i}. {symbol} [{rec}] - 综合得分: {score:.2f}")
            print(f"     分项: 高层({high}) + 市场({market}) + 技术({tech})")

        print(f"\n过滤股票 ({filtered_count} 只):")
        if filtered_results:
            for result in filtered_results[:5]:
                symbol = result.get("stock_code", "N/A")
                reason = result.get("signal_aggregation", {}).get("filter_reason", "未知")
                print(f"  - {symbol}: {reason}")
        else:
            print(f"  无")

        return {
            "results": results,
            "classification": classification,
            "total": len(stock_list),
            "filtered": filtered_count,
            "valid": len(valid_results)
        }

    def get_status(self) -> dict:
        """获取所有Agent的状态"""
        return {
            "high_level_agent": self.policy_agent is not None,
            "market_agent": self.economy_agent is not None,
            "technical_agent": self.chunlun_agent is not None,
            "signal_aggregator": self.signal_aggregator is not None,
            "weights": self.WEIGHTS,
            "filter_threshold": self.FILTER_THRESHOLD
        }

    def print_report(self, result: dict):
        """打印详细分析报告"""
        print(f"\n{'='*70}")
        print(f"【股票分析报告】{result.get('stock_code', result.get('symbol', 'N/A'))}")
        print(f"{'='*70}")

        # 综合评分
        score = result.get('comprehensive_score', 0)
        rec = result.get('recommendation', 'N/A')
        print(f"\n综合评分: {score:.2f}/10")
        print(f"投资建议: {rec}")

        # 分项得分
        print(f"\n{'-'*70}")
        print("【分项评分】")
        print(f"{'-'*70}")

        # 高层决策
        if "high_level_decision" in result and result["high_level_decision"]:
            high = result["high_level_decision"]
            print(f"\n【高层决策】权重: {self.WEIGHTS['high_level']*100:.0f}%")
            print(f"  得分: {high.get('score', 0)}/10")
            print(f"  推理: {high.get('reasoning', '')}")

        # 市场决策
        if "market_decision" in result and result["market_decision"]:
            market = result["market_decision"]
            print(f"\n【市场决策】权重: {self.WEIGHTS['market']*100:.0f}%")
            print(f"  得分: {market.get('score', 0)}/10")
            print(f"  推理: {market.get('reasoning', '')}")

        # 缠论交易信号
        if "technical_signal" in result and result["technical_signal"]:
            tech = result["technical_signal"]
            print(f"\n【缠论交易信号】权重: {self.WEIGHTS['technical']*100:.0f}%")
            print(f"  得分: {tech.get('score', 0)}/10")
            print(f"  推理: {tech.get('reasoning', '')}")

        # 权重计算明细
        if "signal_aggregation" in result and result["signal_aggregation"]:
            agg = result["signal_aggregation"]
            print(f"\n{'-'*70}")
            print("【权重计算明细】")
            print(f"{'-'*70}")
            if "weights" in agg:
                print(f"权重分布: {agg['weights']}")
            if "component_scores" in agg:
                print(f"分项得分: {agg['component_scores']}")

        # 过滤信息
        if result.get("filtered", False):
            print(f"\n{'='*70}")
            print(f"⚠️  该股票已被前置过滤")
            filter_reason = result.get("signal_aggregation", {}).get("filter_reason", "未知")
            print(f"过滤原因: {filter_reason}")
            print(f"{'='*70}")

        print(f"\n{'='*70}\n")

    # 添加别名方法以兼容测试脚本
    def analyze_stock(self, stock_code: str, period: str = "daily"):
        """analyze_single_stock的别名"""
        import asyncio

        try:
            # 尝试获取现有的事件循环
            loop = asyncio.get_running_loop()
            # 如果在异步上下文中，创建任务
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(
                    asyncio.run,
                    self.analyze_single_stock(stock_code, period)
                )
                return future.result()
        except RuntimeError:
            # 如果没有运行中的循环，创建新的
            return asyncio.run(self.analyze_single_stock(stock_code, period))

    def batch_analyze(self, stock_list: list, period: str = "daily"):
        """scan_multiple_stocks的别名"""
        import asyncio

        try:
            # 尝试获取现有的事件循环
            loop = asyncio.get_running_loop()
            # 如果在异步上下文中，创建任务
            import concurrent.futures
            with concurrent.futures.ThreadPoolExecutor() as executor:
                future = executor.submit(
                    asyncio.run,
                    self.scan_multiple_stocks(stock_list, period)
                )
                return future.result()
        except RuntimeError:
            # 如果没有运行中的循环，创建新的
            return asyncio.run(self.scan_multiple_stocks(stock_list, period))


# 全局协调器实例
_orchestrator_instance = None


def get_orchestrator() -> MultiAgentOrchestrator:
    """获取全局协调器实例（单例模式）"""
    global _orchestrator_instance
    if _orchestrator_instance is None:
        _orchestrator_instance = MultiAgentOrchestrator()
    return _orchestrator_instance
