# app.py
from flask import Flask, request, jsonify, render_template, g
import sqlite3
from pathlib import Path
from datetime import datetime

# DB_PATH = Path(__file__).parent / "data" / "todos.db"
DB_PATH = Path("/app/data/todo.db")

def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        # ensure data folder exists
        DB_PATH.parent.mkdir(parents=True, exist_ok=True)
        db = g._database = sqlite3.connect(str(DB_PATH), check_same_thread=False)
        db.row_factory = sqlite3.Row
    return db

def init_db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(DB_PATH))
    c = db.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )
    db.commit()
    db.close()

app = Flask(__name__, static_folder="static", template_folder="templates")

@app.before_request
def startup():
    init_db()

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/todos", methods=["GET"])
def get_todos():
    db = get_db()
    cur = db.execute("SELECT id, title, done, created_at FROM todos ORDER BY id DESC")
    todos = [dict(row) for row in cur.fetchall()]
    return jsonify(todos)

@app.route("/api/todos", methods=["POST"])
def create_todo():
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "Title required"}), 400
    db = get_db()
    db.execute(
        "INSERT INTO todos (title, done, created_at) VALUES (?, ?, ?)",
        (title, 0, datetime.utcnow().isoformat()),
    )
    db.commit()
    return jsonify({"status": "ok"}), 201

@app.route("/api/todos/<int:todo_id>", methods=["PUT"])
def update_todo(todo_id):
    data = request.get_json() or {}
    title = data.get("title")
    done = data.get("done")
    db = get_db()
    if title is not None:
        db.execute("UPDATE todos SET title = ? WHERE id = ?", (title.strip(), todo_id))
    if done is not None:
        db.execute("UPDATE todos SET done = ? WHERE id = ?", (1 if done else 0, todo_id))
    db.commit()
    return jsonify({"status": "ok"})

@app.route("/api/todos/<int:todo_id>", methods=["DELETE"])
def delete_todo(todo_id):
    db = get_db()
    db.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    db.commit()
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    init_db()
    # debug=True for local/dev only
    app.run(host="0.0.0.0", port=5000, debug=True)
