# -*- coding: utf-8 -*-
"""生成《校园事务 AI 问答助手 · 命令操作手册》讲解 PPT（给老师讲解版）。

用法：
    cd /workspace/projects && python scripts/generate_cmd_ppt.py

依赖：coze-coding-dev-sdk >= 0.5.11
产物：PPTX 自动上传对象存储，返回 24 小时有效下载 URL。
"""

from coze_coding_dev_sdk import DocumentGenerationClient

# ---------- 设计系统（与答辩 PPT 保持一致：经典蓝） ----------
BG_DARK = "#1C2833"
BG_MID = "#2E4053"
ACCENT = "#4A90D9"
BG_LIGHT = "#F4F6F6"
TEXT_MAIN = "#1C2833"
TEXT_GRAY = "#5D6D7E"
GRAY_BLUE = "#AAB7B8"
WHITE = "#FFFFFF"

SCHOOL = "呼和浩特职业技术大学"
TITLE = "校园事务 AI 问答助手"
SUB_NOTE = "命令行均可直接复制执行 · 更多细节见 docs/DEPLOY.md"


def slide(html_body: str) -> str:
    return f"<html><body style=\"background-color: {BG_LIGHT};\">{html_body}</body></html>"


def dark_slide(html_body: str) -> str:
    return f"<html><body style=\"background-color: {BG_DARK};\">{html_body}</body></html>"


def content_header(title: str, no: str) -> str:
    return f"""
    <div style="left:0; top:0; width:960; height:56; background-color:{BG_MID};"></div>
    <div style="left:0; top:56; width:960; height:4; background-color:{ACCENT};"></div>
    <h2 style="left:30; top:8; width:760; height:40; color:{WHITE}; font-size:26; font-weight:bold;">{title}</h2>
    <div data-shape="rounded_rect" style="left:880; top:12; width:50; height:32; background-color:{ACCENT};"></div>
    <p style="left:882; top:15; width:46; height:26; color:{WHITE}; font-size:16; text-align:center; font-weight:bold;">{no}</p>
    """


def code_block(lines, left, top, width, height, bg=BG_DARK, font=13):
    """生成代码块。lines: list[(text, is_comment)]"""
    html = f'<div data-shape="rounded_rect" style="left:{left}; top:{top}; width:{width}; height:{height}; background-color:{bg};"></div>'
    y = top + 14
    for text, is_comment in lines:
        color = GRAY_BLUE if is_comment else WHITE
        html += f'<p style="left:{left+18}; top:{y}; width:{width-36}; height:24; color:{color}; font-size:{font};">{text}</p>'
        y += 25
    return html


def note_card(title, points, left, top, width, height):
    """右侧要点说明卡片。points: list[str]"""
    html = f'<div data-shape="rounded_rect" style="left:{left}; top:{top}; width:{width}; height:{height}; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>'
    html += f'<p style="left:{left+16}; top:{top+12}; width:{width-32}; height:26; color:{ACCENT}; font-size:16; font-weight:bold;">{title}</p>'
    y = top + 48
    for pt in points:
        html += f'<p style="left:{left+16}; top:{y}; width:{width-32}; height:40; color:{TEXT_MAIN}; font-size:13;">{pt}</p>'
        y += 46
    return html


# ---------- 1. 封面 ----------
cover = dark_slide(f"""
    <div data-shape="oval" style="left:-80; top:-80; width:240; height:240; background-color:{BG_MID};"></div>
    <div data-shape="oval" style="left:820; top:400; width:200; height:200; background-color:{BG_MID};"></div>
    <div data-shape="rounded_rect" style="left:60; top:60; width:150; height:34; background-color:{ACCENT};"></div>
    <p style="left:70; top:65; width:130; height:24; color:{WHITE}; font-size:15; text-align:center;">命令操作手册</p>
    <h1 style="left:80; top:170; width:800; height:90; color:{WHITE}; font-size:52; text-align:center; font-weight:bold;">{TITLE}</h1>
    <p style="left:80; top:270; width:800; height:34; color:{BG_LIGHT}; font-size:20; text-align:center;">—— 核心命令操作手册（教师讲解版）——</p>
    <div style="left:380; top:330; width:200; height:4; background-color:{ACCENT};"></div>
    <p style="left:150; top:380; width:660; height:30; color:{WHITE}; font-size:18; text-align:center;">毕业设计 · 基于大语言模型与 RAG 技术的智能问答系统</p>
    <p style="left:150; top:420; width:660; height:30; color:{WHITE}; font-size:18; text-align:center;">答辩人：XXX　　指导教师：XXX</p>
    <p style="left:150; top:480; width:660; height:26; color:{BG_LIGHT}; font-size:15; text-align:center;">{SCHOOL} · 2026年12月</p>
""")

