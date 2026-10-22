FROM python:3.12-slim
WORKDIR /app
COPY services/controller /app/services/controller
RUN pip install --no-cache-dir -r /app/services/controller/requirements.txt
ENV PYTHONPATH=/app
USER 65532:65532
CMD ["python", "-m", "services.controller.monitor"]
