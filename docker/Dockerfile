FROM python:3.14-slim AS builder

WORKDIR /app

COPY api/fastapi/requirements.txt /app/requirements-api.txt
COPY streamlit/requirements.txt /app/requirements-streamlit.txt

RUN pip install --no-cache-dir -r requirements-api.txt -r requirements-streamlit.txt

FROM python:3.14-slim

WORKDIR /app

RUN useradd --create-home appuser

RUN mkdir -p /app/data && chown appuser:appuser /app/data

COPY --from=builder /usr/local/lib/python3.14/site-packages /usr/local/lib/python3.14/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

COPY api/fastapi/app /app/api/fastapi/app
COPY streamlit/ /app/streamlit/
COPY docker/start.sh /app/start.sh
RUN chmod +x /app/start.sh

USER appuser

EXPOSE 8000 8501

HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')" || exit 1

CMD ["/app/start.sh"]