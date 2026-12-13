# -*- coding: utf-8 -*-
"""生成《校园事务 AI 问答助手》毕业设计答辩 PPT。

用法：
    cd /workspace/projects && python scripts/generate_defense_ppt.py

依赖：coze-coding-dev-sdk >= 0.5.11
产物：PPTX 自动上传对象存储，返回 24 小时有效下载 URL。
"""

from coze_coding_dev_sdk import DocumentGenerationClient

# ---------- 设计系统 ----------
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


def slide(html_body: str) -> str:
    return f"<html><body style=\"background-color: {BG_LIGHT};\">{html_body}</body></html>"


def dark_slide(html_body: str) -> str:
    return f"<html><body style=\"background-color: {BG_DARK};\">{html_body}</body></html>"


def content_header(title: str, no: str) -> str:
    """内容页标准头部：顶部深蓝标题栏 + 小节编号。"""
    return f"""
    <div style="left:0; top:0; width:960; height:56; background-color:{BG_MID};"></div>
    <div style="left:0; top:56; width:960; height:4; background-color:{ACCENT};"></div>
    <h2 style="left:30; top:8; width:760; height:40; color:{WHITE}; font-size:26; font-weight:bold;">{title}</h2>
    <div data-shape="rounded_rect" style="left:880; top:12; width:50; height:32; background-color:{ACCENT};"></div>
    <p style="left:882; top:15; width:46; height:26; color:{WHITE}; font-size:16; text-align:center; font-weight:bold;">{no}</p>
    """


slides = []

# ---------- 1. 封面 ----------
slides.append(dark_slide(f"""
    <div data-shape="oval" style="left:-80; top:-80; width:240; height:240; background-color:{BG_MID};"></div>
    <div data-shape="oval" style="left:820; top:400; width:200; height:200; background-color:{BG_MID};"></div>
    <div data-shape="rounded_rect" style="left:60; top:60; width:120; height:34; background-color:{ACCENT};"></div>
    <p style="left:70; top:65; width:100; height:24; color:{WHITE}; font-size:15; text-align:center;">毕业设计答辩</p>
    <h1 style="left:80; top:170; width:800; height:90; color:{WHITE}; font-size:52; text-align:center; font-weight:bold;">{TITLE}</h1>
    <p style="left:80; top:270; width:800; height:34; color:{BG_LIGHT}; font-size:20; text-align:center;">—— 基于大语言模型与 RAG 技术的智能问答系统设计与实现 ——</p>
    <div style="left:380; top:330; width:200; height:4; background-color:{ACCENT};"></div>
    <p style="left:150; top:380; width:660; height:30; color:{WHITE}; font-size:18; text-align:center;">答辩人：XXX　　专业：计算机科学与技术</p>
    <p style="left:150; top:420; width:660; height:30; color:{WHITE}; font-size:18; text-align:center;">指导教师：XXX</p>
    <p style="left:150; top:480; width:660; height:26; color:{BG_LIGHT}; font-size:15; text-align:center;">{SCHOOL} · 2026年12月</p>
"""))

# ---------- 2. 目录 ----------
items = [
    ("01", "研究背景与意义"),
    ("02", "系统需求分析"),
    ("03", "系统总体设计"),
    ("04", "关键技术研究"),
    ("05", "系统实现"),
    ("06", "系统测试与结果"),
    ("07", "总结与展望"),
]
html_items = ""
for i, (no, name) in enumerate(items):
    col = i % 2
    row = i // 2
    left = 90 + col * 420
    top = 100 + row * 128
    html_items += f"""
    <div data-shape="rounded_rect" style="left:{left}; top:{top}; width:360; height:88; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:{left+20}; top:{top+18}; width:70; height:50; color:{ACCENT}; font-size:36; text-align:center; font-weight:bold;">{no}</p>
    <p style="left:{left+100}; top:{top+30}; width:240; height:30; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">{name}</p>
    """
slides.append(slide(f"""
    {content_header("目录", "0")}
    {html_items}
"""))

