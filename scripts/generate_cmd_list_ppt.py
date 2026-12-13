# -*- coding: utf-8 -*-
"""生成《校园事务 AI 问答助手 · 命令操作全指南》PPT（全面讲解版）。

用法：
    cd /workspace/projects && python scripts/generate_cmd_list_ppt.py

依赖：coze-coding-dev-sdk >= 0.5.11
产物：PPTX 自动上传对象存储，返回 24 小时有效下载 URL。
"""

from coze_coding_dev_sdk import DocumentGenerationClient

# ---------- 设计系统（经典蓝） ----------
BG_DARK = "#1C2833"
BG_MID = "#2E4053"
ACCENT = "#4A90D9"
BG_LIGHT = "#F4F6F6"
TEXT_MAIN = "#1C2833"
TEXT_GRAY = "#5D6D7E"
GRAY_BLUE = "#AAB7B8"
WHITE = "#FFFFFF"


def slide(html_body: str) -> str:
    return f"<html><body style=\"background-color: {BG_LIGHT};\">{html_body}</body></html>"


def dark_slide(html_body: str) -> str:
    return f"<html><body style=\"background-color: {BG_DARK};\">{html_body}</body></html>"


def header(title: str, no: str) -> str:
    return f"""
    <div style="left:0; top:0; width:960; height:56; background-color:{BG_MID};"></div>
    <div style="left:0; top:56; width:960; height:4; background-color:{ACCENT};"></div>
    <h2 style="left:30; top:8; width:760; height:40; color:{WHITE}; font-size:26; font-weight:bold;">{title}</h2>
    <div data-shape="rounded_rect" style="left:880; top:12; width:50; height:32; background-color:{ACCENT};"></div>
    <p style="left:882; top:15; width:46; height:26; color:{WHITE}; font-size:16; text-align:center; font-weight:bold;">{no}</p>
    """


def code(lines, left=40, top=92, width=520, height=230, font=13):
    """lines: list[(text, is_comment)]"""
    html = f'<div data-shape="rounded_rect" style="left:{left}; top:{top}; width:{width}; height:{height}; background-color:{BG_DARK};"></div>'
    y = top + 12
    for text, is_comment in lines:
        color = GRAY_BLUE if is_comment else WHITE
        html += f'<p style="left:{left+16}; top:{y}; width:{width-32}; height:24; color:{color}; font-size:{font};">{text}</p>'
        y += 24
    return html


def note(points, left=590, top=92, width=330, height=230):
    html = f'<div data-shape="rounded_rect" style="left:{left}; top:{top}; width:{width}; height:{height}; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>'
    html += f'<p style="left:{left+16}; top:{top+12}; width:{width-32}; height:26; color:{ACCENT}; font-size:15; font-weight:bold;">要点说明</p>'
    y = top + 46
    for pt in points:
        html += f'<p style="left:{left+16}; top:{y}; width:{width-32}; height:42; color:{TEXT_MAIN}; font-size:13;">{pt}</p>'
        y += 44
    return html


slides = []

# ---------- 1. 封面 ----------
slides.append(dark_slide(f"""
    <div data-shape="oval" style="left:-80; top:-80; width:240; height:240; background-color:{BG_MID};"></div>
    <div data-shape="oval" style="left:820; top:400; width:200; height:200; background-color:{BG_MID};"></div>
    <h1 style="left:80; top:150; width:800; height:90; color:{WHITE}; font-size:50; text-align:center; font-weight:bold;">校园事务 AI 问答助手</h1>
    <p style="left:80; top:250; width:800; height:40; color:{ACCENT}; font-size:26; text-align:center; font-weight:bold;">命令操作全指南（教师讲解版）</p>
    <div style="left:380; top:310; width:200; height:4; background-color:{ACCENT};"></div>
    <p style="left:150; top:360; width:660; height:30; color:{WHITE}; font-size:18; text-align:center;">毕业设计 · 基于大语言模型与 RAG 技术的智能问答系统</p>
    <p style="left:150; top:410; width:660; height:30; color:{WHITE}; font-size:18; text-align:center;">答辩人：XXX　　指导教师：XXX</p>
    <p style="left:150; top:480; width:660; height:26; color:{BG_LIGHT}; font-size:15; text-align:center;">呼和浩特职业技术大学 · 2026年12月</p>
"""))

