FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m -u 10001 pilot && mkdir /data && chown pilot /data
COPY . .
USER pilot
CMD ["python", "-m", "uvicorn", "api:app", "--host", "0.0.0.0", "--no-access-log"]
