"""
政策解读 Agent
深度解读国家重大经济战略，建立政策-行业-标的映射库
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

from tools.policy_analysis_tool import (
    search_policy_news,
    analyze_policy_impact,
    get_hot_policy_industries
)

LLM_CONFIG = "config/policy_agent_config.json"

MAX_MESSAGES = 20


def _windowed_messages(old, new):
    return add_messages(old, new)[-MAX_MESSAGES:]


class PolicyAgentState(MessagesState):
    messages: Annotated[list[AnyMessage], _windowed_messages]


def build_policy_agent(ctx=None):
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    config_path = os.path.join(workspace_path, LLM_CONFIG)

    with open(config_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)
    
    manager = get_llm_manager()
    llm = manager.get_client(agent_name="policy_agent", ctx=ctx)

    tools = [
        search_policy_news,
        analyze_policy_impact,
        get_hot_policy_industries,
    ]

    return create_agent(
        model=llm,
        system_prompt=cfg.get("sp"),
        tools=tools,
        checkpointer=get_memory_saver(),
        state_schema=PolicyAgentState,
    )
