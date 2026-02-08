"""
市场经济 Agent
实时监控宏观经济指标，跟踪行业高频数据与市场情绪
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

LLM_CONFIG = "config/economy_agent_config.json"

MAX_MESSAGES = 20


def _windowed_messages(old, new):
    return add_messages(old, new)[-MAX_MESSAGES:]


class EconomyAgentState(MessagesState):
    messages: Annotated[list[AnyMessage], _windowed_messages]


def build_economy_agent(ctx=None):
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    config_path = os.path.join(workspace_path, LLM_CONFIG)

    with open(config_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)
    
    manager = get_llm_manager()
    llm = manager.get_client(agent_name="economy_agent", ctx=ctx)

    from tools.economic_tool import (
        get_macro_indicators,
        analyze_economic_cycle,
        get_industry_data,
        search_market_news
    )

    tools = [
        get_macro_indicators,
        analyze_economic_cycle,
        get_industry_data,
        search_market_news,
    ]

    return create_agent(
        model=llm,
        system_prompt=cfg.get("sp"),
        tools=tools,
        checkpointer=get_memory_saver(),
        state_schema=EconomyAgentState,
    )
