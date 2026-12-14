FROM python:3.13-slim
ARG RELEASE_VERSION=v1
ENV RELEASE_VERSION=${RELEASE_VERSION} PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py checks.py ./
USER 10001:10001
EXPOSE 8080
CMD ["python", "app.py"]