# ---------- 2. 目录 ----------
toc_items = [
    ("01", "环境准备与虚拟环境"),
    ("02", "依赖安装与验证"),
    ("03", "大模型 Key 配置"),
    ("04", "知识库导入与导出"),
    ("05", "启动网站与访问"),
    ("06", "接口测试（curl）"),
    ("07", "本地运行与调试"),
    ("08", "Docker 镜像化部署"),
    ("09", "云端 PaaS 部署"),
    ("10", "命令速查总表"),
]
html_toc = ""
for i, (no, name) in enumerate(toc_items):
    col = i % 2
    row = i // 2
    left = 90 + col * 420
    top = 88 + row * 92
    html_toc += f"""
    <div data-shape="rounded_rect" style="left:{left}; top:{top}; width:360; height:64; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:{left+18}; top:{top+14}; width:60; height:40; color:{ACCENT}; font-size:28; text-align:center; font-weight:bold;">{no}</p>
    <p style="left:{left+88}; top:{top+20}; width:250; height:26; color:{TEXT_MAIN}; font-size:18; font-weight:bold;">{name}</p>
    """
slides.append(slide(f"""
    {header("目录", "0")}
    {html_toc}
"""))

# ---------- 3. 01 环境准备与虚拟环境 ----------
slides.append(slide(f"""
    {header("01 · 环境准备与虚拟环境", "01")}
    {code([
        ("# 1. 获取项目代码（GitHub / 压缩包）", True),
        ("git clone <仓库地址>", False),
        ("cd campus-ai-assistant", False),
        ("# 2. 创建虚拟环境（Python 3.12+）", True),
        ("python3 -m venv .venv", False),
        ("source .venv/bin/activate    # Windows: .venv\\Scripts\\activate", False),
        ("# 3. 确认环境就绪", True),
        ("python --version", False),
        ("uv --version", False),
    ], height=250)}
    {note([
        "◆ 系统要求：Python 3.12 及以上",
        "◆ 虚拟环境隔离项目依赖，避免污染系统",
        "◆ uv 未安装时可先执行：pip install uv",
        "◆ 项目已预置 pyproject.toml 与 uv.lock",
    ], height=250)}
"""))

# ---------- 4. 02 依赖安装与验证 ----------
slides.append(slide(f"""
    {header("02 · 依赖安装与验证", "02")}
    {code([
        ("# 1. 安装全部依赖（自动读取 pyproject.toml）", True),
        ("uv sync", False),
        ("# 2. 查看已安装依赖清单", True),
        ("uv pip list", False),
        ("# 3. 添加 / 移除依赖（示例）", True),
        ("uv add requests", False),
        ("uv remove requests", False),
        ("# 4. 依赖源配置（已在 pyproject.toml 内置）", True),
        ("#     默认使用阿里云镜像，国内安装更快", True),
    ], height=250)}
    {note([
        "◆ 核心依赖：LangChain 1.0 / LangGraph 1.0 / FastAPI",
        "◆ 其他：uvicorn、pydantic、coze-coding-dev-sdk 等",
        "◆ uv.lock 锁定版本，保证多人/多机环境一致",
        "◆ 默认阿里云镜像 + PyPI 双源配置",
    ], height=250)}
"""))

