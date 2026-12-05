# Notes app: DevOps take-home

A minimal web application (Flask + PostgreSQL) used as the workload for the
containerisation, cloud, IaC, CI/CD and SRE tasks.

## Application

| Route         | Purpose                                         |
|---------------|-------------------------------------------------|
| `GET /`       | HTML page: list notes, form to add one          |
| `POST /notes` | Add a note (1–500 chars), redirects with 303    |
| `GET /api/notes` | Notes as JSON                               |
| `GET /healthz`   | 200 if the app can query the DB, else 503   |

Schema: [app/notes/schema.sql](app/notes/schema.sql), applied with `flask --app notes init-db`.

### Security notes
- All configuration comes from environment variables; `.env` is git-ignored and
  `.env.example` contains only placeholders.
- All SQL is parameterised; Jinja auto-escapes HTML output.
- Input length is validated in the app and enforced again by a `CHECK` constraint.

## Run locally (without Docker)

Requires Python 3.12+ and a PostgreSQL instance.

```bash
cd app
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
export DATABASE_URL=postgresql://notes:change-me@localhost:5432/notes
flask --app notes init-db
flask --app notes run
pytest
```

## Repository layout

```
app/        Flask application, schema and tests
```
