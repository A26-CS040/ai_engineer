FROM python:3.12-slim

WORKDIR /app
COPY service/requirements.txt service/requirements.txt
RUN pip install --no-cache-dir -r service/requirements.txt
COPY service/*.py service/
COPY models/forecasting_berat.joblib models/forecasting_berat.joblib

WORKDIR /app/service
USER 65534:65534
CMD ["sh", "-c", "exec uvicorn app:app --host 0.0.0.0 --port ${PORT:-8001}"]