# ---------- 3. 研究背景与意义 ----------
slides.append(slide(f"""
    {content_header("研究背景与意义", "01")}
    <p style="left:40; top:90; width:880; height:30; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">1. 研究背景</p>
    <div data-shape="rounded_rect" style="left:40; top:130; width:880; height:130; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:60; top:146; width:840; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 校园信息分散于官网、教务系统、公众号等多渠道，学生查找课程、宿舍、食堂、通知等效率低</p>
    <p style="left:60; top:182; width:840; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 传统人工咨询（辅导员/教务处）响应慢、重复性劳动多，难以 7×24 小时服务</p>
    <p style="left:60; top:218; width:840; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 大语言模型与 RAG / Agent 技术成熟，为校园信息服务智能化提供了可行方案</p>

    <p style="left:40; top:290; width:880; height:30; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">2. 研究意义</p>
    <div data-shape="rounded_rect" style="left:40; top:330; width:270; height:150; background-color:{BG_MID};"></div>
    <p style="left:60; top:356; width:230; height:28; color:{WHITE}; font-size:18; font-weight:bold;">一站式服务</p>
    <p style="left:60; top:392; width:230; height:70; color:{BG_LIGHT}; font-size:14;">把分散的校园事务整合为统一智能问答入口，学生随时提问即时应答</p>

    <div data-shape="rounded_rect" style="left:345; top:330; width:270; height:150; background-color:{ACCENT};"></div>
    <p style="left:365; top:356; width:230; height:28; color:{WHITE}; font-size:18; font-weight:bold;">有据可依</p>
    <p style="left:365; top:392; width:230; height:70; color:{WHITE}; font-size:14;">回答基于官网知识库（RAG）并有资料溯源，降低大模型“幻觉”影响</p>

    <div data-shape="rounded_rect" style="left:650; top:330; width:270; height:150; background-color:{BG_MID};"></div>
    <p style="left:670; top:356; width:230; height:28; color:{WHITE}; font-size:18; font-weight:bold;">实时更新</p>
    <p style="left:670; top:392; width:230; height:70; color:{BG_LIGHT}; font-size:14;">知识库未覆盖或需最新动态时自动联网搜索，信息不过时</p>
"""))

# ---------- 4. 系统需求分析 ----------
slides.append(slide(f"""
    {content_header("系统需求分析", "02")}
    <p style="left:40; top:88; width:880; height:28; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">1. 功能需求</p>
    <div data-shape="rounded_rect" style="left:40; top:126; width:210; height:110; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:58; top:142; width:174; height:26; color:{ACCENT}; font-size:17; font-weight:bold;">知识库问答</p>
    <p style="left:58; top:176; width:174; height:50; color:{TEXT_MAIN}; font-size:14;">基于学校官网资料构建 RAG 知识库，回答有依据可溯源</p>

    <div data-shape="rounded_rect" style="left:265; top:126; width:210; height:110; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:283; top:142; width:174; height:26; color:{ACCENT}; font-size:17; font-weight:bold;">实时联网搜索</p>
    <p style="left:283; top:176; width:174; height:50; color:{TEXT_MAIN}; font-size:14;">搜索不局限于官网，可获取新闻、论坛、就业等全网公开信息</p>

    <div data-shape="rounded_rect" style="left:490; top:126; width:210; height:110; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:508; top:142; width:174; height:26; color:{ACCENT}; font-size:17; font-weight:bold;">多轮对话记忆</p>
    <p style="left:508; top:176; width:174; height:50; color:{TEXT_MAIN}; font-size:14;">滑动窗口保留近 20 轮对话上下文，支持追问与澄清</p>

    <div data-shape="rounded_rect" style="left:715; top:126; width:210; height:110; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:733; top:142; width:174; height:26; color:{ACCENT}; font-size:17; font-weight:bold;">网页端交互</p>
    <p style="left:733; top:176; width:174; height:50; color:{TEXT_MAIN}; font-size:14;">浏览器即开即用，流式回答，无需安装客户端</p>

    <p style="left:40; top:262; width:880; height:28; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">2. 非功能需求</p>
    <div data-shape="rounded_rect" style="left:40; top:300; width:880; height:180; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:60; top:318; width:840; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 易用性：界面简洁、操作直观，提供快捷提问引导</p>
    <p style="left:60; top:354; width:840; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 可部署性：容器化（Docker）一键部署，支持本地 / 云服务器 / PaaS 平台</p>
    <p style="left:60; top:390; width:840; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 成本可控：按需调用大模型 API，知识库检索减少无效 token 消耗</p>
    <p style="left:60; top:426; width:840; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 健壮性：平台能力不可用时自动降级到本地知识库与免费搜索源</p>
"""))

