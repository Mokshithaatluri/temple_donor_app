from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3

app = Flask(__name__)
app.secret_key = "shiva_temple_secret"

# ---------- DATABASE ----------
def get_db_connection():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS donors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            amount INTEGER,
            payment_mode TEXT,
            transaction_id TEXT,
            date TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------- ROUTES ----------
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/donors")
def donors():
    search = request.args.get("search", "")

    conn = get_db_connection()
    if search:
        donors = conn.execute(
            "SELECT * FROM donors WHERE name LIKE ? ORDER BY id DESC",
            ('%' + search + '%',)
        ).fetchall()
    else:
        donors = conn.execute(
            "SELECT * FROM donors ORDER BY id DESC"
        ).fetchall()

    conn.close()
    return render_template("donors.html", donors=donors, search=search)

@app.route("/donor/<int:id>")
def donor_details(id):
    conn = get_db_connection()
    donor = conn.execute("SELECT * FROM donors WHERE id=?", (id,)).fetchone()
    conn.close()
    return render_template("donor_details.html", donor=donor)

# ---------- ADMIN ----------
@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "admin123":
            session["admin"] = True
            return redirect(url_for("add_donor"))
    return render_template("admin_login.html")

@app.route("/admin/add", methods=["GET", "POST"])
def add_donor():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    if request.method == "POST":
        conn = get_db_connection()
        conn.execute("""
            INSERT INTO donors (name, amount, payment_mode, transaction_id, date)
            VALUES (?, ?, ?, ?, ?)
        """, (
            request.form["name"],
            request.form["amount"],
            request.form["payment_mode"],
            request.form["transaction_id"],
            request.form["date"]
        ))
        conn.commit()
        conn.close()
        return redirect(url_for("donors"))

    return render_template("add_donor.html")

@app.route("/admin/delete/<int:id>")
def delete_donor(id):
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = get_db_connection()
    conn.execute("DELETE FROM donors WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for("donors"))

@app.route("/logout")
def logout():
    session.pop("admin", None)
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)

