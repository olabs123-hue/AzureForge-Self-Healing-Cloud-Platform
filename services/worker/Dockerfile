FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY worker.py .
COPY publish_demo.py ./
USER 65534
CMD ["python", "worker.py"]
