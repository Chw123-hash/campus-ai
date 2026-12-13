# 🎓 校园事务 AI 问答助手 · 独立网站部署指南

> 毕业设计交付物：呼和浩特职业技术大学校园事务智能问答网站
> 技术栈：FastAPI + LangGraph Agent + 向量知识库（RAG）+ 前端原生三件套

---

## 一、项目简介

本项目是一个**独立可部署的校园事务 AI 问答网站**，具备：

- 📚 **官网知识库问答**：基于学校官网资料构建 RAG 知识库，回答有依据、可溯源
- 🌐 **实时联网搜索**：知识库未覆盖或需最新动态时自动联网检索
- 🧠 **多轮对话记忆**：滑动窗口保留近 20 轮对话上下文

---

## 二、目录结构

```
project/
├── src/
│   ├── agents/agent.py            # Agent 核心逻辑（LangGraph create_agent）
│   ├── tools/                     # 知识库检索 + 联网搜索工具
│   ├── storage/memory/            # 短期记忆（滑动窗口）
│   ├── web_app.py                 # 网站后端（FastAPI，页面 + API 一体化）
│   └── main.py                    # 平台内部入口（勿改）
├── assets/web/                    # 前端静态网站
│   ├── index.html                 # 首页
│   ├── chat.html                  # 智能问答页
│   ├── kb.html                    # 知识库说明页
│   ├── css/style.css              # 全局样式
│   └── js/chat.js · main.js       # 前端逻辑（SSE 流式）
├── config/agent_llm_config.json   # 模型与提示词配置
├── scripts/
│   ├── run_web.sh                 # 一键启动脚本
│   └── import_kb.py               # 知识库导入脚本（可扩展官网 URL）
└── docs/DEPLOY.md                 # 本文档
```

---

## 三、本地部署（开发环境）

### 1. 安装依赖

```bash
# 若项目已有 .venv 虚拟环境
source .venv/bin/activate
uv pip install -e .

# 若无 uv，先安装 → https://docs.astral.sh/uv/
```

### 2. 配置大模型 Key（三种方式任选其一）

**方式一：环境变量（推荐，Key 不写入代码仓库）**

```bash
# 火山方舟（豆包）OpenAI 兼容接口示例
export CAMPUS_AI_API_KEY="sk-xxxxxxxxxxxxxx"
export CAMPUS_AI_BASE_URL="https://ark.cn-beijing.volces.com/api/v3"
export CAMPUS_AI_MODEL="doubao-seed-2-1-turbo-260628"   # 可选，覆盖配置文件中的 model

# 也兼容 DeepSeek / Kimi 等任意 OpenAI 兼容服务：
# export CAMPUS_AI_BASE_URL="https://api.deepseek.com"
# export CAMPUS_AI_MODEL="deepseek-chat"
```

**方式二：直接写入配置文件**

编辑 `config/agent_llm_config.json`，在 `config` 对象中追加两个可选字段：

```json
{
  "config": {
    "model": "doubao-seed-2-1-turbo-260628",
    "api_key": "sk-xxxxxxxxxxxxxx",
    "base_url": "https://ark.cn-beijing.volces.com/api/v3",
    "temperature": 0.7,
    "top_p": 0.9,
    "max_completion_tokens": 10000,
    "timeout": 600,
    "thinking": "disabled"
  }
}
```

**方式三：沿用标准 OpenAI 环境变量**（`OPENAI_API_KEY` / `OPENAI_BASE_URL`）

> 我的 Agent 会自动识别以上任一配置，未配置某个字段时才报错。

### 3. 启动服务

```bash
bash scripts/run_web.sh          # 默认 8000 端口
bash scripts/run_web.sh 8080     # 指定端口
```

浏览器访问：**http://localhost:8000**

### 4. 验证

```bash
curl http://localhost:8000/api/health
# {"status":"ok","agent_ready":true,"service":"campus-ai-assistant","version":"1.0.0"}
```

---

## 四、云服务器部署

### 1. 上传项目到服务器

```bash
scp -r project/ user@your-server:/opt/campus-ai/
```

### 2. 服务器后台运行

```bash
cd /opt/campus-ai
nohup bash scripts/run_web.sh 8000 > /tmp/campus_ai.log 2>&1 &
```

### 3. Nginx 反向代理（可选，推荐）

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_buffering off;          # SSE 流式必需
        proxy_read_timeout 300s;      # 长回答需加大超时
        chunked_transfer_encoding on;
    }
}
```

```bash
nginx -t && nginx -s reload
```

### 4. 进程守护（systemd，可选）

```ini
[Unit]
Description=Campus AI Assistant
After=network.target

[Service]
WorkingDirectory=/opt/campus-ai
ExecStart=/opt/campus-ai/.venv/bin/python -m src.web_app
Environment=WEB_PORT=8000
Restart=always

[Install]
WantedBy=multi-user.target
```

---

## 五、内网穿透（不买服务器也能公网访问）

任选其一：

```bash
# frp（推荐，稳定）
frpc -c frpc.ini
# frpc.ini:
# [web]
# type = tcp
# local_ip = 127.0.0.1
# local_port = 8000
# remote_port = 8000

