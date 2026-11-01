FROM python:3.12-slim
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 ASTRASEC_MODE=private_pilot
COPY deploy/requirements.pilot.txt /app/deploy/requirements.pilot.txt
RUN pip install --no-cache-dir -r deploy/requirements.pilot.txt && useradd --uid 10001 --create-home astra
COPY app /app/app
COPY tools /app/tools
COPY agents /app/agents
COPY .streamlit/config.toml /app/.streamlit/config.toml
RUN mkdir -p /app/data/private /app/.streamlit && chown -R astra:astra /app/data /app/.streamlit
USER astra
EXPOSE 8502
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8502/_stcore/health',timeout=3)"
CMD ["python","-m","streamlit","run","app/main.py","--server.address=0.0.0.0","--server.port=8502","--server.headless=true","--server.enableXsrfProtection=true","--server.enableCORS=true"]