# ---------- 2. 目录 ----------
toc_items = [
    ("01", "环境准备与依赖安装"),
    ("02", "大模型 Key 配置"),
    ("03", "知识库导入与导出"),
    ("04", "启动网站与访问"),
    ("05", "接口测试（curl 验证）"),
    ("06", "本地运行与调试"),
    ("07", "Docker 云端部署"),
    ("08", "常用命令速查表"),
]
html_toc = ""
for i, (no, name) in enumerate(toc_items):
    col = i % 2
    row = i // 2
    left = 90 + col * 420
    top = 100 + row * 108
    html_toc += f"""
    <div data-shape="rounded_rect" style="left:{left}; top:{top}; width:360; height:76; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:{left+20}; top:{top+16}; width:70; height:44; color:{ACCENT}; font-size:32; text-align:center; font-weight:bold;">{no}</p>
    <p style="left:{left+100}; top:{top+24}; width:240; height:28; color:{TEXT_MAIN}; font-size:19; font-weight:bold;">{name}</p>
    """
toc = slide(f"""
    {content_header("目录", "0")}
    {html_toc}
""")

# ---------- 3. 环境准备与依赖安装 ----------
env_page = slide(f"""
    {content_header("环境准备与依赖安装", "01")}
    {code_block([
        ("# 1. 创建并激活虚拟环境（可选）", True),
        ("python3 -m venv .venv", False),
        ("source .venv/bin/activate", False),
        ("# 2. 安装全部依赖（自动读取 pyproject.toml）", True),
        ("uv sync", False),
        ("# 3. 常用辅助命令", True),
        ("uv add <包名>      # 添加新依赖", False),
        ("uv pip list        # 查看已装依赖", False),
    ], 40, 92, 520, 230)}
    {note_card("要点说明", [
        "◆ 依赖管理：uv，Python 生态最快的包管理器之一",
        "◆ 默认阿里云镜像源，国内安装速度快、稳定",
        "◆ 依赖清单集中在 pyproject.toml，uv.lock 锁版本保证环境一致",
    ], 590, 92, 330, 240)}
""")

# ---------- 4. 大模型 Key 配置 ----------
key_page = slide(f"""
    {content_header("大模型 Key 配置", "02")}
    {code_block([
        ("# 方式一：环境变量（推荐，火山方舟豆包示例）", True),
        ('export CAMPUS_AI_API_KEY="sk-xxxx"', False),
        ('export CAMPUS_AI_BASE_URL="https://ark.cn-beijing.volces.com/api/v3"', False),
        ('export CAMPUS_AI_MODEL="doubao-seed-2-1-turbo-260628"', False),
        ("# 方式二：兼容 DeepSeek / Kimi / OpenAI 标准变量", True),
        ('export OPENAI_API_KEY="sk-..."', False),
        ('# 方式三：写入 config/agent_llm_config.json', True),
    ], 40, 92, 520, 230)}
    {note_card("要点说明", [
        "◆ 三种配置方式任选其一，Agent 启动时自动识别",
        "◆ 配置优先级：环境变量 > 配置文件；Key 不写入代码仓库",
        "◆ 便于本地开发与云端部署使用同一套代码、不同 Key",
    ], 590, 92, 330, 240)}
""")

