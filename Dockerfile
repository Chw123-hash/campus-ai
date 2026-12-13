# 校园事务 AI 助手 - 云端独立部署镜像
# 支持 Render / Railway / 任意 Docker 主机 一键部署
# 构建后访问 8000 端口即打开网页版

FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    COZE_WORKSPACE_PATH=/app

WORKDIR /app

# pycairo / dbus-python / PyGObject 需要从源码编译
RUN apt-get update && apt-get install -y --no-install-recommends build-essential pkg-config dbus libcairo2-dev libdbus-1-dev libglib2.0-dev libgirepository1.0-dev && rm -rf /var/lib/apt/lists/*

# 安装 uv 依赖管理工具
RUN pip install --no-cache-dir uv

# 先复制依赖清单，利用构建缓存
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev

# 复制项目代码
COPY src ./src
COPY config ./config
COPY assets ./assets
COPY scripts ./scripts

EXPOSE 8000

# 模型 Key 通过环境变量注入：
#   CAMPUS_AI_API_KEY / CAMPUS_AI_BASE_URL / CAMPUS_AI_MODEL
# 示例（火山方舟豆包）：
#   CAMPUS_AI_BASE_URL=https://ark.cn-beijing.volces.com/api/v3
#   CAMPUS_AI_MODEL=doubao-seed-2-1-turbo-260628
CMD ["uv", "run", "python", "-m", "src.web_app"]