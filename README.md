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

## Run locally (without Docker for the app)

Requires Python 3.12+ (tested on 3.12 and 3.15) and a PostgreSQL instance.
If you have no PostgreSQL, start a throwaway one with Docker:

```bash
docker run -d --name notes-db -p 127.0.0.1:5432:5432 \
  -e POSTGRES_USER=notes -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=notes \
  postgres:17-alpine
```

Linux / macOS (bash):

```bash
cd app
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
export DATABASE_URL=postgresql://notes:change-me@127.0.0.1:5432/notes
flask --app notes init-db
pytest
flask --app notes run          # http://127.0.0.1:5000
```

Windows (PowerShell):

```powershell
cd app
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # needs: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements-dev.txt
$env:DATABASE_URL = "postgresql://notes:change-me@127.0.0.1:5432/notes"
flask --app notes init-db
pytest
flask --app notes run          # http://127.0.0.1:5000
```

Use `127.0.0.1` rather than `localhost` in `DATABASE_URL`: on some machines
`localhost` resolves to IPv6 `::1` first, and a database published only on IPv4
then stalls every new connection.

Clean up the throwaway database with `docker rm -f notes-db`.

## Repository layout

```
app/        Flask application, schema and tests
```
