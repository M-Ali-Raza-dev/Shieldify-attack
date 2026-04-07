# =============================================================================
# legit-server/server.py — Legitimate SSUET Student Portal (Real Backend)
# =============================================================================
#
# A real-world-style app:
#   - SQLite database with hashed passwords (werkzeug bcrypt)
#   - Only correct credentials work — wrong password is rejected
#   - Sessions with login/logout
#   - Per-student portal page pulled from DB
#
# Pre-seeded accounts (roll number → password):
#   2021-CS-001  →  ali123
#   2021-CS-002  →  sara456
#   2022-EE-010  →  bilal789
#   2022-SE-005  →  nimra321
#   2023-CS-033  →  usman654
#
# MITM demo impact:
#   The attacker's proxy intercepts the plaintext POST before it arrives here.
#   The stolen credentials are REAL — they actually log into this app.
#   Victim still gets in normally and never notices.
#
# Run:
#   python server.py
# =============================================================================

import sqlite3
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, session, g
from werkzeug.security import generate_password_hash, check_password_hash

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).resolve().parent
DB_PATH  = BASE_DIR / "portal.db"

app = Flask(__name__, template_folder="templates")
app.secret_key = "ssuet-portal-secret-key-2026"


# ── Database helpers ───────────────────────────────────────────────────────────
def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# ── Database initialisation & seeding ─────────────────────────────────────────
SEED_STUDENTS = [
    ("2021-CS-001", "ali123",   "Ali Hassan",   "BS Computer Science", 7, 3.72,
     "CS-401,CS-403,CS-405,CS-407,HU-401"),
    ("2021-CS-002", "sara456",  "Sara Ahmed",   "BS Computer Science", 7, 3.45,
     "CS-401,CS-403,CS-405,CS-407,HU-401"),
    ("2022-EE-010", "bilal789", "Bilal Raza",   "BS Electrical Engg",  5, 3.21,
     "EE-301,EE-303,EE-305,MA-301,HU-301"),
    ("2022-SE-005", "nimra321", "Nimra Khan",   "BS Software Engg",    5, 3.89,
     "SE-301,SE-303,CS-305,MA-301,HU-301"),
    ("2023-CS-033", "usman654", "Usman Tariq",  "BS Computer Science", 3, 3.10,
     "CS-201,CS-203,MA-201,PH-201,HU-201"),
]

def init_db():
    db = sqlite3.connect(DB_PATH)
    db.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            roll_number   TEXT    UNIQUE NOT NULL,
            password_hash TEXT    NOT NULL,
            name          TEXT    NOT NULL,
            program       TEXT    NOT NULL,
            semester      INTEGER NOT NULL,
            cgpa          REAL    NOT NULL,
            courses       TEXT    NOT NULL
        )
    """)
    db.commit()

    # Seed only if table is empty
    count = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    if count == 0:
        for roll, password, name, program, sem, cgpa, courses in SEED_STUDENTS:
            db.execute(
                "INSERT INTO students (roll_number, password_hash, name, program, semester, cgpa, courses) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                (roll, generate_password_hash(password), name, program, sem, cgpa, courses)
            )
        db.commit()
        print(f"[*] Database seeded with {len(SEED_STUDENTS)} student accounts.")

    db.close()


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.route("/", methods=["GET", "POST"])
def index():
    if "roll" in session:
        return redirect(url_for("portal"))
    if request.method == "POST":
        return redirect(url_for("login"), code=307)  # preserve POST body
    return render_template("login.html", error=None)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return redirect(url_for("index"))
    roll     = request.form.get("roll_number", "").strip()
    password = request.form.get("password", "").strip()

    if not roll or not password:
        return render_template("login.html", error="Please enter your roll number and password.")

    db      = get_db()
    student = db.execute(
        "SELECT * FROM students WHERE roll_number = ?", (roll,)
    ).fetchone()

    if student is None or not check_password_hash(student["password_hash"], password):
        return render_template("login.html", error="Invalid roll number or password.")

    session["roll"] = roll
    return redirect(url_for("portal"))


@app.route("/portal")
def portal():
    if "roll" not in session:
        return redirect(url_for("index"))

    db      = get_db()
    student = db.execute(
        "SELECT * FROM students WHERE roll_number = ?", (session["roll"],)
    ).fetchone()

    if student is None:
        session.clear()
        return redirect(url_for("index"))

    return render_template("portal.html", roll=session["roll"], student=student)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


# ── Entry point ────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import os
    init_db()
    # STANDALONE mode : no attacker proxy in front, bind on all interfaces
    # BEHIND PROXY    : set env var BEHIND_PROXY=1 to keep internal-only binding
    if os.environ.get("BEHIND_PROXY") == "1":
        HOST, PORT = "127.0.0.1", 8082
        print(f"[*] Legit server running on http://{HOST}:{PORT}  (internal, proxy mode)")
    else:
        HOST, PORT = "0.0.0.0", 8080
        print(f"[*] Legit server running on http://0.0.0.0:{PORT}  (standalone — no attacker)")
    app.run(host=HOST, port=PORT, debug=False)


