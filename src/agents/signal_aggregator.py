"""
信号聚合 Agent
融合三个Agent的分析结果，建立加权评分机制，生成交易建议报告
"""
import os
import json
from typing import Annotated
from langchain.agents import create_agent
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage
from storage.memory.memory_saver import get_memory_saver

from src.utils.llm import get_llm_manager

LLM_CONFIG = "config/signal_aggregator_config.json"

MAX_MESSAGES = 20


def _windowed_messages(old, new):
    return add_messages(old, new)[-MAX_MESSAGES:]


class SignalAggregatorState(MessagesState):
    messages: Annotated[list[AnyMessage], _windowed_messages]


def build_signal_aggregator(ctx=None):
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    config_path = os.path.join(workspace_path, LLM_CONFIG)

    with open(config_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)
    
    manager = get_llm_manager()
    llm = manager.get_client(agent_name="signal_aggregator", ctx=ctx)

    from tools.email_alert_tool import send_buy_point_alert, send_scan_report_alert

    tools = [
        send_buy_point_alert,
        send_scan_report_alert,
    ]

    return create_agent(
        model=llm,
        system_prompt=cfg.get("sp"),
        tools=tools,
        checkpointer=get_memory_saver(),
        state_schema=SignalAggregatorState,
    )


def aggregate_signals(policy_result: dict, economy_result: dict, chunlun_result: dict) -> dict:
    policy_score = policy_result.get('policy_score', 50)
    economy_score = economy_result.get('economic_score', 50)
    chunlun_score = chunlun_result.get('chunlun_score', 50)

    comprehensive_score = (
        policy_score * 0.4 +
        economy_score * 0.3 +
        chunlun_score * 0.3
    )

    if comprehensive_score >= 85:
        recommendation = "强烈推荐"
    elif comprehensive_score >= 75:
        recommendation = "推荐"
    elif comprehensive_score >= 60:
        recommendation = "谨慎推荐"
    elif comprehensive_score >= 40:
        recommendation = "观望"
    else:
        recommendation = "规避"

    result = {
        "symbol": chunlun_result.get('symbol', ''),
        "name": chunlun_result.get('name', ''),
        "comprehensive_score": round(comprehensive_score, 2),
        "recommendation": recommendation,
        "policy_analysis": {
            "score": policy_score,
            "label": policy_result.get('policy_label', '未知'),
            "interpretation": policy_result.get('interpretation', '')
        },
        "economic_analysis": {
            "score": economy_score,
            "cycle": economy_result.get('economic_cycle', '未知'),
            "suggestion": economy_result.get('suggestion', '')
        },
        "chunlun_analysis": {
            "score": chunlun_score,
            "pattern": chunlun_result.get('pattern', '无'),
            "pivot_level": chunlun_result.get('pivot_level', '未知'),
            "entry_price": chunlun_result.get('entry_price', 0),
            "stop_loss": chunlun_result.get('stop_loss', 0),
            "take_profit": chunlun_result.get('take_profit', 0),
            "recommended_position": chunlun_result.get('recommended_position', '10%')
        },
        "risk_warning": generate_risk_warning(policy_result, economy_result, chunlun_result)
    }

    return result


def generate_risk_warning(policy_result: dict, economy_result: dict, chunlun_result: dict) -> list:
    warnings = []

    if policy_result.get('policy_score', 50) < 60:
        warnings.append("政策支持不足，需警惕政策风险")

    if economy_result.get('economic_score', 50) < 60:
        warnings.append("宏观经济环境不佳，需谨慎操作")

    if chunlun_result.get('chunlun_score', 50) < 70:
        warnings.append("技术形态不够理想，建议观望")

    return warnings
