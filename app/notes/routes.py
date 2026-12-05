from flask import Blueprint, jsonify, redirect, render_template, request, url_for

from .db import get_db

bp = Blueprint("notes", __name__)

MAX_LEN = 500


def _list_notes(limit: int = 100) -> list[dict]:
    # Parameterised query: user input never gets concatenated into SQL.
    return get_db().execute(
        "SELECT id, content, created_at FROM notes ORDER BY created_at DESC LIMIT %s",
        (limit,),
    ).fetchall()


@bp.get("/")
def index():
    return render_template("index.html", notes=_list_notes(), max_len=MAX_LEN)


@bp.post("/notes")
def create_note():
    content = (request.form.get("content") or "").strip()
    if not 1 <= len(content) <= MAX_LEN:
        error = f"A note must be between 1 and {MAX_LEN} characters."
        return render_template(
            "index.html", notes=_list_notes(), max_len=MAX_LEN, error=error
        ), 400

    db = get_db()
    with db.transaction():
        db.execute("INSERT INTO notes (content) VALUES (%s)", (content,))
    # 303 so a browser refresh does not resubmit the form.
    return redirect(url_for("notes.index"), code=303)


@bp.get("/api/notes")
def api_notes():
    notes = [
        {**n, "created_at": n["created_at"].isoformat()} for n in _list_notes()
    ]
    return jsonify(notes)


@bp.get("/healthz")
def healthz():
    """Liveness + DB readiness, used by Docker, the deploy pipeline and monitoring."""
    try:
        get_db().execute("SELECT 1")
    except Exception:
        return jsonify(status="error", database="unreachable"), 503
    return jsonify(status="ok", database="ok")
