import sqlite3
from pathlib import Path

from flask import current_app, g


def get_db():
    if "db" not in g:
        database_path = Path(current_app.config["DATABASE_PATH"]).resolve()
        if not database_path.exists():
            raise FileNotFoundError(f"Database file not found: {database_path}")
        g.db = sqlite3.connect(f"{database_path.as_uri()}?mode=ro", uri=True)
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(_error=None):
    database = g.pop("db", None)
    if database is not None:
        database.close()


def init_db(app):
    app.teardown_appcontext(close_db)