# ---------- 5. 系统总体设计（架构） ----------
slides.append(dark_slide(f"""
    <h2 style="left:30; top:20; width:900; height:40; color:{WHITE}; font-size:26; font-weight:bold;">系统总体设计 —— 分层架构</h2>
    <div style="left:0; top:64; width:960; height:4; background-color:{ACCENT};"></div>

    <p style="left:130; top:90; width:700; height:22; color:{ACCENT}; font-size:15; text-align:center;">用户提问 / 流式回答</p>
    <div data-shape="rounded_rect" style="left:280; top:118; width:400; height:52; background-color:{ACCENT};"></div>
    <p style="left:290; top:129; width:380; height:30; color:{WHITE}; font-size:17; font-weight:bold; text-align:center;">① 展示层：Web 浏览器（首页 / 问答 / 知识库）</p>

    <div data-shape="arrow_down" style="left:462; top:178; width:36; height:30; background-color:{ACCENT};"></div>

    <div data-shape="rounded_rect" style="left:280; top:216; width:400; height:52; background-color:{BG_MID};"></div>
    <p style="left:290; top:227; width:380; height:30; color:{WHITE}; font-size:17; font-weight:bold; text-align:center;">② 服务层：FastAPI（页面托管 / SSE 流式接口）</p>

    <div data-shape="arrow_down" style="left:462; top:276; width:36; height:30; background-color:{BG_MID};"></div>

    <div data-shape="rounded_rect" style="left:280; top:314; width:400; height:52; background-color:{ACCENT};"></div>
    <p style="left:290; top:325; width:380; height:30; color:{WHITE}; font-size:17; font-weight:bold; text-align:center;">③ Agent 层：意图理解 / 规划 / 工具调用（LangGraph）</p>

    <div data-shape="arrow_down" style="left:462; top:374; width:36; height:30; background-color:{ACCENT};"></div>

    <div data-shape="rounded_rect" style="left:80; top:412; width:380; height:72; background-color:{BG_MID};"></div>
    <p style="left:98; top:423; width:344; height:26; color:{WHITE}; font-size:16; font-weight:bold; text-align:center;">④ 工具层A：知识库检索（RAG）</p>
    <p style="left:98; top:450; width:344; height:24; color:{BG_LIGHT}; font-size:13; text-align:center;">官网资料向量化 · 语义检索 · 可溯源</p>

    <div data-shape="rounded_rect" style="left:500; top:412; width:380; height:72; background-color:{BG_MID};"></div>
    <p style="left:518; top:423; width:344; height:26; color:{WHITE}; font-size:16; font-weight:bold; text-align:center;">④ 工具层B：联网搜索</p>
    <p style="left:518; top:450; width:344; height:24; color:{BG_LIGHT}; font-size:13; text-align:center;">全网实时信息 · 多源降级保障</p>

    <p style="left:40; top:500; width:880; height:22; color:{BG_LIGHT}; font-size:14; text-align:center;">⑤ 模型与数据层：豆包大语言模型（LLM）+ 向量知识库</p>
"""))

# ---------- 6. 关键技术①：大模型 + Agent ----------
slides.append(slide(f"""
    {content_header("关键技术① 大语言模型与 Agent 框架", "03")}
    <div data-shape="rounded_rect" style="left:40; top:92; width:410; height:200; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:58; top:108; width:374; height:28; color:{ACCENT}; font-size:18; font-weight:bold;">基于 LLM 的 Agent</p>
    <p style="left:58; top:144; width:374; height:120; color:{TEXT_MAIN}; font-size:15;">以豆包大语言模型为核心推理引擎，采用 LangChain / LangGraph 的 create_agent 构建智能体，模型自主完成意图理解、任务规划与工具调用的“感知—规划—行动”闭环。</p>

    <div data-shape="rounded_rect" style="left:470; top:92; width:450; height:200; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:488; top:108; width:414; height:28; color:{ACCENT}; font-size:18; font-weight:bold;">对话工作流（ReAct）</p>
    <p style="left:488; top:144; width:414; height:120; color:{TEXT_MAIN}; font-size:15;">模型根据问题判断是否需要工具：校园事务类问题优先检索知识库；需要最新动态时调用联网搜索；仅做通用咨询时直接作答，减少无效调用。</p>

    <div data-shape="rounded_rect" style="left:40; top:320; width:880; height:150; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:58; top:336; width:844; height:28; color:{TEXT_MAIN}; font-size:18; font-weight:bold;">短期记忆设计</p>
    <p style="left:58; top:372; width:844; height:80; color:{TEXT_MAIN}; font-size:15;">借助 LangGraph Checkpointer 按会话（thread_id）管理对话状态，采用滑动窗口策略仅保留最近 20 轮（40 条消息）上下文，在保持多轮追问能力的同时有效控制 token 成本与上下文长度。</p>
"""))