# ---------- 5. 知识库导入与导出 ----------
kb_page = slide(f"""
    {content_header("知识库导入与导出", "03")}
    {code_block([
        ("# 方式A：抓取官网资料 → 清洗 → 导入知识库", True),
        ("uv run python scripts/import_kb.py", False),
        ("# 扩充资料：编辑脚本中的 CAMPUS_URLS", True),
        ("# 列表，追加官网校园事务页面链接即可", True),
        ("", False),
        ("# 方式B：从平台知识库导出本地兜底资料", True),
        ("uv run python scripts/export_local_kb.py", False),
        ("# 输出：assets/data/campus_pages.json", True),
    ], 40, 92, 520, 240)}
    {note_card("要点说明", [
        "◆ 知识库数据集：campus_affairs_knowledge",
        "◆ 导入后自动分块、向量化，供 RAG 语义检索",
        "◆ 导出的本地 JSON 作为独立部署时的离线降级数据源",
    ], 590, 92, 330, 240)}
""")

# ---------- 6. 启动网站与访问 ----------
run_page = slide(f"""
    {content_header("启动网站与访问", "04")}
    {code_block([
        ("# 一键启动（默认 8000 端口）", True),
        ("bash scripts/run_web.sh", False),
        ("# 指定端口启动", True),
        ("bash scripts/run_web.sh 8080", False),
        ("# 或以模块方式直接启动（无需脚本）", True),
        ("python -m src.web_app", False),
        ("# 浏览器访问", True),
        ("http://localhost:8000", False),
    ], 40, 92, 520, 230)}
    {note_card("要点说明", [
        "◆ 页面路由：/ 首页、/chat 智能问答、/kb 知识库",
        "◆ 服务运行后按 Ctrl+C 停止，日志实时输出",
        "◆ 健康检查接口：GET /api/health 返回服务状态",
    ], 590, 92, 330, 240)}
""")

# ---------- 7. 接口测试（curl） ----------
curl_page = slide(f"""
    {content_header("接口测试（curl 验证）", "05")}
    {code_block([
        ("# 1. 健康检查", True),
        ("curl http://localhost:8000/api/health", False),
        ("# 2. 对话接口（SSE 流式返回）", True),
        ('curl -N -X POST http://localhost:8000/api/chat', False),
        ('  -H "Content-Type: application/json"', False),
        ('  -d \'{"message":"2026年校历？","session_id":"demo"}\'', False),
        ("# 3. 清空会话记忆", True),
        ('curl -X POST http://localhost:8000/api/reset', False),
        ('  -H "Content-Type: application/json"', False),
        ('  -d \'{"message":"","session_id":"demo"}\'', False),
    ], 40, 92, 520, 268)}
    {note_card("要点说明", [
        "◆ SSE 协议：start → delta → done 逐字推送",
        "◆ 请求体中 session_id 用于隔离会话记忆",
        "◆ 加 -N 参数实时输出流式内容，便于演示",
    ], 590, 92, 330, 240)}
""")

# ---------- 8. 本地运行与调试 ----------
debug_page = slide(f"""
    {content_header("本地运行与调试", "06")}
    {code_block([
        ("# 不经网页，直接在终端与 Agent 对话", True),
        ("bash scripts/local_run.sh -m flow -i '你好'", False),
        ("# 指定 JSON 输入调试", True),
        ("bash scripts/local_run.sh -m flow -i '{\"message\":\"你好\"}'", False),
        ("# 平台内部 HTTP 模式入口（默认 5000 端口）", True),
        ("bash scripts/http_run.sh -p 5000", False),
        ("# 查看脚本帮助", True),
        ("bash scripts/local_run.sh -h", False),
    ], 40, 92, 540, 210)}
    {note_card("要点说明", [
        "◆ 运行模式：flow（整流程）/ node（单节点）/ http",
        "◆ -i 参数支持纯文本或 JSON，便于构造测试输入",
        "◆ 开发期可快速验证 Agent 行为，无需启动网页",
    ], 600, 92, 320, 240)}
""")

