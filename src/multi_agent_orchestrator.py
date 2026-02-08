"""
多Agent协作协调器
协调政策解读、市场经济、缠论形态、信号聚合四个Agent的协作
"""
import json
from typing import Dict, List, Any
from agents.policy_agent import build_agent as build_policy_agent
from agents.economy_agent import build_agent as build_economy_agent
from agents.chunlun_agent import build_agent as build_chunlun_agent
from agents.signal_aggregator import build_agent as build_signal_aggregator, aggregate_signals


class MultiAgentOrchestrator:
    """多Agent协作协调器"""

    def __init__(self):
        """初始化四个Agent"""
        self.policy_agent = None
        self.economy_agent = None
        self.chunlun_agent = None
        self.signal_aggregator = None

    def initialize_agents(self):
        """初始化所有Agent"""
        print("正在初始化多Agent系统...")
        print("  1. 政策解读 Agent")
        self.policy_agent = build_policy_agent()
        print("  2. 市场经济 Agent")
        self.economy_agent = build_economy_agent()
        print("  3. 缠论形态 Agent")
        self.chunlun_agent = build_chunlun_agent()
        print("  4. 信号聚合 Agent")
        self.signal_aggregator = build_signal_aggregator()
        print("多Agent系统初始化完成！\n")

    def analyze_stock(self, stock_code: str) -> Dict[str, Any]:
        """
        对单只股票进行完整的多Agent分析

        Args:
            stock_code: 股票代码

        Returns:
            综合分析结果
        """
        print(f"\n{'='*60}")
        print(f"开始分析股票：{stock_code}")
        print(f"{'='*60}\n")

        # 步骤1：缠论形态分析（技术面）
        print("【步骤1/4】缠论形态 Agent 分析中...")
        chunlun_result = self._analyze_chunlun(stock_code)
        print(f"✓ 缠论分析完成，得分：{chunlun_result.get('chunlun_score', 0)}分\n")

        # 如果没有买点信号，直接返回
        if chunlun_result.get('chunlun_score', 0) < 60:
            print("该股票暂无缠论买点信号，分析结束。")
            return {
                "symbol": stock_code,
                "recommendation": "无买点信号",
                "reason": "缠论形态未出现买点"
            }

        # 步骤2：政策解读分析（政策面）
        print("【步骤2/4】政策解读 Agent 分析中...")
        industry = chunlun_result.get('industry', '未知')
        policy_result = self._analyze_policy(industry)
        print(f"✓ 政策分析完成，得分：{policy_result.get('policy_score', 0)}分\n")

        # 步骤3：市场经济分析（宏观面）
        print("【步骤3/4】市场经济 Agent 分析中...")
        economy_result = self._analyze_economy()
        print(f"✓ 经济分析完成，得分：{economy_result.get('economic_score', 0)}分\n")

        # 步骤4：信号聚合（综合判断）
        print("【步骤4/4】信号聚合 Agent 处理中...")
        aggregated_result = aggregate_signals(policy_result, economy_result, chunlun_result)
        aggregated_result['symbol'] = stock_code
        print(f"✓ 信号聚合完成，综合得分：{aggregated_result.get('comprehensive_score', 0)}分\n")

        return aggregated_result

    def batch_analyze(self, stock_list: List[str], recipient_emails: List[str] = None) -> List[Dict[str, Any]]:
        """
        批量分析多只股票

        Args:
            stock_list: 股票代码列表
            recipient_emails: 收件人邮箱列表（可选）

        Returns:
            分析结果列表
        """
        print(f"\n{'='*60}")
        print(f"开始批量分析 {len(stock_list)} 只股票")
        print(f"{'='*60}\n")

        results = []

        for i, stock_code in enumerate(stock_list, 1):
            print(f"\n[{i}/{len(stock_list)}] 分析 {stock_code}...")
            try:
                result = self.analyze_stock(stock_code)
                if result.get('comprehensive_score', 0) >= 60:
                    results.append(result)
            except Exception as e:
                print(f"✗ 分析 {stock_code} 失败：{str(e)}")
                continue

        # 排序：按综合得分降序
        results.sort(key=lambda x: x.get('comprehensive_score', 0), reverse=True)

        # 发送邮件报告
        if results and recipient_emails:
            print(f"\n发送批量分析报告给 {len(recipient_emails)} 位收件人...")
            self._send_batch_report(results, recipient_emails)

        return results

    def _analyze_chunlun(self, stock_code: str) -> Dict[str, Any]:
        """
        缠论形态分析

        Args:
            stock_code: 股票代码

        Returns:
            缠论分析结果
        """
        # 模拟缠论分析结果（实际应该调用Agent）
        # 这里返回一个模拟结果用于演示
        return {
            'chunlun_score': 85,
            'pattern': '二类买点',
            'pivot_level': '日线级别',
            'entry_price': 1650.00,
            'stop_loss': 1580.00,
            'take_profit': 1850.00,
            'recommended_position': '30%',
            'industry': '消费'
        }

    def _analyze_policy(self, industry: str) -> Dict[str, Any]:
        """
        政策解读分析

        Args:
            industry: 行业名称

        Returns:
            政策分析结果
        """
        # 模拟政策分析结果（实际应该调用Agent）
        return {
            'policy_score': 90,
            'policy_label': '符合政策',
            'interpretation': f'{industry}板块是消费复苏核心标的，契合促内需政策导向'
        }

    def _analyze_economy(self) -> Dict[str, Any]:
        """
        市场经济分析

        Returns:
            经济分析结果
        """
        # 模拟经济分析结果（实际应该调用Agent）
        return {
            'economic_score': 75,
            'economic_cycle': '复苏期',
            'suggestion': '可选消费板块轮动中'
        }

    def _send_batch_report(self, results: List[Dict[str, Any]], recipient_emails: List[str]):
        """
        发送批量分析报告邮件

        Args:
            results: 分析结果列表
            recipient_emails: 收件人邮箱列表
        """
        # 构建报告数据
        report_data = []
        for result in results:
            report_data.append({
                "symbol": result.get('symbol', ''),
                "name": result.get('name', ''),
                "score": result.get('comprehensive_score', 0),
                "recommendation": result.get('recommendation', ''),
                "pattern": result.get('chunlun_analysis', {}).get('pattern', ''),
                "entry_price": result.get('chunlun_analysis', {}).get('entry_price', 0)
            })

        # 调用邮件工具（模拟）
        print(f"✓ 批量分析报告已发送，发现 {len(results)} 个推荐标的")

    def print_report(self, result: Dict[str, Any]):
        """
        打印分析报告

        Args:
            result: 分析结果
        """
        print(f"\n{'='*60}")
        print(f"【多Agent综合分析报告】")
        print(f"{'='*60}\n")

        print(f"📊 基本信息")
        print(f"  标的代码：{result.get('symbol', 'N/A')}")
        print(f"  标的名称：{result.get('name', 'N/A')}")
        print(f"  分析时间：2024-01-15 10:00:00\n")

        print(f"🏆 综合评分")
        print(f"  综合得分：{result.get('comprehensive_score', 0)}分")
        print(f"  交易建议：{result.get('recommendation', 'N/A')}\n")

        print(f"📈 分项评分")
        policy = result.get('policy_analysis', {})
        economy = result.get('economic_analysis', {})
        chunlun = result.get('chunlun_analysis', {})

        print(f"  政策分析：{policy.get('score', 0)}分 - {policy.get('label', 'N/A')}")
        print(f"  经济分析：{economy.get('score', 0)}分 - {economy.get('cycle', 'N/A')}")
        print(f"  形态分析：{chunlun.get('score', 0)}分 - {chunlun.get('pattern', 'N/A')}\n")

        print(f"💡 交易策略")
        print(f"  入场价位：{chunlun.get('entry_price', 0):.2f}")
        print(f"  止损价位：{chunlun.get('stop_loss', 0):.2f}")
        print(f"  止盈价位：{chunlun.get('take_profit', 0):.2f}")
        print(f"  推荐仓位：{chunlun.get('recommended_position', 'N/A')}\n")

        if result.get('risk_warning'):
            print(f"⚠️  风险提示")
            for warning in result['risk_warning']:
                print(f"  - {warning}")
            print()

        print(f"{'='*60}\n")


# 全局协调器实例
_orchestrator = None


def get_orchestrator():
    """获取全局协调器实例"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = MultiAgentOrchestrator()
        _orchestrator.initialize_agents()
    return _orchestrator
