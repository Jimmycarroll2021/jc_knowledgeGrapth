FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

RUN apt-get update && \
    apt-get install -y --no-install-recommends git openssh-client && \
    rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md run_dev_server.py ./
COPY src ./src
COPY slack-app-manifest.template.yaml ./slack-app-manifest.template.yaml

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir .

RUN mkdir -p /app/data/docs /app/data/test-runs

EXPOSE 8088

CMD ["python", "run_dev_server.py"]
