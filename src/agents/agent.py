"""校园事务 AI 问答助手 Agent 主逻辑。

- 通过 create_agent 构建 Agent；
- 工具：campus_knowledge_search（官方知识库RAG检索）+ campus_web_search（联网搜索）；
- 记忆：基于 checkpointer 的滑动窗口短期记忆（默认保留最近 20 轮对话）。
"""

import os
import json
from typing import Annotated

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langgraph.graph import MessagesState
from langgraph.graph.message import add_messages
from langchain_core.messages import AnyMessage
from coze_coding_utils.runtime_ctx.context import default_headers

from storage.memory.memory_saver import get_memory_saver
from tools.campus_knowledge_tool import campus_knowledge_search
from tools.campus_web_search_tool import campus_web_search

LLM_CONFIG = "config/agent_llm_config.json"

# 默认保留最近 20 轮对话 (40 条消息)
MAX_MESSAGES = 40


def _windowed_messages(old, new):
    """滑动窗口: 只保留最近 MAX_MESSAGES 条消息"""
    return add_messages(old, new)[-MAX_MESSAGES:]  # type: ignore


class AgentState(MessagesState):
    messages: Annotated[list[AnyMessage], _windowed_messages]


def build_agent(ctx=None):
    workspace_path = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    config_path = os.path.join(workspace_path, LLM_CONFIG)

    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    # 模型凭据解析优先级（便于本地独立部署）：
    # 1) 平台沙箱环境变量（COZE_*）；2) 本机自定义环境变量（CAMPUS_AI_*）；
    # 3) 配置文件 config/agent_llm_config.json 中的可选字段 api_key/base_url。
    api_key = (
        os.getenv("COZE_WORKLOAD_IDENTITY_API_KEY")
        or os.getenv("CAMPUS_AI_API_KEY")
        or cfg["config"].get("api_key")
        or os.getenv("OPENAI_API_KEY")
    )
    base_url = (
        os.getenv("COZE_INTEGRATION_MODEL_BASE_URL")
        or os.getenv("CAMPUS_AI_BASE_URL")
        or cfg["config"].get("base_url")
        or os.getenv("OPENAI_BASE_URL")
    )
    model = os.getenv("CAMPUS_AI_MODEL") or cfg["config"].get("model")

    llm_kwargs = dict(
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=cfg["config"].get("temperature", 0.7),
        streaming=True,
        timeout=cfg["config"].get("timeout", 600),
        extra_body={
            "thinking": {
                "type": cfg["config"].get("thinking", "disabled")
            }
        },
    )
    headers = default_headers(ctx) if ctx else {}
    if headers:
        llm_kwargs["default_headers"] = headers

    llm = ChatOpenAI(**llm_kwargs)

    return create_agent(
        model=llm,
        system_prompt=cfg.get("sp"),
        tools=[campus_knowledge_search, campus_web_search],
        checkpointer=get_memory_saver(),
        state_schema=AgentState,
    )