FROM python:3.12-slim
WORKDIR /app
COPY v6/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && useradd -u 10001 -m worker
COPY network_audit.py /app/
COPY v6/queue_lab.py /app/v6/
USER 10001
CMD ["python", "-m", "v6.queue_lab"]