# ---------- 7. 关键技术②：RAG ----------
slides.append(slide(f"""
    {content_header("关键技术② RAG 检索增强生成", "04")}
    <p style="left:40; top:88; width:880; height:28; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">官网资料 → 向量知识库 → 语义检索增强回答</p>

    <div data-shape="rounded_rect" style="left:40; top:130; width:200; height:96; background-color:{ACCENT};"></div>
    <p style="left:55; top:150; width:170; height:26; color:{WHITE}; font-size:16; font-weight:bold; text-align:center;">资料采集</p>
    <p style="left:52; top:182; width:176; height:34; color:{WHITE}; font-size:13; text-align:center;">抓取官网通知/制度/指南等公开资料</p>

    <div data-shape="arrow_right" style="left:248; top:168; width:34; height:24; background-color:{ACCENT};"></div>
    <div data-shape="rounded_rect" style="left:290; top:130; width:200; height:96; background-color:{ACCENT};"></div>
    <p style="left:305; top:150; width:170; height:26; color:{WHITE}; font-size:16; font-weight:bold; text-align:center;">清洗分块</p>
    <p style="left:302; top:182; width:176; height:34; color:{WHITE}; font-size:13; text-align:center;">文本清洗、按语义切分为知识块</p>

    <div data-shape="arrow_right" style="left:498; top:168; width:34; height:24; background-color:{ACCENT};"></div>
    <div data-shape="rounded_rect" style="left:540; top:130; width:200; height:96; background-color:{ACCENT};"></div>
    <p style="left:555; top:150; width:170; height:26; color:{WHITE}; font-size:16; font-weight:bold; text-align:center;">向量化入库</p>
    <p style="left:552; top:182; width:176; height:34; color:{WHITE}; font-size:13; text-align:center;">Embedding 转为向量存储，建立索引</p>

    <div data-shape="arrow_right" style="left:748; top:168; width:34; height:24; background-color:{ACCENT};"></div>
    <div data-shape="rounded_rect" style="left:790; top:130; width:130; height:96; background-color:{ACCENT};"></div>
    <p style="left:800; top:150; width:110; height:26; color:{WHITE}; font-size:15; font-weight:bold; text-align:center;">语义检索</p>
    <p style="left:798; top:182; width:116; height:34; color:{WHITE}; font-size:13; text-align:center;">按问题检索最相关知识块</p>

    <div data-shape="rounded_rect" style="left:40; top:270; width:880; height:180; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:58; top:286; width:844; height:28; color:{ACCENT}; font-size:18; font-weight:bold;">为什么用 RAG？</p>
    <p style="left:58; top:322; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 专业与时效：模型未训练过校内最新规定，知识库提供权威依据</p>
    <p style="left:58; top:358; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 抑制幻觉：答案由检索到的真实资料支撑，并标注来源，可核查</p>
    <p style="left:58; top:394; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 低成本更新：新增资料只需导入知识库，无需重新训练模型</p>
"""))

# ---------- 8. 关键技术③：联网搜索 + 流式 ----------
slides.append(slide(f"""
    {content_header("关键技术③ 联网搜索与流式交互", "05")}
    <div data-shape="rounded_rect" style="left:40; top:92; width:420; height:200; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:58; top:108; width:384; height:28; color:{ACCENT}; font-size:18; font-weight:bold;">实时联网搜索</p>
    <p style="left:58; top:144; width:384; height:120; color:{TEXT_MAIN}; font-size:15;">知识库未覆盖或需最新信息（新闻、就业、评价、政策）时，自动调用搜索工具获取互联网公开信息，来源覆盖多个搜索引擎，并做可靠性分级，保证回答时效性。</p>

    <div data-shape="rounded_rect" style="left:480; top:92; width:440; height:200; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:498; top:108; width:404; height:28; color:{ACCENT}; font-size:18; font-weight:bold;">降级容错设计</p>
    <p style="left:498; top:144; width:404; height:120; color:{TEXT_MAIN}; font-size:15;">平台检索/搜索能力不可用时，自动降级到本地内置知识库与免费多源搜索（DuckDuckGo / Bing / 百度），确保系统在无外部凭据环境中仍可运行演示。</p>

    <p style="left:40; top:320; width:880; height:28; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">流式交互（SSE）</p>
    <div data-shape="rounded_rect" style="left:40; top:356; width:880; height:110; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:58; top:372; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 后端以 Server-Sent Events 逐步推送生成内容，前端逐字渲染，呈现“打字机”效果</p>
    <p style="left:58; top:408; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 协议统一为 start → delta → done，支持中断、重连与多会话隔离</p>
    <p style="left:58; top:444; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 对话体验流畅，首字响应快，适合答辩现场实时演示</p>
"""))

