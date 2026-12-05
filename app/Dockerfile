# Runtime image for the notes web app.
FROM python:3.12-slim

# No .pyc files, unbuffered logs (so `docker logs` is live), no pip cache in the image.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Unprivileged user: if the app is compromised it is not root in the container.
RUN groupadd --system app && useradd --system --gid app --no-create-home app

# Dependencies first so this layer is cached until requirements.txt changes.
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY notes ./notes
COPY wsgi.py .

USER app

EXPOSE 8000

# Healthy only if the app answers AND can reach the database (/healthz returns 503 otherwise).
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=4)"]

# gunicorn, not the Flask dev server. Logs go to stdout/stderr.
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-", "wsgi:app"]
