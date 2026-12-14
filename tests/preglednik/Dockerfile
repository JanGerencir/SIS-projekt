# Headless preglednici za ručne testove: je li ranjivost iskoristiva u stvarnom pregledniku
# (CSP, SameSite). Pokreće ga scripts/skeniranje/preglednik.sh.
FROM mcr.microsoft.com/playwright/python:v1.66.0-noble
RUN pip install --no-cache-dir --break-system-packages playwright==1.66.0
RUN useradd --create-home --shell /usr/sbin/nologin tester
USER tester
WORKDIR /work
HEALTHCHECK NONE
