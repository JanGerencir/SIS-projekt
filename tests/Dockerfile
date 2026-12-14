# Slika za lokalno pokretanje testova (docker-compose.test.yml).
FROM python:3.13.18-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
RUN useradd --create-home --shell /usr/sbin/nologin tester
COPY requirements-dev.txt /tmp/req/
RUN pip install --only-binary :all: --require-hashes -r /tmp/req/requirements-dev.txt
USER tester
WORKDIR /src
HEALTHCHECK NONE
