"""
多Agent协作测试用例
验证四个Agent之间的协作是否正常工作
"""
import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.agents.multi_agent_orchestrator import get_orchestrator


def test_single_stock_analysis():
    """测试单只股票分析"""
    print("\n" + "="*70)
    print("测试用例1：单只股票分析")
    print("="*70)

    try:
        # 获取协调器实例
        orchestrator = get_orchestrator()

        # 分析单只股票
        result = orchestrator.analyze_stock("600519")

        # 验证结果结构
        assert "symbol" in result, "缺少symbol字段"
        assert "comprehensive_score" in result, "缺少comprehensive_score字段"
        assert "recommendation" in result, "缺少recommendation字段"
        assert "high_level_decision" in result, "缺少high_level_decision字段"
        assert "market_decision" in result, "缺少market_decision字段"
        assert "technical_signal" in result, "缺少technical_signal字段"

        # 打印报告
        orchestrator.print_report(result)

        print("✅ 测试用例1通过：单只股票分析成功\n")
        return True

    except Exception as e:
        print(f"❌ 测试用例1失败：{str(e)}\n")
        return False


def test_batch_analysis():
    """测试批量分析"""
    print("\n" + "="*70)
    print("测试用例2：批量分析")
    print("="*70)

    try:
        # 获取协调器实例
        orchestrator = get_orchestrator()

        # 批量分析股票列表
        stock_list = ["600519", "000001", "600036", "000858"]
        batch_result = orchestrator.batch_analyze(stock_list)

        # 验证结果结构
        assert isinstance(batch_result, dict), "结果应该是dict"
        assert "results" in batch_result, "缺少results字段"
        assert "classification" in batch_result, "缺少classification字段"

        results = batch_result["results"]
        assert isinstance(results, list), "results应该是列表"
        print(f"✓ 成功分析 {len(results)} 只股票")

        # 打印分类统计
        classification = batch_result.get("classification", {})
        print(f"\n分类统计:")
        for category, count in classification.items():
            if count > 0:
                print(f"  {category}: {count} 只")

        # 打印前3个结果
        valid_results = [r for r in results if not r.get("filtered", False)]
        print(f"\n推荐标的前3名:")
        for i, result in enumerate(valid_results[:3], 1):
            print(f"  {i}. {result.get('symbol', 'N/A')} - 得分: {result.get('comprehensive_score', 0):.2f} - 建议: {result.get('recommendation', 'N/A')}")

        print("\n✅ 测试用例2通过：批量分析成功\n")
        return True

    except Exception as e:
        print(f"❌ 测试用例2失败：{str(e)}\n")
        return False


def test_signal_aggregation():
    """测试信号聚合逻辑"""
    print("\n" + "="*70)
    print("测试用例3：信号聚合逻辑")
    print("="*70)

    try:
        from agents.signal_aggregator import aggregate_signals

        # 构造测试数据
        policy_result = {
            "policy_score": 90,
            "policy_label": "符合政策",
            "interpretation": "政策支持"
        }

        economy_result = {
            "economic_score": 75,
            "economic_cycle": "复苏期",
            "suggestion": "可选关注"
        }

        chunlun_result = {
            "symbol": "600519",
            "name": "贵州茅台",
            "chunlun_score": 85,
            "pattern": "二类买点",
            "pivot_level": "日线级别",
            "entry_price": 1650.00,
            "stop_loss": 1580.00,
            "take_profit": 1850.00,
            "recommended_position": "30%",
            "industry": "消费"
        }

        # 调用聚合函数
        aggregated = aggregate_signals(policy_result, economy_result, chunlun_result)

        # 验证聚合结果
        # 新的权重配置：高层40% + 市场30% + 技术30%
        expected_score = 90 * 0.40 + 75 * 0.30 + 85 * 0.30  # = 36 + 22.5 + 25.5 = 84
        actual_score = aggregated.get('comprehensive_score', 0)

        assert abs(actual_score - expected_score) < 0.1, f"综合得分计算错误：期望{expected_score}，实际{actual_score}"
        print(f"✓ 综合得分计算正确：{actual_score}分")

        assert aggregated.get('recommendation') == "推荐", "交易建议应该为'推荐'"
        print(f"✓ 交易建议正确：{aggregated.get('recommendation')}")

        # 验证各字段
        assert "policy_analysis" in aggregated
        assert "economic_analysis" in aggregated
        assert "chunlun_analysis" in aggregated
        print("✓ 所有必需字段都存在")

        print("\n✅ 测试用例3通过：信号聚合逻辑正确\n")
        return True

    except Exception as e:
        print(f"❌ 测试用例3失败：{str(e)}\n")
        import traceback
        traceback.print_exc()
        return False


def test_agent_initialization():
    """测试Agent初始化"""
    print("\n" + "="*70)
    print("测试用例4：Agent初始化")
    print("="*70)

    try:
        # 测试各个Agent能否正常初始化
        from src.agents.policy_agent import build_policy_agent
        from src.agents.economy_agent import build_economy_agent
        from src.agents.chunlun_agent import build_chunlun_agent
        from src.agents.signal_aggregator import build_signal_aggregator

        print("  1. 测试政策解读Agent初始化...")
        policy_agent = build_policy_agent()
        print("     ✓ 政策解读Agent初始化成功")

        print("  2. 测试市场经济Agent初始化...")
        economy_agent = build_economy_agent()
        print("     ✓ 市场经济Agent初始化成功")

        print("  3. 测试缠论形态Agent初始化...")
        chunlun_agent = build_chunlun_agent()
        print("     ✓ 缠论形态Agent初始化成功")

        print("  4. 测试信号聚合Agent初始化...")
        signal_agent = build_signal_aggregator()
        print("     ✓ 信号聚合Agent初始化成功")

        print("\n✅ 测试用例4通过：所有Agent初始化成功\n")
        return True

    except Exception as e:
        print(f"❌ 测试用例4失败：{str(e)}\n")
        import traceback
        traceback.print_exc()
        return False


def run_all_tests():
    """运行所有测试用例"""
    print("\n" + "="*70)
    print("开始运行多Agent协作测试套件")
    print("="*70)

    test_results = []

    # 运行测试用例
    test_results.append(("Agent初始化测试", test_agent_initialization()))
    test_results.append(("信号聚合逻辑测试", test_signal_aggregation()))
    test_results.append(("单只股票分析测试", test_single_stock_analysis()))
    test_results.append(("批量分析测试", test_batch_analysis()))

    # 统计结果
    print("\n" + "="*70)
    print("测试结果汇总")
    print("="*70)

    passed = sum(1 for _, result in test_results if result)
    total = len(test_results)

    for test_name, result in test_results:
        status = "✅ 通过" if result else "❌ 失败"
        print(f"  {test_name}: {status}")

    print(f"\n总计：{passed}/{total} 个测试用例通过")

    if passed == total:
        print("\n🎉 所有测试用例通过！多Agent协作系统工作正常。\n")
    else:
        print(f"\n⚠️  有 {total - passed} 个测试用例失败，请检查。\n")

    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