# ---------- 9. 系统实现：后端 ----------
slides.append(slide(f"""
    {content_header("系统实现 · 后端服务（FastAPI）", "06")}
    <div data-shape="rounded_rect" style="left:40; top:92; width:880; height:180; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:58; top:108; width:844; height:28; color:{ACCENT}; font-size:18; font-weight:bold;">接口与路由设计</p>
    <p style="left:58; top:148; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ GET  /  /chat  /kb —— 首页、智能问答页、知识库说明页</p>
    <p style="left:58; top:184; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ POST /api/chat —— 流式对话接口（SSE），按 session_id 隔离会话记忆</p>
    <p style="left:58; top:220; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ GET  /api/health —— 健康检查　◆ POST /api/reset —— 清空会话记忆</p>

    <p style="left:40; top:296; width:880; height:28; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">设计要点</p>
    <div data-shape="rounded_rect" style="left:40; top:334; width:270; height:130; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:58; top:350; width:234; height:26; color:{ACCENT}; font-size:16; font-weight:bold;">前后端一体</p>
    <p style="left:58; top:382; width:234; height:66; color:{TEXT_MAIN}; font-size:14;">一个进程同时提供页面与 API，部署简单；也可拆分为前后端分离架构</p>

    <div data-shape="rounded_rect" style="left:345; top:334; width:270; height:130; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:363; top:350; width:234; height:26; color:{ACCENT}; font-size:16; font-weight:bold;">Agent 懒加载</p>
    <p style="left:363; top:382; width:234; height:66; color:{TEXT_MAIN}; font-size:14;">服务启动时构建一次 Agent 并缓存复用，避免每次请求重复初始化</p>

    <div data-shape="rounded_rect" style="left:650; top:334; width:270; height:130; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:668; top:350; width:234; height:26; color:{ACCENT}; font-size:16; font-weight:bold;">配置灵活</p>
    <p style="left:668; top:382; width:234; height:66; color:{TEXT_MAIN}; font-size:14;">API Key / Base URL / 模型名支持环境变量注入，便于本地与云端一致部署</p>
"""))

# ---------- 10. 系统实现：前端 ----------
slides.append(slide(f"""
    {content_header("系统实现 · 前端网站", "07")}
    <div data-shape="rounded_rect" style="left:40; top:92; width:280; height:150; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:58; top:108; width:244; height:28; color:{ACCENT}; font-size:18; font-weight:bold;">首页 /</p>
    <p style="left:58; top:144; width:244; height:84; color:{TEXT_MAIN}; font-size:15;">品牌形象与核心能力展示：Hero 区、三大能力卡片、系统架构说明，风格统一、简洁大气</p>

    <div data-shape="rounded_rect" style="left:340; top:92; width:280; height:150; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:358; top:108; width:244; height:28; color:{ACCENT}; font-size:18; font-weight:bold;">智能问答 /chat</p>
    <p style="left:358; top:144; width:244; height:84; color:{TEXT_MAIN}; font-size:15;">聊天主界面：SSE 流式输出、Markdown 渲染、快捷提问、清空会话，移动端自适应</p>

    <div data-shape="rounded_rect" style="left:640; top:92; width:280; height:150; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:658; top:108; width:244; height:28; color:{ACCENT}; font-size:18; font-weight:bold;">知识库 /kb</p>
    <p style="left:658; top:144; width:244; height:84; color:{TEXT_MAIN}; font-size:15;">向使用者公开系统原理：RAG 流程、知识来源清单，提升可信度与透明度</p>

    <p style="left:40; top:268; width:880; height:28; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">技术栈</p>
    <div data-shape="rounded_rect" style="left:40; top:306; width:880; height:150; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:58; top:322; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 原生 HTML + CSS + JavaScript 构建单页应用，无重型前端框架，部署零构建</p>
    <p style="left:58; top:358; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 前端通过 fetch + ReadableStream 解析 SSE，实现逐字流式渲染与错误兜底</p>
    <p style="left:58; top:394; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 响应式 CSS，适配 PC / 平板 / 手机，答辩演示与日常使用体验一致</p>
"""))

