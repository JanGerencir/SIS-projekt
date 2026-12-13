FROM python:3.13.18-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

RUN groupadd --system monitor \
 && useradd --system --gid monitor --no-create-home --shell /usr/sbin/nologin monitor \
 && mkdir -p /var/log/alerts \
 && chown monitor:monitor /var/log/alerts

WORKDIR /monitor
COPY monitor.py .

USER monitor
HEALTHCHECK NONE
CMD ["python", "monitor.py"]
