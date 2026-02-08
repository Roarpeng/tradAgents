"""
缠论量化交易分析师 Agent
基于缠论理论，结合政策分析，提供股票交易信号和建议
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

from tools.stock_data_tool import get_stock_data, get_stock_info, get_stock_list
from tools.chan_lun_analysis_tool import analyze_chan_lun, scan_buy_points
from tools.policy_analysis_tool import search_policy_news, analyze_policy_impact, check_stock_policy_fit, get_hot_policy_industries
from tools.email_alert_tool import send_buy_point_alert, send_scan_report_alert

LLM_CONFIG = "config/agent_llm_config.json"

MAX_MESSAGES = 40


def _windowed_messages(old, new):
    return add_messages(old, new)[-MAX_MESSAGES:]


class AgentState(MessagesState):
    messages: Annotated[list[AnyMessage], _windowed_messages]


def build_agent(ctx=None):
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    config_path = os.path.join(workspace_path, LLM_CONFIG)

    with open(config_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)
    
    manager = get_llm_manager()
    llm = manager.get_client(agent_name="agent", ctx=ctx)

    tools_list = [
        get_stock_data,
        get_stock_info,
        get_stock_list,
        analyze_chan_lun,
        scan_buy_points,
        search_policy_news,
        analyze_policy_impact,
        check_stock_policy_fit,
        get_hot_policy_industries,
        send_buy_point_alert,
        send_scan_report_alert,
    ]

    return create_agent(
        model=llm,
        system_prompt=cfg.get("sp"),
        tools=tools_list,
        checkpointer=get_memory_saver(),
        state_schema=AgentState,
    )