# ---------- 5. 03 大模型 Key 配置 ----------
slides.append(slide(f"""
    {header("03 · 大模型 Key 配置", "03")}
    {code([
        ("# 方式一：环境变量（推荐，火山方舟豆包示例）", True),
        ('export CAMPUS_AI_API_KEY="sk-xxxx"', False),
        ('export CAMPUS_AI_BASE_URL="https://ark.cn-beijing.volces.com/api/v3"', False),
        ('export CAMPUS_AI_MODEL="doubao-seed-2-1-turbo-260628"', False),
        ("# 方式二：持久化到 .env 文件", True),
        ("echo 'CAMPUS_AI_API_KEY=sk-xxxx' >> .env", False),
        ("# 方式三：写入 config/agent_llm_config.json", True),
        ("#     在 config 对象中加 api_key / base_url 字段", True),
    ], height=250)}
    {note([
        "◆ 同时兼容 DeepSeek / Kimi / OpenAI 标准变量",
        "◆ 配置优先级：环境变量 > 配置文件",
        "◆ Key 不写入代码仓库，防止泄露",
        "◆ 本地与云端同一套代码、不同 Key",
    ], height=250)}
"""))

# ---------- 6. 04 知识库导入与导出 ----------
slides.append(slide(f"""
    {header("04 · 知识库导入与导出", "04")}
    {code([
        ("# 1. 抓取官网资料 → 清洗 → 导入知识库", True),
        ("uv run python scripts/import_kb.py", False),
        ("#     内置 CAMPUS_URLS（官网校园事务页面）", True),
        ("#     扩充：编辑 scripts/import_kb.py 追加链接", True),
        ("# 2. 从平台知识库导出本地兜底资料", True),
        ("uv run python scripts/export_local_kb.py", False),
        ("#     输出：assets/data/campus_pages.json", True),
        ("#     用途：独立部署无平台凭据时的离线数据源", True),
    ], height=250)}
    {note([
        "◆ 知识库数据集：campus_affairs_knowledge",
        "◆ 导入自动分块、向量化，供 RAG 语义检索",
        "◆ 回答可溯源，降低大模型幻觉",
        "◆ 支持随时扩充，无需重新训练模型",
    ], height=250)}
"""))

# ---------- 7. 05 启动网站与访问 ----------
slides.append(slide(f"""
    {header("05 · 启动网站与访问", "05")}
    {code([
        ("# 1. 一键启动（默认 8000 端口）", True),
        ("bash scripts/run_web.sh", False),
        ("# 2. 指定端口启动", True),
        ("bash scripts/run_web.sh 8080", False),
        ("# 3. 云服务器后台运行（写入日志）", True),
        ("nohup bash scripts/run_web.sh > web.log 2>&1 &", False),
        ("# 4. 浏览器访问", True),
        ("http://localhost:8000", False),
    ], height=230)}
    {note([
        "◆ 页面路由：/ 首页、/chat 问答、/kb 知识库",
        "◆ 前台运行按 Ctrl+C 停止；后台可用 kill 停止",
        "◆ 日志实时输出，或查看 web.log",
        "◆ 健康检查：GET /api/health",
    ], height=230)}
"""))

# ---------- 8. 06 接口测试（curl） ----------
slides.append(slide(f"""
    {header("06 · 接口测试（curl）", "06")}
    {code([
        ("# 1. 健康检查", True),
        ("curl http://localhost:8000/api/health", False),
        ("# 2. 对话接口（SSE 流式返冑）", True),
        ("curl -N -X POST http://localhost:8000/api/chat \\", False),
        ('  -H "Content-Type: application/json" \\', False),
        ('  -d \'{"message":"2026年校历安排？","session_id":"demo"}\'', False),
        ("# 3. 清空会话记忆", True),
        ("curl -X POST http://localhost:8000/api/reset \\", False),
        ('  -H "Content-Type: application/json" \\', False),
        ('  -d \'{"message":"","session_id":"demo"}\'', False),
    ], height=280)}
    {note([
        "◆ SSE 协议：start → delta → done 逐字推送",
        "◆ session_id 用于隔离每个会话的记忆",
        "◆ 加 -N 参数实时输出流式内容",
        "◆ 便于答辩现场演示接口能力",
    ], height=280)}
"""))

