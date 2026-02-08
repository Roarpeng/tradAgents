"""
缠论形态 Agent
精通缠论108课，精准识别分型、笔、线段、中枢、买卖点、背驰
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

LLM_CONFIG = "config/chunlun_agent_config.json"

MAX_MESSAGES = 30


def _windowed_messages(old, new):
    return add_messages(old, new)[-MAX_MESSAGES:]


class ChunlunAgentState(MessagesState):
    messages: Annotated[list[AnyMessage], _windowed_messages]


def build_chunlun_agent(ctx=None):
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    config_path = os.path.join(workspace_path, LLM_CONFIG)

    with open(config_path, 'r', encoding='utf-8') as f:
        cfg = json.load(f)
    
    manager = get_llm_manager()
    llm = manager.get_client(agent_name="chunlun_agent", ctx=ctx)

    from tools.stock_data_tool import get_stock_data, get_stock_info, get_stock_list
    from tools.chan_lun_analysis_tool import analyze_chan_lun, scan_buy_points

    tools = [
        get_stock_data,
        get_stock_info,
        get_stock_list,
        analyze_chan_lun,
        scan_buy_points,
    ]

    return create_agent(
        model=llm,
        system_prompt=cfg.get("sp"),
        tools=tools,
        checkpointer=get_memory_saver(),
        state_schema=ChunlunAgentState,
    )
