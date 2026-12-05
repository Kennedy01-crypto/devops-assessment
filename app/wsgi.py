"""Entry point for gunicorn: `gunicorn wsgi:app`."""
from notes import create_app

app = create_app()
