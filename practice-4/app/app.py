import os
import time
from contextlib import contextmanager

import psycopg2
from flask import Flask, Response, jsonify, render_template_string

app = Flask(__name__)

PAGE = """
<h1>Books: <span id="total">{{ books|length }}</span></h1>
<ol>{% for b in books %}<li>{{ b[1] }}</li>{% endfor %}</ol>
"""


def _settings():
    return {
        "host": os.environ["DB_HOST"],
        "port": int(os.environ.get("DB_PORT", 5432)),
        "dbname": os.environ["DB_NAME"],
        "user": os.environ["DB_USER"],
        "password": os.environ["DB_PASSWORD"],
        "connect_timeout": 3,
    }


@contextmanager
def db_cursor():
    connection = psycopg2.connect(**_settings())
    try:
        with connection, connection.cursor() as cur:
            yield cur
    finally:
        connection.close()


def fetch(sql, attempts=15, pause=1.0):
    """Выполняет SELECT, ожидая пока БД поднимется."""
    last_error = None
    for _ in range(attempts):
        try:
            with db_cursor() as cur:
                cur.execute(sql)
                return cur.fetchall()
        except psycopg2.OperationalError as exc:
            last_error = exc
            time.sleep(pause)
    raise RuntimeError("database is unreachable") from last_error


def all_books():
    return fetch("SELECT id, title FROM books ORDER BY id")


@app.get("/healthz")
def healthz():
    return jsonify(status="alive")


@app.get("/api/books")
def books():
    return jsonify([{"id": i, "title": t} for i, t in all_books()])


@app.get("/api/data")
def data():
    return books()


@app.get("/api/books/count")
def books_count():
    (total,) = fetch("SELECT COUNT(*) FROM books")[0]
    return Response(f'{{"count": {total}}}', mimetype="application/json")


@app.get("/")
def index():
    return render_template_string(PAGE, books=all_books())