# ---------- 9. 07 本地运行与调试 ----------
slides.append(slide(f"""
    {header("07 · 本地运行与调试", "07")}
    {code([
        ("# 1. 终端直接与 Agent 对话（不启动网页）", True),
        ("bash scripts/local_run.sh -m flow -i '你好'", False),
        ("# 2. 指定 JSON 结构输入", True),
        ("bash scripts/local_run.sh -m flow -i '{\"message\":\"查询校历\"}'", False),
        ("# 3. 运行指定节点（node 模式）", True),
        ("bash scripts/local_run.sh -m node -n node_1 -i '{\"text\":\"测试\"}'", False),
        ("# 4. 平台内部 HTTP 模式入口（默认 5000）", True),
        ("bash scripts/http_run.sh -p 5000", False),
    ], height=230)}
    {note([
        "◆ 运行模式：flow（整流程）/ node（单节点）/ http",
        "◆ -i 参数支持纯文本或 JSON，便于构造测试输入",
        "◆ 开发期快速验证 Agent 行为，无需启动网页",
        "◆ -h 可查看脚本全部帮助信息",
    ], height=230)}
"""))

# ---------- 10. 08 Docker 镜像化部署 ----------
slides.append(slide(f"""
    {header("08 · Docker 镜像化部署", "08")}
    {code([
        ("# 1. 构建镜像（Dockerfile 自动执行）", True),
        ("docker build -t campus-ai .", False),
        ("# 2. 运行容器（注入模型环境变量）", True),
        ("docker run -p 8000:8000 \\", False),
        ("  -e CAMPUS_AI_API_KEY=sk-xxxx \\", False),
        ("  -e CAMPUS_AI_BASE_URL=https://ark.cn-beijing.volces.com/api/v3 \\", False),
        ("  -e CAMPUS_AI_MODEL=doubao-seed-2-1-turbo-260628 \\", False),
        ("  campus-ai", False),
        ("# 3. 后台运行 + 查看日志", True),
        ("docker run -d --name campus-ai -p 8000:8000 campus-ai", False),
        ("docker logs -f campus-ai", False),
    ], height=292)}
    {note([
        "◆ 基础镜像：python:3.12-slim + uv，轻量稳定",
        "◆ 镜像暴露 8000 端口，启动即打开网页版",
        "◆ -d 后台运行，logs 查看日志",
        "◆ 环境变量注入 Key，镜像内不写死密钥",
    ], height=292)}
"""))

# ---------- 11. 09 云端 PaaS 部署 ----------
slides.append(slide(f"""
    {header("09 · 云端 PaaS 部署", "09")}
    {code([
        ("# 以 Zeabur / Render 为例（界面操作，无需手敲命令）", True),
        ("# 1. 选择从 GitHub 仓库部署，自动识别 Dockerfile", True),
        ("# 2. 添加 3 个环境变量：", True),
        ("#     CAMPUS_AI_API_KEY  = sk-xxxx", True),
        ("#     CAMPUS_AI_BASE_URL = https://ark.cn-beijing.volces.com/api/v3", True),
        ("#     CAMPUS_AI_MODEL    = doubao-seed-2-1-turbo-260628", True),
        ("# 3. 绑定平台域名（如 *.zeabur.app）", True),
        ("# 4. 等待构建完成，浏览器访问公网地址", True),
    ], height=250)}
    {note([
        "◆ 平台自动完成构建、运行、HTTPS 证书",
        "◆ 无需自己维护服务器",
        "◆ 国内访问推荐 Zeabur 等国内可达平台",
        "◆ 环境变量与本地一致，切换无成本",
    ], height=250)}
"""))

# ---------- 12. 10 文档与 PPT 生成 ----------
slides.append(slide(f"""
    {header("10 · 文档与 PPT 生成", "10")}
    {code([
        ("# 1. 重新生成答辩 PPT（含架构/流程页）", True),
        ("python scripts/generate_defense_ppt.py", False),
        ("# 2. 重新生成命令手册 PPT（本课件）", True),
        ("python scripts/generate_cmd_list_ppt.py", False),
        ("# 3. 查看部署文档（本地/云服务器/内网穿透）", True),
        ("cat docs/DEPLOY.md", False),
        ("# 4. 一键运行网页版（同 05 章）", True),
        ("bash scripts/run_web.sh", False),
    ], height=230)}
    {note([
        "◆ PPT 由模板自动生成并返回下载链接",
        "◆ 文档覆盖：本地运行、云服务器、Nginx、内网穿透、云端部署",
        "◆ 生成脚本可复用，内容更新后一键重出",
    ], height=230)}
"""))