# ---------- 11. 系统制作过程 ----------
steps = [
    ("1", "需求分析与资料调研", "梳理校园事务问答场景，盘点官网栏目、通知、制度等可公开资料"),
    ("2", "开发环境搭建", "Python 3.12 + uv 依赖管理，引入 LangChain / LangGraph / FastAPI 等框架"),
    ("3", "知识库构建（RAG）", "采集官网资料 → 清洗分块 → 向量化入库，构建 campus_affairs_knowledge 数据集"),
    ("4", "Agent 核心开发", "create_agent 构建智能体，封装知识库检索与联网搜索双工具，实现会话记忆"),
    ("5", "网页前后端实现", "FastAPI 后端 + 原生前端三页面，SSE 流式对话，浏览器即开即用"),
    ("6", "测试与部署交付", "多场景功能测试 → Docker 容器化 → 云端一键部署，形成可演示交付物"),
]
html_steps = ""
for i, (no, title, desc) in enumerate(steps):
    col = i % 2
    row = i // 2
    left = 40 + col * 450
    top = 100 + row * 136
    html_steps += f"""
    <div data-shape="rounded_rect" style="left:{left}; top:{top}; width:430; height:116; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <div data-shape="oval" style="left:{left+16}; top:{top+16}; width:40; height:40; background-color:{ACCENT};"></div>
    <p style="left:{left+20}; top:{top+24}; width:32; height:24; color:{WHITE}; font-size:16; text-align:center; font-weight:bold;">{no}</p>
    <p style="left:{left+70}; top:{top+16}; width:340; height:26; color:{TEXT_MAIN}; font-size:17; font-weight:bold;">{title}</p>
    <p style="left:{left+70}; top:{top+50}; width:342; height:56; color:{TEXT_GRAY}; font-size:14;">{desc}</p>
    """
slides.append(slide(f"""
    {content_header("系统制作过程", "08")}
    {html_steps}
"""))

# ---------- 12. 部署与运行命令 ----------
slides.append(slide(f"""
    {content_header("部署与运行命令", "09")}
    <div data-shape="rounded_rect" style="left:40; top:92; width:420; height:270; background-color:{BG_DARK};"></div>
    <p style="left:58; top:100; width:240; height:22; color:{ACCENT}; font-size:14; font-weight:bold;">环境与模型配置</p>
    <p style="left:58; top:130; width:384; height:22; color:{BG_LIGHT}; font-size:13;"># 安装依赖</p>
    <p style="left:58; top:156; width:384; height:22; color:{WHITE}; font-size:14;">uv sync</p>
    <p style="left:58; top:186; width:384; height:22; color:{BG_LIGHT}; font-size:13;"># 配置大模型（火山方舟示例）</p>
    <p style="left:58; top:212; width:384; height:40; color:{WHITE}; font-size:14;">export CAMPUS_AI_API_KEY=sk-xxxx</p>
    <p style="left:58; top:244; width:384; height:40; color:{WHITE}; font-size:14;">export CAMPUS_AI_BASE_URL=</p>
    <p style="left:58; top:272; width:384; height:40; color:{WHITE}; font-size:14;">https://ark.cn-beijing.volces.com/api/v3</p>

    <div data-shape="rounded_rect" style="left:480; top:92; width:440; height:270; background-color:{BG_DARK};"></div>
    <p style="left:498; top:100; width:240; height:22; color:{ACCENT}; font-size:14; font-weight:bold;">知识库导入与启动</p>
    <p style="left:498; top:130; width:404; height:22; color:{BG_LIGHT}; font-size:13;"># 导入官网资料到知识库</p>
    <p style="left:498; top:156; width:404; height:22; color:{WHITE}; font-size:14;">uv run python scripts/import_kb.py</p>
    <p style="left:498; top:186; width:404; height:22; color:{BG_LIGHT}; font-size:13;"># 一键启动网页（默认 8000 端口）</p>
    <p style="left:498; top:212; width:404; height:22; color:{WHITE}; font-size:14;">bash scripts/run_web.sh</p>
    <p style="left:498; top:242; width:404; height:22; color:{BG_LIGHT}; font-size:13;"># 浏览器访问 / 健康检查</p>
    <p style="left:498; top:268; width:404; height:22; color:{WHITE}; font-size:14;">http://localhost:8000</p>
    <p style="left:498; top:294; width:404; height:22; color:{WHITE}; font-size:14;">curl http://localhost:8000/api/health</p>

    <div data-shape="rounded_rect" style="left:40; top:390; width:880; height:110; background-color:{ACCENT};"></div>
    <p style="left:58; top:398; width:844; height:24; color:{WHITE}; font-size:15; font-weight:bold;">云端一键部署（Docker 容器化）</p>
    <p style="left:58; top:428; width:844; height:28; color:{WHITE}; font-size:15;">docker build -t campus-ai .　→　docker run -p 8000:8000 campus-ai</p>
    <p style="left:58; top:458; width:844; height:34; color:{WHITE}; font-size:13;">亦可接入 Render / Zeabur 等 PaaS 平台自动识别 Dockerfile，仅需配置 3 个环境变量（API Key / Base URL / 模型名）即可获得公网访问地址。</p>
"""))

