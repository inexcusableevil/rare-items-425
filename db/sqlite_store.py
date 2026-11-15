import os
import sqlite3
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = ROOT / "sql"
SOURCE_DB = Path(
    os.environ.get("RAREFINDER_LEGACY_DB", ROOT / "data" / "rare_items.sqlite")
)


def connect(path=SOURCE_DB, *, read_only=True):
    if read_only:
        connection = sqlite3.connect(path.resolve().as_uri() + "?mode=ro",
                                     uri=True)
    else:
        connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.create_function("casefold", 1, str.casefold, deterministic=True)
    return connection


def read_queries():
    chunks = (SQL_DIR / "queries.sql").read_text(encoding="utf-8")
    queries = {}
    for chunk in chunks.split("-- name: ")[1:]:
        name, body = chunk.split("\n", 1)
        queries[name.strip()] = body.strip()
    return queries


QUERIES = read_queries()


def select(query, **params):
    with closing(connect()) as connection:
        return [
            dict(row) for row in connection.execute(QUERIES[query], params)
        ]