# cpolar
cpolar http 8000

# ngrok
ngrok http 8000
```

成功后把公网地址（如 `http://xxx.cpolar.cn:8000`）发给老师/评委即可在线演示。

---

## 六、知识库扩展

`scripts/import_kb.py` 中维护了官网资料 URL 列表，新增资料只需追加 URL：

```python
CAMPUS_URLS = [
    "https://www.hhpu.edu.cn/info/1032/12361.htm",   # 热线电话
    "https://www.hhpu.edu.cn/csz/index.htm",         # 教务处
    # 👇 在这里追加新的官网页面链接
]
```

然后重新导入：

```bash
uv run python scripts/import_kb.py
```

> 说明：校历详情页为图片形式，文字无法直接提取，助手会通过联网搜索获取本校校历最新信息。

---

## 七、云端一键部署（免本地安装 · 推荐无服务器同学）

> 适用场景：不想在自己电脑装 Python、想直接拿到**公网独立网址**（点开就能用，适合答辩演示）。
> 原理：代码推到云平台，云端自动构建运行，得到形如 `https://xxx.onrender.com` 的独立网址。

### 方式一：Render（免费，推荐）

项目已内置 `render.yaml`，操作三步：

1. 把项目代码推到一个 **GitHub 仓库**
2. 打开 [render.com](https://render.com)（GitHub 登录）→ **New → Blueprint**
3. 选择该仓库 → 点击 **Apply**，等待构建（约 5~10 分钟）

⚙️ 构建完成后需配置模型 Key：
- 在 Render 的 **Environment** 里添加：`CAMPUS_AI_API_KEY`（填你的 Key，火山方舟/DeepSeek/Kimi 均可）
- `CAMPUS_AI_BASE_URL`、`CAMPUS_AI_MODEL` 已在 `render.yaml` 预设（火山方舟豆包）

完成后访问 `https://campus-ai-assistant.onrender.com` 即可使用。

### 方式二：Docker 部署到任意云主机

已内置 `Dockerfile`，在任何支持 Docker 的平台/主机上：

```bash
docker build -t campus-ai .
docker run -d -p 8000:8000 \
  -e CAMPUS_AI_API_KEY="sk-xxxx" \
  -e CAMPUS_AI_BASE_URL="https://ark.cn-beijing.volces.com/api/v3" \
  -e CAMPUS_AI_MODEL="doubao-seed-2-1-turbo-260628" \
  campus-ai
```

curl http://localhost:8000/api/health 验证，然后把 8000 端口 / 域名解析开放给公网即可。

### 独立部署后的能力说明

| 能力 | 独立部署（云端/本机） | 平台部署（Coze 发布） |
|------|----------------------|----------------------|
| 对话（模型） | ✅ 用你自己的 Key | ✅ 平台内置 |
| 官网知识库 | ⚠️ 自动降级本地资料库 `assets/data/campus_pages.json` | ✅ 完整 RAG |
| 联网搜索 | ⚠️ 自动降级免费搜索（DuckDuckGo/Bing/Baidu） | ✅ 平台搜索 |
| 多轮记忆 | ✅ 内存记忆（重启清空） | ✅ 持久记忆 |

> 提示：独立部署下想增强知识库，可把官网资料整理成 JSON 放到 `assets/data/campus_pages.json`（参考 `scripts/export_local_kb.py`）；想用更专业的搜索，可后续接入自己的搜索 API 并替换 `campus_web_search_tool.py` 中的降级实现。

---

## 八、API 说明

### POST /api/chat

- 请求：`{"message": "学生证怎么补办", "session_id": "user-001"}`
- 响应：`text/event-stream` 流式（SSE），事件如下：

```
data: {"type":"start"}
data: {"type":"delta","content":"关于学生证补办..."}
data: {"type":"error","content":"..."}   # 出错时
data: {"type":"done"}
```

### GET /api/health

- 返回服务与 Agent 就绪状态

### POST /api/reset

- 清空指定 `session_id` 的对话记忆

---

## 九、常见问题

| 问题 | 处理 |
|------|------|
| 浏览器访问 `localhost:8000` 提示"无法访问/拒绝连接" | 服务需要**在你本机先启动**：在项目目录执行 `bash scripts/run_web.sh`，待日志出现 `Uvicorn running on http://0.0.0.0:8000` 后再访问。若服务跑在远程沙箱/服务器，需先部署或做端口转发 |
| 对话返回"资源点不足" | 平台免费配额耗尽，配置自己的模型 Key 后重启 |
| 无流式效果 | 检查 Nginx 是否关闭 `proxy_buffering` |
| 换端口 | 启动参数传端口或设 `WEB_PORT` 环境变量 |
| 知识库回答为空 | 运行知识库导入脚本，确保官网资料已入库 |
| 本地运行时知识库/联网搜索不可用 | 这两个能力依赖平台托管服务；本地无凭据时会自动降级——Agent 仍可基于模型自身知识回答，接入自己的搜索/知识服务后可恢复 |