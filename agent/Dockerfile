FROM python:3.10-slim

WORKDIR /workspace

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

RUN pip install --no-cache-dir requests==2.32.3 pyyaml==6.0.2

COPY agent /workspace/agent

CMD ["python", "agent/agent.py", "--config", "agent/config.yaml"]
