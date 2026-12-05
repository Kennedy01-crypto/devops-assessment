"""Database access: one connection per request, closed on teardown."""
from pathlib import Path

import click
import psycopg
from flask import current_app, g
from psycopg.rows import dict_row

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def get_db() -> psycopg.Connection:
    if "db" not in g:
        g.db = psycopg.connect(
            current_app.config["DATABASE_URL"],
            row_factory=dict_row,
            connect_timeout=5,
        )
    return g.db


def close_db(exc: BaseException | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    """Apply schema.sql. Run once per deploy, not on every worker start,
    so concurrent gunicorn workers do not race on CREATE TABLE."""
    with psycopg.connect(
        current_app.config["DATABASE_URL"], autocommit=True, connect_timeout=5
    ) as conn:
        conn.execute(SCHEMA_PATH.read_text())


@click.command("init-db")
def init_db_command() -> None:
    """Create tables if they do not exist."""
    init_db()
    click.echo("Database schema applied.")


def init_app(app) -> None:
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