# ---------- 13. 11 命令速查总表 ----------
left_items = [
    ("python3 -m venv .venv", "创建虚拟环境"),
    ("source .venv/bin/activate", "激活虚拟环境"),
    ("uv sync", "安装全部依赖"),
    ("uv pip list", "查看依赖"),
    ("uv add <包名>", "添加依赖"),
    ("export CAMPUS_AI_API_KEY=...", "配置模型 Key"),
    ("export CAMPUS_AI_BASE_URL=...", "配置服务地址"),
    ("export CAMPUS_AI_MODEL=...", "配置模型名"),
    ("uv run python scripts/import_kb.py", "导入官网资料"),
    ("uv run python scripts/export_local_kb.py", "导出本地兜底"),
]
right_items = [
    ("bash scripts/run_web.sh", "启动网页（8000）"),
    ("curl http://localhost:8000/api/health", "健康检查"),
    ("curl -N -X POST .../api/chat", "对话接口测试"),
    ("bash scripts/local_run.sh -m flow", "终端快捷调试"),
    ("bash scripts/local_run.sh -m node", "单节点调试"),
    ("bash scripts/http_run.sh -p 5000", "HTTP 调试模式"),
    ("docker build -t campus-ai .", "构建镜像"),
    ("docker run -p 8000:8000 campus-ai", "运行容器"),
    ("docker logs -f campus-ai", "查看容器日志"),
    ("python scripts/generate_defense_ppt.py", "生成答辩 PPT"),
]


def merge(items, left):
    html = ""
    y = 96
    for cmd, desc in items:
        html += f"""
        <div data-shape="rounded_rect" style="left:{left}; top:{y}; width:450; height:40; background-color:{BG_DARK};"></div>
        <p style="left:{left+14}; top:{y+4}; width:290; height:30; color:{WHITE}; font-size:12;">{cmd}</p>
        <p style="left:{left+312}; top:{y+8}; width:130; height:24; color:{GRAY_BLUE}; font-size:11;">{desc}</p>
        """
        y += 46
    return html

slides.append(slide(f"""
    {header("11 · 命令速查总表", "11")}
    {merge(left_items, 24)}
    {merge(right_items, 486)}
    <p style="left:40; top:482; width:880; height:30; color:{TEXT_GRAY}; font-size:13; text-align:center;">覆盖：环境搭建 → 配置 → 知识库 → 启动 → 测试 → 调试 → 部署 → 文档生成 全流程</p>
"""))

# ---------- 14. 结束 ----------
slides.append(dark_slide(f"""
    <div data-shape="oval" style="left:390; top:120; width:180; height:180; background-color:{BG_MID};"></div>
    <div data-shape="oval" style="left:420; top:150; width:120; height:120; background-color:{ACCENT};"></div>
    <h1 style="left:60; top:320; width:840; height:80; color:{WHITE}; font-size:44; text-align:center; font-weight:bold;">命令操作全指南 · 讲解完毕</h1>
    <p style="left:60; top:420; width:840; height:30; color:{BG_LIGHT}; font-size:19; text-align:center;">所有命令均可直接复制执行 · 细节见 docs/DEPLOY.md</p>
    <p style="left:60; top:470; width:840; height:26; color:{GRAY_BLUE}; font-size:15; text-align:center;">谢谢观看 · 恳请各位老师指正</p>
"""))


def main():
    client = DocumentGenerationClient()
    url = client.create_pptx_from_html(slides, "campus_ai_cmd_full_guide")
    print("命令操作全指南 PPT 生成成功！下载链接（24 小时有效）：")
    print(url)


if __name__ == "__main__":
    main()