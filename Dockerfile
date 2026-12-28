FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PM_PILOT=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -u 10001 -M mitra && mkdir private_data && chown mitra private_data
COPY backend backend
COPY frontend frontend
COPY demo demo
COPY main.py manage.py ./
USER 10001
VOLUME ["/app/private_data"]
EXPOSE 8000
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"
CMD ["python","-m","uvicorn","main:app","--host","0.0.0.0","--port","8000","--proxy-headers","--limit-concurrency","32"]
