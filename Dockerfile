
FROM python:3.12-slim

WORKDIR /app

COPY requirements.lock .

RUN pip install --no-cache-dir -r requirements.lock

COPY src/ ./src/
COPY data/ ./data/
COPY scripts/ ./scripts/

ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
