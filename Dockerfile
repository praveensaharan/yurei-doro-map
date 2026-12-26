# 幽霊道路マップ on Cloud Run: the static site and a read-only JSON API from one small container.
#   gcloud run deploy yurei-doro-map --source . --region asia-northeast1 --allow-unauthenticated
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=8080
WORKDIR /app
COPY server/requirements.txt server/requirements.txt
RUN pip install --no-cache-dir -r server/requirements.txt
COPY . .
RUN useradd --system --uid 10001 web && chown -R web /app
USER web
CMD exec uvicorn server.app:app --host 0.0.0.0 --port ${PORT} --no-access-log --proxy-headers --forwarded-allow-ips="*"
