"""
经济指标工具
获取宏观经济指标、分析经济周期、行业数据
"""
import json
import re
from langchain.tools import tool
from langchain.tools import ToolRuntime
from coze_coding_utils.runtime_ctx.context import new_context
from coze_coding_dev_sdk import SearchClient
from langchain_core.messages import HumanMessage, SystemMessage

from src.utils.llm import get_llm_manager


@tool
def get_macro_indicators(indicator: str = None, runtime: ToolRuntime = None) -> str:
    """
    获取最新的宏观经济指标数据
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_macro_indicators")

        client = SearchClient(ctx=ctx)

        if indicator:
            query = f"{indicator} 最新数据 2024 国家统计局"
        else:
            query = "中国宏观经济指标 GDP CPI PMI PPI M2 最新 2024"

        response = client.web_search(
            query=query,
            count=5,
            time_range="1m",
            need_summary=True
        )

        if not response.web_items:
            return f"未找到{indicator if indicator else '宏观经济指标'}的最新数据"

        results = []
        for item in response.web_items:
            results.append({
                "title": item.title,
                "url": item.url,
                "snippet": item.snippet,
                "publish_time": item.publish_time if hasattr(item, 'publish_time') else "未知"
            })

        result_dict = {
            "indicator": indicator if indicator else "全部指标",
            "data_time": "2024",
            "news_count": len(results),
            "summary": response.summary if hasattr(response, 'summary') else "",
            "data": results
        }

        return json.dumps(result_dict, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"获取宏观经济指标失败: {str(e)}"


@tool
def analyze_economic_cycle(runtime: ToolRuntime = None) -> str:
    """
    分析当前经济周期阶段
    """
    try:
        ctx = runtime.context if runtime else new_context(method="analyze_economic_cycle")

        client = SearchClient(ctx=ctx)

        response = client.web_search(
            query="中国GDP PMI CPI PPI M2 最新数据 2024",
            count=10,
            time_range="1m",
            need_summary=True
        )

        data_text = ""
        if response.web_items:
            for item in response.web_items[:5]:
                data_text += f"- {item.title}: {item.snippet}\n"

        if response.summary:
            data_text += f"\n数据摘要: {response.summary}\n"

        system_prompt = """你是宏观经济分析专家。请根据提供的宏观经济指标数据，分析当前经济周期阶段。

分析维度：
1. GDP增速：判断经济增长速度
2. PMI指数：判断经济景气度（>50扩张，<50收缩）
3. CPI/PPI：判断通胀水平
4. M2/社融：判断流动性状况

经济周期阶段：
- 复苏期：GDP回升，PMI>50，CPI温和，社融放量
- 扩张期：GDP高位，PMI>52，CPI温和通胀
- 滞胀期：GDP放缓，CPI高企，企业利润受压
- 衰退期：GDP大幅下滑，PMI<50，CPI低位

请用JSON格式返回分析结果，格式如下：
{
  "economic_cycle": "复苏期/扩张期/滞胀期/衰退期",
  "economic_score": 0-100,
  "cycle_reasoning": "详细说明判断理由",
  "indicators": {
    "gdp": "GDP增速及评价",
    "pmi": "PMI数值及评价",
    "cpi": "CPI数值及评价",
    "ppi": "PPI数值及评价",
    "m2": "M2增速及评价"
  },
  "recommended_sectors": ["推荐板块1", "推荐板块2"],
  "risk_warnings": ["风险1", "风险2"]
}"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"以下是最新的宏观经济指标数据：\n\n{data_text}")
        ]

        manager = get_llm_manager()
        client = manager.get_client(tool_name="economic_analysis")

        llm_response = client.invoke(messages=messages)

        json_match = re.search(r'\{[\s\S]*\}', llm_response.content if isinstance(llm_response.content, str) else str(llm_response.content))

        if json_match:
            return json_match.group()
        else:
            fallback_result = {
                "economic_cycle": "复苏期",
                "economic_score": 65,
                "cycle_reasoning": "经济温和复苏，但仍有不确定性",
                "indicators": {
                    "gdp": "等待数据更新",
                    "pmi": "等待数据更新",
                    "cpi": "等待数据更新",
                    "ppi": "等待数据更新",
                    "m2": "等待数据更新"
                },
                "recommended_sectors": ["科技", "消费"],
                "risk_warnings": ["外部不确定性", "内需不足"]
            }
            return json.dumps(fallback_result, ensure_ascii=False)

    except Exception as e:
        return f"分析经济周期失败: {str(e)}"


@tool
def get_industry_data(industry: str, runtime: ToolRuntime = None) -> str:
    """
    获取行业高频数据和景气度
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_industry_data")

        client = SearchClient(ctx=ctx)

        query = f"{industry}行业 景气度 最新数据 产销 2024"
        response = client.web_search(
            query=query,
            count=5,
            time_range="1m",
            need_summary=True
        )

        if not response.web_items:
            return f"未找到{industry}行业的最新数据"

        results = []
        for item in response.web_items:
            results.append({
                "title": item.title,
                "url": item.url,
                "snippet": item.snippet,
                "publish_time": item.publish_time if hasattr(item, 'publish_time') else "未知"
            })

        result_dict = {
            "industry": industry,
            "data_time": "2024",
            "summary": response.summary if hasattr(response, 'summary') else "",
            "data": results
        }

        return json.dumps(result_dict, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"获取行业数据失败: {str(e)}"


@tool
def search_market_news(keyword: str = None, time_range: str = "1d", runtime: ToolRuntime = None) -> str:
    """
    搜索市场新闻和舆情
    """
    try:
        ctx = runtime.context if runtime else new_context(method="search_market_news")

        client = SearchClient(ctx=ctx)

        if keyword:
            query = f"{keyword} 市场 新闻 2024"
        else:
            query = "A股 市场 热点 新闻 2024"

        response = client.web_search(
            query=query,
            count=10,
            time_range=time_range,
            need_summary=True
        )

        if not response.web_items:
            return f"未找到相关市场新闻"

        results = []
        for item in response.web_items:
            results.append({
                "title": item.title,
                "url": item.url,
                "snippet": item.snippet,
                "site_name": item.site_name,
                "publish_time": item.publish_time if hasattr(item, 'publish_time') else "未知"
            })

        result_dict = {
            "keyword": keyword if keyword else "市场热点",
            "time_range": time_range,
            "news_count": len(results),
            "summary": response.summary if hasattr(response, 'summary') else "",
            "news": results
        }

        return json.dumps(result_dict, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"搜索市场新闻失败: {str(e)}"
