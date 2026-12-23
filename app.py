import os
import secrets
import sqlite3
from contextlib import closing

from flask import Flask, abort, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from pages import pages

BRAND = "SK Tech"  # <-- change your website name here

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "users.db")

app = Flask(__name__)
app.register_blueprint(pages)
# Set SECRET_KEY when deploying, otherwise everyone is logged out on restart
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)


def query(sql, params=()):
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        return db.execute(sql, params).fetchone()


query("""CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL
)""")


def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


@app.context_processor
def inject_globals():
    return {"brand": BRAND, "csrf_token": csrf_token}


@app.before_request
def check_csrf():
    if request.method == "POST":
        if not session.get("csrf") or request.form.get("csrf") != session["csrf"]:
            abort(400)


@app.route("/")
def home():
    if "email" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", email=session["email"])


@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if "@" not in email or len(password) < 6:
            error = "Enter a valid email and a password of 6+ characters."
        else:
            try:
                query("INSERT INTO users (email, password_hash) VALUES (?, ?)",
                      (email, generate_password_hash(password)))
                session.clear()
                session["email"] = email
                return redirect(url_for("home"))
            except sqlite3.IntegrityError:
                error = "That email is already registered."
    return render_template("auth.html", mode="register", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        row = query("SELECT password_hash FROM users WHERE email = ?", (email,))
        if row and check_password_hash(row[0], request.form.get("password", "")):
            session.clear()
            session["email"] = email
            return redirect(url_for("home"))
        error = "Wrong email or password."
    return render_template("auth.html", mode="login", error=error)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
