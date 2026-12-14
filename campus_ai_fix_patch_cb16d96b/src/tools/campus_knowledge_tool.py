"""校园官方知识库检索工具（RAG 核心能力）。

优先通过 KnowledgeClient 对已导入的校园事务官方资料进行向量语义检索；
当平台知识库不可用（如独立部署场景）或检索无结果时，自动降级到本地资料库
assets/data/campus_pages.json，保证 Agent 在有官方资料的情况下仍能引用。
"""

import json
import os
import re
from pathlib import Path

from langchain.tools import tool
from coze_coding_dev_sdk import KnowledgeClient, Config
from coze_coding_utils.log.write_log import request_context
from coze_coding_utils.runtime_ctx.context import new_context

# 校园事务知识库数据集名称（导入官网资料时使用同一名称）
KNOWLEDGE_TABLE = "campus_affairs_knowledge"

# 单次检索返回的最大片段数
TOP_K = 5
# 最小相似度阈值（0-1），低于该分值的片段不返回
MIN_SCORE = 0.2

# 本地资料库文件（独立部署/平台不可用时的兜底数据源）
LOCAL_KB_FILE = "assets/data/campus_pages.json"


def _local_kb_search(query: str, top_k: int = 3) -> str:
    """本地资料库关键词检索兜底。

    对 assets/data/campus_pages.json（页面标题+正文）做简易关键词打分检索，
    返回匹配度最高的片段。文件不存在或内容为空时返回空字符串。
    """
    workspace = os.getenv("COZE_WORKSPACE_PATH", "/workspace/projects")
    path = Path(workspace) / LOCAL_KB_FILE
    if not path.exists():
        return ""
    try:
        pages = json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return ""
    if not isinstance(pages, list) or not pages:
        return ""

    qwords = [
        w for w in re.split(r"[\s,，。；;：:、/\\|]+", query) if len(w.strip()) >= 2
    ]
    if not qwords:
        qwords = [query.strip()]

    scored = []
    for page in pages:
        title = page.get("title", "") or ""
        text = page.get("text", "") or ""
        hay = (title + "\n" + text).lower()
        hit = sum(1 for w in qwords if w.lower() in hay)
        if hit > 0:
            scored.append((hit, page))

    scored.sort(key=lambda x: (x[0], len(x[1].get("text", ""))), reverse=True)
    if not scored:
        return ""

    parts = []
    for hit, page in scored[:top_k]:
        content = (page.get("text", "") or "").strip()
        source = page.get("url", "") or ""
        parts.append(f"[本地资料 | 命中 {hit}/{len(qwords)}]\n{content}\n来源: {source}")
    return "\n\n".join(parts)


def _platform_kb_available() -> bool:
    """判断平台知识库是否可用。

    平台知识库依赖 Coze 工作负载身份凭据（COZE_WORKLOAD_IDENTITY_API_KEY），
    独立部署（Railway/Render 等）时没有该凭据，调用 KnowledgeClient 会长时间
    挂起或失败，因此必须直接降级到本地资料库，保证秒级响应。
    """
    return bool(os.getenv("COZE_WORKLOAD_IDENTITY_API_KEY"))


def _kbase_search(query: str) -> str:
    """执行知识库语义检索，返回格式化结果字符串。"""
    local_note = "\n\n（当前使用本地资料库模式）"

    # 独立部署：没有平台凭据时直接走本地资料库，避免 KnowledgeClient 挂起
    if not _platform_kb_available():
        local = _local_kb_search(query)
        return (local + local_note) if local else "校园知识库中暂无与问题相关的内容，可尝试联网搜索获取最新信息。"

    ctx = request_context.get() or new_context(method="campus_knowledge_search")
    try:
        client = KnowledgeClient(config=Config(), ctx=ctx)
        response = client.search(
            query=query,
            table_names=[KNOWLEDGE_TABLE],
            top_k=TOP_K,
            min_score=MIN_SCORE,
        )
        if response.code != 0:
            local = _local_kb_search(query)
            return (local + local_note) if local else f"知识库检索失败: {response.msg}"
        if not response.chunks:
            local = _local_kb_search(query)
            return (
                (local + local_note)
                if local
                else "校园知识库中暂无与问题相关的内容，可尝试联网搜索获取最新信息。"
            )
        parts = []
        for i, chunk in enumerate(response.chunks, start=1):
            parts.append(f"[片段 {i} | 相关度 {chunk.score:.4f}]\n{chunk.content}")
        return "\n\n".join(parts)
    except Exception as e:  # noqa: BLE001 - 工具需要兜底所有异常并转成文本
        local = _local_kb_search(query)
        if local:
            return local + local_note
        return f"知识库暂不可用，请提示用户稍后重试或使用联网搜索。原因: {e}"


@tool
def campus_knowledge_search(query: str) -> str:
    """在校园官方知识库中进行语义检索，返回与问题最相关的官方资料片段。

    适用于选课、成绩、考试安排、宿舍、食堂、图书馆、校园卡、请假流程、
    证明材料办理、社团活动等校园事务类问题。
    注意：当知识库缺少资料或检索不到相关内容时，应改用 campus_web_search 联网补充。
    """
    return _kbase_search(query)