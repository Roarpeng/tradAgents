"""
市场政策分析工具
结合市场经济形势与政策导向，筛选符合政策导向的行业/标的
"""
import json
import re
from langchain.tools import tool
from langchain.tools import ToolRuntime
from coze_coding_utils.runtime_ctx.context import new_context, Context
from coze_coding_dev_sdk import SearchClient
from langchain_core.messages import HumanMessage, SystemMessage

from src.utils.llm import get_llm_manager


def _analyze_policy_impact_internal(industry: str, ctx: Context) -> str:
    """
    内部函数：分析某行业的政策影响和市场前景
    """
    try:
        search_client = SearchClient(ctx=ctx)
        response = search_client.search(
            query=f"{industry}行业 政策 支持导向 发展前景",
            search_type="web",
            count=10,
            time_range="1m",
            need_summary=True
        )

        news_text = ""
        if response.web_items:
            for item in response.web_items[:5]:
                news_text += f"- {item.title}: {item.snippet}\n"

        if response.summary:
            news_text += f"\n政策摘要: {response.summary}\n"

        system_prompt = f"""你是专业的行业政策分析专家。请根据提供的{industry}行业相关政策信息，分析以下内容：

1. 当前政策导向：该行业是否受到政策支持、中性或打压？
2. 政策影响程度：政策对该行业的影响是重大、中等还是较小？
3. 投资建议：基于政策分析，该行业是否值得投资？适合的仓位比例是多少？
4. 风险提示：该行业可能面临的政策风险有哪些？

请用JSON格式返回分析结果，格式如下：
{{
  "policy_direction": "支持/中性/打压",
  "impact_level": "重大/中等/较小",
  "investment_advice": "值得投资/观望/规避",
  "recommended_position": "10%-30%的具体百分比",
  "risk_factors": ["风险1", "风险2"],
  "analysis_summary": "简要分析总结"
}}"""

        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"以下是{industry}行业的最新政策信息：\n\n{news_text}")
        ]

        manager = get_llm_manager()
        client = manager.get_client(tool_name="policy_analysis")

        llm_response = client.invoke(messages=messages)

        json_match = re.search(r'\{[\s\S]*\}', llm_response.content if isinstance(llm_response.content, str) else str(llm_response.content))

        if json_match:
            return json_match.group()
        else:
            analysis_result = {
                "policy_direction": "中性",
                "impact_level": "中等",
                "investment_advice": "观望",
                "recommended_position": "10%",
                "risk_factors": ["政策不确定性"],
                "analysis_summary": llm_response.content[:500] if isinstance(llm_response.content, str) else str(llm_response.content)[:500]
            }
            return json.dumps(analysis_result, ensure_ascii=False)

    except Exception as e:
        error_result = {
            "policy_direction": "未知",
            "impact_level": "未知",
            "investment_advice": "观望",
            "recommended_position": "5%",
            "risk_factors": [str(e)],
            "analysis_summary": "分析失败"
        }
        return json.dumps(error_result, ensure_ascii=False)


@tool
def search_policy_news(keyword: str, time_range: str = "7d", runtime: ToolRuntime = None) -> str:
    """
    搜索最新的政策新闻和市场导向信息
    """
    try:
        ctx = runtime.context if runtime else new_context(method="search_policy_news")

        client = SearchClient(ctx=ctx)

        query = f"{keyword} 政策 最新 新闻"
        response = client.search(
            query=query,
            search_type="web",
            count=5,
            time_range=time_range,
            need_summary=True
        )

        if not response.web_items:
            return f"未找到关于'{keyword}'的最新政策信息"

        results = []
        for item in response.web_items:
            results.append({
                "title": item.title,
                "url": item.url,
                "snippet": item.snippet,
                "summary": item.summary if hasattr(item, 'summary') else item.snippet,
                "publish_time": item.publish_time if hasattr(item, 'publish_time') else "未知",
                "site_name": item.site_name
            })

        result_dict = {
            "keyword": keyword,
            "time_range": time_range,
            "news_count": len(results),
            "summary": response.summary if hasattr(response, 'summary') else "",
            "news": results
        }

        return json.dumps(result_dict, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"搜索政策新闻失败: {str(e)}"


@tool
def analyze_policy_impact(industry: str, runtime: ToolRuntime = None) -> str:
    """
    分析某行业的政策影响和市场前景
    """
    try:
        ctx = runtime.context if runtime else new_context(method="analyze_policy_impact")

        return _analyze_policy_impact_internal(industry, ctx)

    except Exception as e:
        return f"分析政策影响失败: {str(e)}"


@tool
def check_stock_policy_fit(stock_code: str, stock_info: str, runtime: ToolRuntime = None) -> str:
    """
    检查个股是否符合当前政策导向
    """
    try:
        ctx = runtime.context if runtime else new_context(method="check_stock_policy_fit")

        info_dict = json.loads(stock_info)

        industry = info_dict.get('行业', '')
        if not industry:
            industry = info_dict.get('所属行业', '')

        if not industry:
            industry = "通用"

        policy_result = _analyze_policy_impact_internal(industry, ctx)

        policy_dict = json.loads(policy_result)

        result = {
            "stock_code": stock_code,
            "industry": industry,
            "policy_fit": {
                "policy_direction": policy_dict.get('policy_direction'),
                "impact_level": policy_dict.get('impact_level'),
                "investment_advice": policy_dict.get('investment_advice'),
                "recommended_position": policy_dict.get('recommended_position'),
                "is_recommended": policy_dict.get('policy_direction') == "支持"
            },
            "risk_factors": policy_dict.get('risk_factors', []),
            "analysis_summary": policy_dict.get('analysis_summary', '')
        }

        return json.dumps(result, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"检查政策匹配度失败: {str(e)}"


@tool
def get_hot_policy_industries(runtime: ToolRuntime = None) -> str:
    """
    获取当前热门政策支持的行业列表
    """
    try:
        ctx = runtime.context if runtime else new_context(method="get_hot_policy_industries")

        client = SearchClient(ctx=ctx)

        hot_keywords = ["半导体", "新能源", "人工智能", "生物医药", "高端制造", "数字经济", "军工"]

        results = []

        for keyword in hot_keywords:
            try:
                response = client.web_search(
                    query=f"{keyword} 政策 支持 2024",
                    count=3,
                    time_range="1m",
                    need_summary=True
                )

                if response.web_items:
                    results.append({
                        "industry": keyword,
                        "latest_news": [item.title for item in response.web_items[:2]],
                        "summary": response.summary if hasattr(response, 'summary') else ""
                    })
            except:
                continue

        return json.dumps(results, ensure_ascii=False, indent=2)

    except Exception as e:
        return f"获取热门政策行业失败: {str(e)}"
