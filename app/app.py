"""A tiny to-do app used as the system under test.

It has just enough features to write realistic UI and API tests against:
login/logout, a to-do list page, and a JSON API.
State is kept in memory, so restarting the container gives a clean slate.
"""
import os
import itertools
from functools import wraps

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-secret")

APP_USERNAME = os.environ.get("APP_USERNAME", "demo")
APP_PASSWORD = os.environ.get("APP_PASSWORD", "demo123")
# The reset endpoint only exists when explicitly enabled (test environments).
TESTING = os.environ.get("ENABLE_TEST_RESET", "false").lower() == "true"

_todos: dict[int, dict] = {}
_ids = itertools.count(1)


def _add_todo(title: str) -> dict:
    todo = {"id": next(_ids), "title": title, "done": False}
    _todos[todo["id"]] = todo
    return todo


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("user"):
            if request.path.startswith("/api/"):
                return jsonify(error="authentication required"), 401
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapper


# ---------- pages ----------

@app.get("/")
def index():
    return redirect(url_for("todos_page" if session.get("user") else "login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        if (request.form.get("username") == APP_USERNAME
                and request.form.get("password") == APP_PASSWORD):
            session["user"] = APP_USERNAME
            return redirect(url_for("todos_page"))
        error = "Invalid username or password"
    return render_template("login.html", error=error), (401 if error else 200)


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/todos")
@login_required
def todos_page():
    return render_template("todos.html", user=session["user"], todos=list(_todos.values()))


@app.post("/todos")
@login_required
def add_todo_form():
    title = request.form.get("title", "").strip()
    if title:
        _add_todo(title)
    return redirect(url_for("todos_page"))


@app.post("/todos/<int:todo_id>/toggle")
@login_required
def toggle_todo_form(todo_id):
    if todo_id in _todos:
        _todos[todo_id]["done"] = not _todos[todo_id]["done"]
    return redirect(url_for("todos_page"))


@app.post("/todos/<int:todo_id>/delete")
@login_required
def delete_todo_form(todo_id):
    _todos.pop(todo_id, None)
    return redirect(url_for("todos_page"))


# ---------- JSON API ----------

@app.get("/api/health")
def health():
    return jsonify(status="ok")


@app.post("/api/login")
def api_login():
    data = request.get_json(silent=True) or {}
    if data.get("username") == APP_USERNAME and data.get("password") == APP_PASSWORD:
        session["user"] = APP_USERNAME
        return jsonify(user=APP_USERNAME)
    return jsonify(error="invalid credentials"), 401


@app.get("/api/todos")
@login_required
def api_list():
    return jsonify(list(_todos.values()))


@app.post("/api/todos")
@login_required
def api_create():
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    if not title:
        return jsonify(error="title is required"), 400
    if len(title) > 100:
        return jsonify(error="title must be 100 characters or fewer"), 400
    return jsonify(_add_todo(title)), 201


@app.patch("/api/todos/<int:todo_id>")
@login_required
def api_update(todo_id):
    if todo_id not in _todos:
        return jsonify(error="not found"), 404
    data = request.get_json(silent=True) or {}
    if "done" in data:
        _todos[todo_id]["done"] = bool(data["done"])
    return jsonify(_todos[todo_id])


@app.delete("/api/todos/<int:todo_id>")
@login_required
def api_delete(todo_id):
    if _todos.pop(todo_id, None) is None:
        return jsonify(error="not found"), 404
    return "", 204


if TESTING:
    @app.post("/api/test/reset")
    def reset():
        """Wipe all data so each test starts from a known state."""
        _todos.clear()
        return "", 204


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
