import sqlite3

from flask import current_app, g


def get_db():

    if "db" not in g:

        g.db = sqlite3.connect(
            current_app.config["DATABASE"]
        )

        g.db.row_factory = sqlite3.Row

    return g.db


def close_db(error=None):

    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():

    db = get_db()

    with current_app.open_resource(
        "database/schema.sql"
    ) as schema_file:

        db.executescript(
            schema_file.read().decode("utf-8")
        )

    db.commit()


def init_app(app):

    app.teardown_appcontext(close_db)