FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH" \
    PIP_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple \
    UV_DEFAULT_INDEX=https://pypi.tuna.tsinghua.edu.cn/simple

WORKDIR /app

RUN pip install --no-cache-dir "uv==0.10.9"

COPY pyproject.toml uv.lock ./
# 国内网络下用清华镜像会改写 lockfile 里的 registry/下载 URL，导致 --locked 判定 lockfile 过期。
# 镜像与 pypi.org 的版本/hash 一致，仅 URL 不同，故去掉 --locked，按 pyproject.toml 约束解析。
RUN uv sync --no-dev

COPY . .
RUN useradd --create-home --shell /usr/sbin/nologin appuser \
    && mkdir -p run_state run_reports \
    && chown -R appuser:appuser /app

USER appuser

VOLUME ["/app/run_state", "/app/run_reports"]

CMD ["python", "run_spider.py"]
