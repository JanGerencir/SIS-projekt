FROM python:3.13.18-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    FLASK_APP=app:create_app

WORKDIR /app

# sigurnosne zakrpe paketa osnovne slike (Z-19)
RUN apt-get update \
 && apt-get upgrade -y --no-install-recommends \
 && rm -rf /var/lib/apt/lists/*

RUN groupadd --system portal \
 && useradd --system --gid portal --no-create-home --shell /usr/sbin/nologin portal \
 && mkdir -p /data/uploads /var/log/portal \
 && chown portal:portal /data/uploads /var/log/portal

COPY requirements.txt .
# pip nije potreban u radu aplikacije, pa se nakon instalacije uklanja (Z-19)
RUN pip install --no-cache-dir -r requirements.txt \
 && pip uninstall -y pip

COPY app ./app
COPY run.py .
# NAMJERNA GREŠKA 4 (v1): direktorij za upload unutar web roota (static/uploads)
RUN mkdir -p app/static/uploads && chown portal:portal app/static/uploads

USER portal
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/prijava', timeout=3)"]

# NAMJERNA GREŠKA 9 (v1): pokretanje razvojnim poslužiteljem (app.run(debug=True)) umjesto gunicorna
CMD ["python", "run.py"]
