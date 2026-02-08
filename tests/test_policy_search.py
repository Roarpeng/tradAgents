"""
测试政策搜索工具修复
"""

import sys
import os
import json

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from tools.policy_analysis_tool import search_policy_news


def test_search_policy_news():
    """测试搜索政策新闻功能"""
    print("\n" + "="*70)
    print("测试搜索政策新闻")
    print("="*70)

    try:
        # 测试1: 带时间范围参数
        print("\n测试1: 搜索近期政策热点（7天内）")
        result = search_policy_news.invoke({
            "keyword": "近期政策热点",
            "time_range": "7d"
        })

        # 检查是否成功
        if "搜索政策新闻失败" in result:
            print("❌ 失败: 仍然存在错误")
            print(f"返回结果: {result}")
            return False

        data = json.loads(result)
        print(f"✓ 成功搜索到 {data.get('news_count', 0)} 条新闻")
        print(f"  关键词: {data.get('keyword', '')}")
        print(f"  时间范围: {data.get('time_range', '')}")

        if data.get('news'):
            print(f"  前2条新闻:")
            for i, news in enumerate(data['news'][:2], 1):
                print(f"    {i}. {news.get('title', 'N/A')}")
                print(f"       来源: {news.get('site_name', 'N/A')}")
                print(f"       摘要: {news.get('snippet', 'N/A')[:80]}...")

        # 测试2: 不带时间范围参数
        print("\n测试2: 搜索新能源政策（不指定时间范围）")
        result2 = search_policy_news.invoke({
            "keyword": "新能源政策"
        })

        if "搜索政策新闻失败" in result2:
            print("❌ 失败: 仍然存在错误")
            print(f"返回结果: {result2}")
            return False

        data2 = json.loads(result2)
        print(f"✓ 成功搜索到 {data2.get('news_count', 0)} 条新闻")
        print(f"  关键词: {data2.get('keyword', '')}")

        print("\n✅ 所有测试通过！")
        return True

    except Exception as e:
        print(f"❌ 测试失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_search_policy_news()
    sys.exit(0 if success else 1)
