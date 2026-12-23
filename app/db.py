import sqlite3
from pathlib import Path

from flask import current_app, g


COMMENTS_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS season_comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    season INTEGER NOT NULL,
    display_name TEXT NOT NULL,
    comment TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""


def get_db():
    if "db" not in g:
        database_path = Path(current_app.config["DATABASE_PATH"]).resolve()
        if not database_path.exists():
            raise FileNotFoundError(f"Database file not found: {database_path}")
        g.db = sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)
        g.db.row_factory = sqlite3.Row
    return g.db


def get_comments_db():
    if "comments_db" not in g:
        database_path = Path(current_app.config["COMMENTS_DATABASE_PATH"]).resolve()
        database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row
        connection.executescript(COMMENTS_SCHEMA_SQL)
        g.comments_db = connection
    return g.comments_db


def close_db(_error=None):
    database = g.pop("db", None)
    if database is not None:
        database.close()


def close_comments_db(_error=None):
    database = g.pop("comments_db", None)
    if database is not None:
        database.close()


def init_db(app):
    app.teardown_appcontext(close_db)
    app.teardown_appcontext(close_comments_db)
