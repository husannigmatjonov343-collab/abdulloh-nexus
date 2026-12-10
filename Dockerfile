# ---------- ABDULLOH NEXUS ----------
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Bog'liqliklar (kesh qatlami)
COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# Kod
COPY . .

# Root bo'lmagan foydalanuvchi
RUN useradd --create-home --uid 10001 nexus \
    && mkdir -p /app/logs \
    && chown -R nexus:nexus /app \
    && chmod +x /app/scripts/docker-entrypoint.sh
USER nexus

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=4).status==200 else 1)"

ENTRYPOINT ["/app/scripts/docker-entrypoint.sh"]
CMD ["python", "bot.py"]
