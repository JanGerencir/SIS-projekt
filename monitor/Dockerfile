FROM python:3.13.18-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

RUN apt-get update \
 && apt-get upgrade -y --no-install-recommends \
 && rm -rf /var/lib/apt/lists/* \
 && pip uninstall -y pip

RUN groupadd --system monitor \
 && useradd --system --gid monitor --no-create-home --shell /usr/sbin/nologin monitor \
 && mkdir -p /var/log/alerts \
 && chown monitor:monitor /var/log/alerts

WORKDIR /monitor
COPY monitor.py .

USER monitor
HEALTHCHECK --interval=10s --timeout=3s --start-period=5s --retries=3 \
  CMD ["python", "-c", "import os, sys, time; sys.exit(time.time() - os.path.getmtime('/var/log/alerts/.heartbeat') > 30)"]
CMD ["python", "monitor.py"]
