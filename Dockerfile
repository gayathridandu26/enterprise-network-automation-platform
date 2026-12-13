FROM python:3.12.16-alpine3.25

WORKDIR /app

RUN apk upgrade --no-cache

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt && \
    pip check && \
    addgroup -g 10001 lab && \
    adduser -D -u 10001 -G lab lab && \
    mkdir -p /app/output /app/fixtures && \
    chown lab:lab /app/output /app/fixtures

COPY --chown=lab:lab . .

USER lab

RUN python generate_fixtures.py

ENV LAB_DB=/app/output/service.db \
    PYTHONDONTWRITEBYTECODE=1

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/ready',timeout=3)"

CMD ["uvicorn", "service:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
