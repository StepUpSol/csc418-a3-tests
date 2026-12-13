FROM python:3.12-slim

# Chromium + driver for headless Selenium
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      chromium chromium-driver ca-certificates \
 && rm -rf /var/lib/apt/lists/*

ENV PATH="/usr/lib/chromium:${PATH}"

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY test_webapp.py .

# APP_URL is injected by the Jenkins pipeline (e.g. http://localhost:8080)
CMD ["python", "-u", "test_webapp.py"]
