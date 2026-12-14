"""校园事务 AI 问答助手 —— 独立可部署网站（FastAPI 后端）。

后端 + 前端一体化部署，一个进程同时提供 API 与静态网站：

- GET  /            首页
- GET  /chat        智能问答（聊天）页
- GET  /kb          知识库说明页
- GET  /static/*    静态资源（css / js / images）
- POST /api/chat    流式对话接口（SSE），按 session_id 隔离短期记忆
- GET  /api/health  健康检查
- POST /api/reset   清空指定会话记忆

部署方式：
- 本地开发：bash scripts/run_web.sh
- 云服务器：nohup 启动后，用 nginx 反向代理 8000 端口
- 内网穿透：frp / cpolar / ngrok 将本机 8000 暴露到公网
"""

import json
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from langchain_core.messages import HumanMessage, AIMessageChunk
from pydantic import BaseModel

# 确保 src 目录在 sys.path 中，支持 agents/storage/tools 等顶层导入
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from agents.agent import build_agent  # noqa: E402

logger = logging.getLogger(__name__)

# 全局缓存的 Agent 实例（lifespan 中构建一次）
_agent = None

BASE_DIR = Path(__file__).resolve().parent.parent
WEB_DIR = BASE_DIR / "assets" / "web"

# 允许跨域来源：配合内网穿透/独立前端部署使用，默认允许所有来源
ALLOWED_ORIGINS = ["*"]


class ChatRequest(BaseModel):
    message: str
    session_id: str = "default"


@asynccontextmanager
async def lifespan(_: FastAPI):
    global _agent
    logger.info("正在初始化校园事务 AI 助手 ...")
    _agent = build_agent()
    logger.info("校园事务 AI 助手已就绪")
    yield
    _agent = None


app = FastAPI(
    title="呼和浩特职业技术大学 · 校园事务AI助手",
    description="基于知识库（RAG）与联网搜索的校园事务智能问答系统（毕业设计）",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS：允许跨域调用，便于前后端分离或内网穿透场景
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态资源（css / js / 图片）
app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")


# ---------- 页面路由 ----------
@app.get("/", include_in_schema=False)
async def index():
    """首页。"""
    return FileResponse(WEB_DIR / "index.html")


@app.get("/chat", include_in_schema=False)
async def chat_page():
    """智能问答（聊天）页。"""
    return FileResponse(WEB_DIR / "chat.html")


@app.get("/kb", include_in_schema=False)
async def kb_page():
    """知识库说明页。"""
    return FileResponse(WEB_DIR / "kb.html")


# ---------- API ----------
@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "agent_ready": _agent is not None,
        "service": "campus-ai-assistant",
        "version": "1.0.0",
    }


@app.post("/api/reset")
async def reset_session(body: ChatRequest):
    """清空指定会话的记忆（下一次对话将从头开始）。"""
    # 会话记忆由 LangGraph checkpointer 按 thread_id 管理，
    # 这里清空 memory 中缓存的会话记录。
    from storage.memory.memory_saver import get_memory_saver

    manager = get_memory_saver()
    try:
        if hasattr(manager, "delete_thread"):
            await manager.delete_thread(body.session_id)
        elif hasattr(manager, "delete"):
            await manager.delete(body.session_id)
    except Exception as e:  # noqa: BLE001 - 兼容不同 checkpointer 实现
        logger.warning("清空会话失败（可忽略）: %s", e)
    return JSONResponse({"ok": True, "session_id": body.session_id})


def _sse(data: dict) -> str:
    return f"data: {json.dumps(data, ensure_ascii=False)}\n\n"


@app.post("/api/chat")
async def chat(req: ChatRequest):
    if not req.message or not req.message.strip():
        return StreamingResponse(
            iter([_sse({"type": "error", "content": "消息不能为空"})]),
            media_type="text/event-stream",
        )

    agent = _agent
    if agent is None:
        return StreamingResponse(
            iter([_sse({"type": "error", "content": "助手尚未就绪，请稍后重试"})]),
            media_type="text/event-stream",
        )

    async def event_stream() -> AsyncGenerator[str, None]:
        yield _sse({"type": "start"})
        try:
            async for chunk, _meta in agent.astream(
                {"messages": [HumanMessage(content=req.message.strip())]},
                config={"configurable": {"thread_id": req.session_id}},
                stream_mode="messages",
            ):
                # 仅透出 AI 回复文本增量；工具调用等信息由 Agent 内部处理
                if isinstance(chunk, AIMessageChunk) and getattr(chunk, "content", None):
                    yield _sse({"type": "delta", "content": chunk.content})
        except Exception as e:  # noqa: BLE001 - 流式接口需要兜底并通知前端
            logger.exception("对话处理失败")
            yield _sse({"type": "error", "content": f"抱歉，处理出错：{e}"})
        yield _sse({"type": "done"})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


if __name__ == "__main__":
    import os

    import uvicorn

    # 使用包路径模块名，避免 web_app 被二次加载；端口可通过环境变量 WEB_PORT 覆盖
    uvicorn.run(
        "src.web_app:app",
        host="0.0.0.0",
        port=int(os.environ.get("WEB_PORT", "8000")),
        log_level="info",
    )
