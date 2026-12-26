FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.11-slim-bookworm
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    HF_HOME=/data/huggingface LANGSMITH_TRACING=false LANGCHAIN_TRACING_V2=false
COPY requirements.txt requirements-rg08.txt ./
RUN python -m pip install --no-cache-dir --upgrade pip && \
    python -m pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu && \
    python -m pip install --no-cache-dir -r requirements.txt -r requirements-rg08.txt 'sentence-transformers>=3,<6'
COPY src/ src/
COPY data/plan/ data/plan/
COPY data/knowledge/metadata/ data/knowledge/metadata/
COPY --from=frontend /build/dist/ frontend/dist/
RUN useradd --uid 10001 --create-home registerguard && mkdir /data && chown registerguard /data
USER registerguard
CMD ["sh", "-c", "exec python -m uvicorn src.api.preview:create_app --factory --host 0.0.0.0 --port ${PORT:-8000} --workers 1 --no-proxy-headers --no-access-log"]
