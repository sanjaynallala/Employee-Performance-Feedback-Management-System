from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# ---------------- DATABASE CONNECTION ----------------
def get_db_connection():
    conn = sqlite3.connect("eps.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- CREATE TABLES ----------------
def create_tables():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employee (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        department TEXT,
        role TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS feedback (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id INTEGER,
        manager_id INTEGER,
        work INTEGER,
        communication INTEGER,
        punctuality INTEGER,
        comments TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS performance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        emp_id INTEGER,
        avg_score REAL,
        month TEXT
    )
    """)

    conn.commit()
    conn.close()

# ---------------- INSERT SAMPLE USERS ----------------
def insert_sample_users():
    conn = get_db_connection()
    cursor = conn.cursor()

    users = [
        ("Sanjay", "IT", "employee"),
        ("Ravi", "IT", "manager"),
        ("Admin", "HR", "admin")
    ]

    for u in users:
        cursor.execute("""
        INSERT INTO employee (name, department, role)
        SELECT ?, ?, ?
        WHERE NOT EXISTS (SELECT 1 FROM employee WHERE name = ?)
        """, (u[0], u[1], u[2], u[0]))

    conn.commit()
    conn.close()

# ---------------- ROUTES ----------------
@app.route("/")
def home():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]

    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM employee WHERE name = ?",
        (username,)
    ).fetchone()
    conn.close()

    if user:
        role = user["role"]

        if role == "employee":
            return redirect(url_for("employee_dashboard", name=username))
        elif role == "manager":
            return redirect(url_for("manager_dashboard", name=username))
        else:
            return redirect(url_for("admin_dashboard", name=username))
    else:
        return "User not found"

@app.route("/employee/<name>")
def employee_dashboard(name):
    conn = get_db_connection()
    feedbacks = conn.execute(
        "SELECT * FROM feedback WHERE emp_id = (SELECT id FROM employee WHERE name = ?)",
        (name,)
    ).fetchall()
    performance = conn.execute(
        "SELECT avg_score FROM performance WHERE emp_id = (SELECT id FROM employee WHERE name = ?)",
        (name,)
    ).fetchone()
    conn.close()
    return render_template("employee.html", name=name, feedbacks=feedbacks, performance=performance)

@app.route("/manager/<name>")
def manager_dashboard(name):
    conn = get_db_connection()
    employees = conn.execute(
        "SELECT * FROM employee WHERE role='employee'"
    ).fetchall()
    conn.close()
    return render_template("manager.html", name=name, employees=employees)

@app.route("/manager_feedback/<manager>", methods=["POST", "GET"])
def manager_feedback(manager):
    conn = get_db_connection()
    employees = conn.execute(
        "SELECT * FROM employee WHERE role='employee'"
    ).fetchall()
    conn.close()
    
    if request.method == "POST":
        emp_id = request.form["emp_id"]
        work = int(request.form["work"])
        communication = int(request.form["communication"])
        punctuality = int(request.form["punctuality"])
        comments = request.form["comments"]
        avg_score = (work + communication + punctuality) / 3

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO feedback (emp_id, manager_id, work, communication, punctuality, comments)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (emp_id, 1, work, communication, punctuality, comments))
        cursor.execute("""
            INSERT INTO performance (emp_id, avg_score, month)
            VALUES (?, ?, 'December')
        """, (emp_id, avg_score))
        conn.commit()
        conn.close()

        # Render styled success page instead of plain text
        return render_template("feedback_success.html", manager=manager)

    return render_template("manager_feedback.html", manager=manager, employees=employees)

@app.route("/admin/<name>")
def admin_dashboard(name):
    conn = get_db_connection()
    data = conn.execute(
        "SELECT e.name, p.avg_score FROM employee e LEFT JOIN performance p ON e.id=p.emp_id"
    ).fetchall()
    conn.close()
    return render_template("admin.html", name=name, data=data)

# ---------------- MAIN ----------------
if __name__ == "__main__":
    create_tables()
    insert_sample_users()
    app.run(debug=True)
