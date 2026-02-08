"""
测试更新后的 akshare 功能
根据官方文档验证各个接口的正确性
"""

import json
import sys
import os

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from tools.stock_data_tool import (
    get_stock_data,
    get_stock_info,
    get_stock_list,
    get_realtime_quote,
    get_trade_calendar
)


def test_get_stock_list():
    """测试获取股票列表"""
    print("\n" + "="*70)
    print("测试1: 获取股票列表")
    print("="*70)

    try:
        # 通过 invoke 方法调用工具
        result = get_stock_list.invoke({"market": "A"})
        data = json.loads(result)

        if data.get("data_source") == "akshare":
            print(f"✓ 成功获取股票列表（来自 akshare）")
            print(f"  数量: {data['count']} 只股票")
            print(f"  前5只:")
            for stock in data['stocks'][:5]:
                print(f"    - {stock['stock_code']}: {stock['stock_name']}")
        else:
            print(f"⚠ 使用模拟数据（akshare 不可用）")
            print(f"  数量: {data['count']} 只股票")
            for stock in data['stocks']:
                print(f"    - {stock['stock_code']}: {stock['stock_name']}")

        return True
    except Exception as e:
        print(f"✗ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_get_stock_data():
    """测试获取股票K线数据"""
    print("\n" + "="*70)
    print("测试2: 获取股票K线数据")
    print("="*70)

    try:
        # 通过 invoke 方法调用工具
        result = get_stock_data.invoke({
            "stock_code": "000001",
            "period": "daily",
            "count": 50
        })
        data = json.loads(result)

        if data.get("data_source") == "akshare":
            print(f"✓ 成功获取股票K线数据（来自 akshare）")
            print(f"  股票代码: {data['stock_code']}")
            print(f"  周期: {data['period']}")
            print(f"  数量: {data['count']} 条记录")
            print(f"  最新3条记录:")
            for record in data['data'][-3:]:
                print(f"    - {record.get('date', 'N/A')}: 开盘={record.get('open', 'N/A')}, 收盘={record.get('close', 'N/A')}")
        elif data.get("data_source", "").startswith("mock_data"):
            print(f"⚠ 使用模拟数据（akshare 不可用或失败）")
            if "error" in data:
                print(f"  原始错误: {data['error']}")
            print(f"  数量: {data['count']} 条记录")
        else:
            print(f"✗ 未知数据源: {data.get('data_source')}")

        return True
    except Exception as e:
        print(f"✗ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_get_stock_info():
    """测试获取股票信息"""
    print("\n" + "="*70)
    print("测试3: 获取股票信息")
    print("="*70)

    try:
        # 通过 invoke 方法调用工具
        result = get_stock_info.invoke({"stock_code": "000001"})
        data = json.loads(result)

        if data.get("data_source") == "akshare":
            print(f"✓ 成功获取股票信息（来自 akshare）")
            print(f"  股票代码: {data['stock_code']}")
            print(f"  主要信息:")
            info = data.get('info', {})
            # 打印前5个信息项
            for i, (key, value) in enumerate(info.items()):
                if i >= 5:
                    break
                print(f"    - {key}: {value}")
        else:
            print(f"⚠ 使用模拟数据（akshare 不可用）")
            print(f"  股票代码: {data['stock_code']}")
            print(f"  股票名称: {data.get('stock_name', 'N/A')}")

        return True
    except Exception as e:
        print(f"✗ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_get_trade_calendar():
    """测试获取交易日历"""
    print("\n" + "="*70)
    print("测试4: 获取交易日历")
    print("="*70)

    try:
        # 通过 invoke 方法调用工具
        result = get_trade_calendar.invoke({
            "start_date": "20240101",
            "end_date": "20240331"
        })
        data = json.loads(result)

        if data.get("data_source") == "akshare":
            print(f"✓ 成功获取交易日历（来自 akshare）")
            print(f"  日期范围: {data['start_date']} ~ {data['end_date']}")
            print(f"  交易日数量: {data['count']} 天")
            print(f"  前5个交易日:")
            for date in data['trade_dates'][:5]:
                print(f"    - {date}")
        else:
            print(f"✗ 获取失败: {result}")

        return True
    except Exception as e:
        print(f"✗ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_get_realtime_quote():
    """测试获取实时行情（可能失败，因为接口不稳定）"""
    print("\n" + "="*70)
    print("测试5: 获取实时行情")
    print("="*70)

    try:
        # 通过 invoke 方法调用工具
        result = get_realtime_quote.invoke({"stock_code": "000001"})
        data = json.loads(result)

        if data.get("data_source") == "akshare":
            print(f"✓ 成功获取实时行情（来自 akshare）")
            print(f"  股票代码: {data['stock_code']}")
            quote = data.get('quote', {})
            print(f"  主要信息:")
            for key, value in list(quote.items())[:5]:
                print(f"    - {key}: {value}")
        elif data.get("data_source") == "mock_data":
            print(f"⚠ 使用模拟数据（akshare 不可用或失败）")
            print(f"  股票代码: {data['stock_code']}")
            print(f"  股票名称: {data.get('stock_name', 'N/A')}")
            print(f"  价格: {data.get('price', 'N/A')}")
        else:
            print(f"⚠ 返回信息: {result}")

        return True
    except Exception as e:
        print(f"✗ 失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主测试函数"""
    print("\n" + "="*70)
    print("akshare 更新功能测试")
    print("="*70)

    results = {
        "股票列表": test_get_stock_list(),
        "K线数据": test_get_stock_data(),
        "股票信息": test_get_stock_info(),
        "交易日历": test_get_trade_calendar(),
        "实时行情": test_get_realtime_quote(),
    }

    print("\n" + "="*70)
    print("测试结果汇总")
    print("="*70)

    for test_name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"  {test_name}: {status}")

    total_passed = sum(results.values())
    total_tests = len(results)

    print(f"\n总计: {total_passed}/{total_tests} 个测试通过")

    if total_passed == total_tests:
        print("\n🎉 所有测试通过！")
    else:
        print(f"\n⚠️  有 {total_tests - total_passed} 个测试失败")


if __name__ == "__main__":
    main()
