import os
import time

import mysql.connector
from flask import Flask, jsonify, request

app = Flask(__name__)

# All database settings come from environment variables.
# The compose file must set them (see DB_* names below).
# DB_CONFIG = {
#     "host": os.environ.get("DB_HOST", "localhost"),
#     "port": int(os.environ.get("DB_PORT", "3306")),
#     "database": os.environ.get("DB_NAME", "appdb"),
#     "user": os.environ.get("DB_USER", "appuser"),
#     "password": os.environ.get("DB_PASSWORD", ""),
# }

from urllib.parse import urlparse, unquote

url = urlparse(os.environ["DATABASE_URL"])
DB_CONFIG = {
    "host": url.hostname,
    "port": url.port or 3306,
    "database": url.path.lstrip("/"),
    "user": unquote(url.username),
    "password": unquote(url.password),
}


def get_conn():
    return mysql.connector.connect(**DB_CONFIG)


def init_db(retries=30, delay=2):
    """Create the table. Retry, because MySQL may still be starting."""
    for attempt in range(1, retries + 1):
        try:
            conn = get_conn()
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS notes (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    text VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()
            cur.close()
            conn.close()
            print("Database is ready", flush=True)
            return
        except mysql.connector.Error as err:
            print(f"Database not ready ({attempt}/{retries}): {err}", flush=True)
            time.sleep(delay)
    raise RuntimeError("Could not connect to the database")


@app.get("/api/health")
def health():
    try:
        conn = get_conn()
        conn.close()
        return jsonify(backend="ok", database="ok")
    except mysql.connector.Error as err:
        return jsonify(backend="ok", database="down", error=str(err)), 503


@app.get("/api/notes")
def list_notes():
    conn = get_conn()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, text, created_at FROM notes ORDER BY id DESC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    for row in rows:
        row["created_at"] = row["created_at"].strftime("%Y-%m-%d %H:%M:%S")
    return jsonify(rows)


@app.post("/api/notes")
def add_note():
    data = request.get_json(silent=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify(error="text is required"), 400
    if len(text) > 255:
        return jsonify(error="text must be 255 characters or fewer"), 400

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO notes (text) VALUES (%s)", (text,))
    conn.commit()
    new_id = cur.lastrowid
    cur.close()
    conn.close()
    return jsonify(id=new_id, text=text), 201


@app.delete("/api/notes/<int:note_id>")
def delete_note(note_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM notes WHERE id = %s", (note_id,))
    conn.commit()
    cur.close()
    conn.close()
    return "", 204


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=8080)