# ---------- 13. 系统测试 ----------
slides.append(slide(f"""
    {content_header("系统测试与结果", "10")}
    <p style="left:40; top:88; width:880; height:28; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">典型测试场景（覆盖知识库问答、联网搜索、多轮记忆）</p>

    <div data-shape="rounded_rect" style="left:40; top:130; width:420; height:80; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:58; top:142; width:384; height:26; color:{TEXT_MAIN}; font-size:16; font-weight:bold;">场景1：校历 / 放假安排</p>
    <p style="left:58; top:172; width:384; height:30; color:{TEXT_GRAY}; font-size:14;">→ 知识库命中官网权威信息，给出准确日期与来源</p>

    <div data-shape="rounded_rect" style="left:480; top:130; width:440; height:80; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:498; top:142; width:404; height:26; color:{TEXT_MAIN}; font-size:16; font-weight:bold;">场景2：宿舍条件 / 校园评价</p>
    <p style="left:498; top:172; width:404; height:30; color:{TEXT_GRAY}; font-size:14;">→ 知识库未覆盖时自动联网搜索全网信息并整合回答</p>

    <div data-shape="rounded_rect" style="left:40; top:228; width:420; height:80; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:58; top:240; width:384; height:26; color:{TEXT_MAIN}; font-size:16; font-weight:bold;">场景3：就业 / 招聘动态</p>
    <p style="left:58; top:270; width:384; height:30; color:{TEXT_GRAY}; font-size:14;">→ 搜索引擎获取最新公告，回复时效性强、信息全面</p>

    <div data-shape="rounded_rect" style="left:480; top:228; width:440; height:80; background-color:{WHITE}; border-width:2; border-color:{ACCENT};"></div>
    <p style="left:498; top:240; width:404; height:26; color:{TEXT_MAIN}; font-size:16; font-weight:bold;">场景4：多轮追问</p>
    <p style="left:498; top:270; width:404; height:30; color:{TEXT_GRAY}; font-size:14;">→ 借助会话记忆准确理解“那开学时间呢？”等省略指代问题</p>

    <div data-shape="rounded_rect" style="left:40; top:340; width:880; height:110; background-color:{BG_MID};"></div>
    <p style="left:58; top:356; width:844; height:28; color:{WHITE}; font-size:18; font-weight:bold;">测试结论</p>
    <p style="left:58; top:392; width:844; height:44; color:{BG_LIGHT}; font-size:15;">功能测试全部通过：知识库命中率、联网检索成功率、多轮记忆正确性、网页接口可用性均达标；系统在无平台凭据环境下验证可降级运行，满足稳定演示要求。</p>
"""))

# ---------- 12. 创新点与不足 ----------
slides.append(slide(f"""
    {content_header("创新点与不足", "11")}
    <p style="left:40; top:88; width:880; height:28; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">主要创新点</p>
    <div data-shape="rounded_rect" style="left:40; top:126; width:280; height:150; background-color:{ACCENT};"></div>
    <p style="left:58; top:142; width:244; height:26; color:{WHITE}; font-size:17; font-weight:bold;">知识库 + 联网双通道</p>
    <p style="left:58; top:176; width:244; height:88; color:{WHITE}; font-size:14;">RAG 保证校内事务的准确权威，联网搜索保证开放信息的实时全面，二者按需协同</p>

    <div data-shape="rounded_rect" style="left:340; top:126; width:280; height:150; background-color:{ACCENT};"></div>
    <p style="left:358; top:142; width:244; height:26; color:{WHITE}; font-size:17; font-weight:bold;">独立可部署网页</p>
    <p style="left:358; top:176; width:244; height:88; color:{WHITE}; font-size:14;">前后端一体化 + 容器化，浏览器即开即用，可一键部署到云平台获得公网地址</p>

    <div data-shape="rounded_rect" style="left:640; top:126; width:280; height:150; background-color:{ACCENT};"></div>
    <p style="left:658; top:142; width:244; height:26; color:{WHITE}; font-size:17; font-weight:bold;">多级降级容错</p>
    <p style="left:658; top:176; width:244; height:88; color:{WHITE}; font-size:14;">平台能力 → 本地知识库 → 免费搜索源逐级降级，弱依赖外部服务，演示不中断</p>

    <p style="left:40; top:300; width:880; height:28; color:{TEXT_MAIN}; font-size:20; font-weight:bold;">不足与改进方向</p>
    <div data-shape="rounded_rect" style="left:40; top:338; width:880; height:120; background-color:{WHITE}; border-width:2; border-color:{BG_MID};"></div>
    <p style="left:58; top:354; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 知识库规模有限：后续可扩展更多栏目资料，并实现定时增量更新</p>
    <p style="left:58; top:390; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 大模型输出偶有偏差：可引入人工审核机制与来源标注增强可信度</p>
    <p style="left:58; top:426; width:844; height:26; color:{TEXT_MAIN}; font-size:16;">◆ 复杂任务能力：可继续增强多步任务编排（如“查询课表并生成提醒”）</p>
"""))

