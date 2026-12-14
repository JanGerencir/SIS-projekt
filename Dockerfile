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
# samo wheelovi s provjerenim hashevima iz requirements.txt; pip se nakon instalacije
# uklanja jer nije potreban u radu aplikacije (Z-19)
RUN pip install --no-cache-dir --only-binary :all: --require-hashes -r requirements.txt \
 && pip uninstall -y pip

COPY app ./app

USER portal
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/prijava', timeout=3)"]

# gunicorn bez debug načina; 1 proces i više threadova, pa security.log piše i rotira
# samo jedan proces (Z-14, Z-17)
CMD ["gunicorn", "--workers", "1", "--threads", "4", "--bind", "0.0.0.0:8000", \
     "--access-logfile", "-", "--no-control-socket", "app:create_app()"]
