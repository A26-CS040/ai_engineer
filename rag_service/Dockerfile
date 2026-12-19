FROM python:3.12-slim
WORKDIR /app
COPY rag_service/requirements.txt /app/rag_service/requirements.txt
RUN pip install --no-cache-dir -r /app/rag_service/requirements.txt
COPY rag_service/app.py /app/rag_service/app.py
COPY spec/RAG/knowledge_base_goldtrack.json /app/spec/RAG/knowledge_base_goldtrack.json
RUN mkdir -p /app/rag_service/data && chmod 777 /app/rag_service/data
EXPOSE 7860
CMD ["uvicorn", "rag_service.app:app", "--host", "0.0.0.0", "--port", "7860"]