# ---------- 9. Docker 云端部署 ----------
docker_page = slide(f"""
    {content_header("Docker 云端部署", "07")}
    {code_block([
        ("# 1. 构建镜像", True),
        ("docker build -t campus-ai .", False),
        ("# 2. 运行容器（注入模型环境变量）", True),
        ("docker run -p 8000:8000 \\", False),
        ("  -e CAMPUS_AI_API_KEY=sk-xxxx \\", False),
        ("  -e CAMPUS_AI_BASE_URL=https://ark.cn-beijing.volces.com/api/v3 \\", False),
        ("  -e CAMPUS_AI_MODEL=doubao-seed-2-1-turbo-260628 \\", False),
        ("  campus-ai", False),
    ], 40, 92, 540, 240)}
    {note_card("要点说明", [
        "◆ Dockerfile 基于 python:3.12-slim + uv，轻量稳定",
        "◆ 镜像暴露 8000 端口，启动即打开网页版",
        "◆ 也可接入 Render / Zeabur 等 PaaS 平台自动部署",
    ], 600, 92, 320, 240)}
""")

# ---------- 10. 常用命令速查表 ----------
quick_items_left = [
    ("uv sync", "安装全部依赖"),
    ("uv pip list", "查看已装依赖"),
    ("uv add <包名>", "添加新依赖"),
    ("uv run python scripts/import_kb.py", "导入官网资料到知识库"),
    ("uv run python scripts/export_local_kb.py", "导出本地兜底资料"),
    ("bash scripts/run_web.sh", "启动网页（8000 端口）"),
]
quick_items_right = [
    ("curl .../api/health", "健康检查"),
    ("curl -X POST .../api/chat", "对话接口测试"),
    ("bash scripts/local_run.sh -m flow", "终端快捷调试"),
    ("docker build -t campus-ai .", "构建镜像"),
    ("docker run -p 8000:8000 campus-ai", "运行容器"),
    ("python scripts/generate_defense_ppt.py", "重新生成答辩 PPT"),
]
html_quick_left = ""
y = 116
for cmd, desc in quick_items_left:
    html_quick_left += f"""
    <div data-shape="rounded_rect" style="left:24; top:{y}; width:450; height:44; background-color:{BG_DARK};"></div>
    <p style="left:38; top:{y+6}; width:270; height:30; color:{WHITE}; font-size:13;">{cmd}</p>
    <p style="left:316; top:{y+10}; width:150; height:26; color:{GRAY_BLUE}; font-size:12;">{desc}</p>
    """
    y += 54
html_quick_right = ""
y = 116
for cmd, desc in quick_items_right:
    html_quick_right += f"""
    <div data-shape="rounded_rect" style="left:486; top:{y}; width:450; height:44; background-color:{BG_DARK};"></div>
    <p style="left:500; top:{y+6}; width:270; height:30; color:{WHITE}; font-size:13;">{cmd}</p>
    <p style="left:778; top:{y+10}; width:150; height:26; color:{GRAY_BLUE}; font-size:12;">{desc}</p>
    """
    y += 54
quick_page = slide(f"""
    {content_header("常用命令速查表", "08")}
    {html_quick_left}
    {html_quick_right}
    <p style="left:40; top:486; width:880; height:30; color:{TEXT_GRAY}; font-size:14; text-align:center;">以上命令覆盖：环境搭建 → 配置 → 知识库 → 启动 → 测试 → 部署 → 出片 全流程</p>
""")

# ---------- 11. 结语 ----------
end_page = dark_slide(f"""
    <div data-shape="oval" style="left:390; top:110; width:180; height:180; background-color:{BG_MID};"></div>
    <div data-shape="oval" style="left:420; top:140; width:120; height:120; background-color:{ACCENT};"></div>
    <h1 style="left:60; top:300; width:840; height:80; color:{WHITE}; font-size:44; text-align:center; font-weight:bold;">命令手册讲解完毕</h1>
    <p style="left:60; top:392; width:840; height:30; color:{BG_LIGHT}; font-size:19; text-align:center;">{SUB_NOTE}</p>
    <p style="left:60; top:456; width:840; height:26; color:{GRAY_BLUE}; font-size:15; text-align:center;">谢谢观看 · 恳请各位老师指正</p>
""")

slides = [cover, toc, env_page, key_page, kb_page, run_page, curl_page, debug_page, docker_page, quick_page, end_page]


def main():
    client = DocumentGenerationClient()
    url = client.create_pptx_from_html(slides, "campus_ai_cmd_manual")
    print("命令操作手册 PPT 生成成功！下载链接（24 小时有效）：")
    print(url)


if __name__ == "__main__":
    main()