# ---------- 13. 总结与展望 ----------
slides.append(dark_slide(f"""
    <h2 style="left:30; top:20; width:900; height:40; color:{WHITE}; font-size:26; font-weight:bold;">总结与展望</h2>
    <div style="left:0; top:64; width:960; height:4; background-color:{ACCENT};"></div>

    <p style="left:60; top:96; width:420; height:30; color:{ACCENT}; font-size:20; font-weight:bold;">工作总结</p>
    <div data-shape="rounded_rect" style="left:60; top:134; width:410; height:300; background-color:{BG_MID};"></div>
    <p style="left:80; top:150; width:370; height:26; color:{WHITE}; font-size:16;">◆ 设计并实现校园事务 AI 问答系统，覆盖知识库问答、联网搜索、多轮记忆、网页交互四大功能</p>
    <p style="left:80; top:198; width:370; height:26; color:{WHITE}; font-size:16;">◆ 完成官网资料知识库的采集、清洗、向量化与检索全流程</p>
    <p style="left:80; top:246; width:370; height:26; color:{WHITE}; font-size:16;">◆ 基于 Agent 框架实现工具自主调用与回答溯源</p>
    <p style="left:80; top:294; width:370; height:26; color:{WHITE}; font-size:16;">◆ 完成容器化部署方案，支持本地与云端一致运行</p>
    <p style="left:80; top:342; width:370; height:26; color:{WHITE}; font-size:16;">◆ 经过多场景功能测试，系统稳定可用</p>

    <p style="left:520; top:96; width:400; height:30; color:{ACCENT}; font-size:20; font-weight:bold;">未来展望</p>
    <div data-shape="rounded_rect" style="left:520; top:134; width:400; height:300; background-color:{BG_MID};"></div>
    <p style="left:540; top:150; width:360; height:26; color:{WHITE}; font-size:16;">◆ 对接教务/一卡通等官方系统 API，支持课表、成绩等事务性办理</p>
    <p style="left:540; top:198; width:360; height:26; color:{WHITE}; font-size:16;">◆ 扩展移动端 / 小程序，触达更多使用场景</p>
    <p style="left:540; top:246; width:360; height:26; color:{WHITE}; font-size:16;">◆ 优化复杂多步任务编排与个性化推荐</p>
    <p style="left:540; top:294; width:360; height:26; color:{WHITE}; font-size:16;">◆ 引入用户反馈闭环，持续提升回答质量</p>
"""))

# ---------- 14. 致谢 ----------
slides.append(dark_slide(f"""
    <div data-shape="oval" style="left:390; top:120; width:180; height:180; background-color:{BG_MID};"></div>
    <div data-shape="oval" style="left:420; top:150; width:120; height:120; background-color:{ACCENT};"></div>
    <h1 style="left:60; top:310; width:840; height:80; color:{WHITE}; font-size:48; text-align:center; font-weight:bold;">恳请各位老师批评指正</h1>
    <p style="left:60; top:400; width:840; height:34; color:{BG_LIGHT}; font-size:22; text-align:center;">谢 谢 观 看</p>
    <p style="left:60; top:460; width:840; height:26; color:{GRAY_BLUE}; font-size:15; text-align:center;">THANK YOU FOR WATCHING</p>
"""))

# ---------- 生成 ----------
def main():
    client = DocumentGenerationClient()
    url = client.create_pptx_from_html(slides, "campus_ai_defense_ppt")
    print("PPT 生成成功！下载链接（24 小时有效）：")
    print(url)


if __name__ == "__main__":
    main()