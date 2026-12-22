FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    FLASK_APP=run \
    DATABASE_PATH=/app/instance/f1_2026.sqlite

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY scripts ./scripts
COPY tests ./tests
COPY run.py .

RUN mkdir -p /app/instance

EXPOSE 5000

CMD ["flask", "--app", "run", "run", "--host=0.0.0.0", "--port=5000"]
