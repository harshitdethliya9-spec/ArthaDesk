from flask import Flask, render_template, request, redirect, session, flash
from config import get_db_connection
import bcrypt
from datetime import datetime
#Yeh
import re


def is_strong_password(password):
    if len(password) < 8:
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>]", password):
        return False
    return True
#yaha tak

app = Flask(__name__)
app.secret_key = "change_this_to_a_random_secret"

# ---------------- Helpers ----------------
def get_user_by_email(email):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("SELECT user_id, name, email, password FROM users WHERE email=%s", (email,))
    user = cursor.fetchone()
    cursor.close()
    db.close()
    return user

# ---------------- Routes ----------------
@app.route("/")
def home():
    if "user_id" in session:
        return redirect("/dashboard")
    return redirect("/login")

# ---------------- Signup ----------------
@app.route("/signup", methods=["GET","POST"])
def signup():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
#yaha se
        if not is_strong_password(password):
            flash("Password must be at least 8 characters, contain 1 uppercase letter and 1 special character")
            return redirect('/signup')
#yaha tak
        
        
        if get_user_by_email(email):
            flash("Email already registered")
            return redirect("/signup")

        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        hashed_str = hashed.decode('utf-8')

        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
                       (name, email, hashed_str))
        db.commit()
        cursor.close()
        db.close()
        flash("Signup successful. Please login.")
        return redirect("/login")
    return render_template("signup.html")

# ---------------- Login ----------------
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        user = get_user_by_email(email)
        if user:
            stored_hash = user[3]
            if bcrypt.checkpw(password.encode('utf-8'), stored_hash.encode('utf-8')):
                session["user_id"] = user[0]
                session["user_name"] = user[1]
                return redirect("/dashboard")
        flash("Invalid email or password")
        return redirect("/login")
    return render_template("login.html")

# ---------------- Dashboard ----------------
@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    uid = session["user_id"]
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM transactions WHERE user_id=%s ORDER BY date DESC", (uid,))
    transactions = cursor.fetchall()

    cursor.execute("SELECT IFNULL(SUM(amount),0) AS total_income FROM transactions WHERE user_id=%s AND type='Income'", (uid,))
    total_income = cursor.fetchone()["total_income"]

    cursor.execute("SELECT IFNULL(SUM(amount),0) AS total_expense FROM transactions WHERE user_id=%s AND type='Expense'", (uid,))
    total_expense = cursor.fetchone()["total_expense"]

    balance = total_income - total_expense

    cursor.close()
    db.close()
    return render_template("dashboard.html", transactions=transactions, total_income=total_income, total_expense=total_expense, balance=balance, user_name=session.get("user_name"))

# ---------------- Add Transaction ----------------
@app.route("/add", methods=["GET","POST"])
def add_transaction():
    if "user_id" not in session:
        return redirect("/login")
    if request.method == "POST":
        uid = session["user_id"]
        amount = request.form["amount"]
        category = request.form["category"].strip()
        trans_type = request.form["type"]
        description = request.form.get("description", "").strip()
        date_str = request.form["date"]
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
        except Exception:
            date_obj = datetime.today().date()

        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO transactions (user_id, amount, category, type, description, date) VALUES (%s,%s,%s,%s,%s,%s)",
            (uid, amount, category, trans_type, description, date_obj)
        )
        db.commit()
        cursor.close()
        db.close()
        return redirect("/dashboard")

    return render_template("add_transaction.html")

# ---------------- Edit Transaction ----------------
@app.route("/edit/<int:id>", methods=["GET","POST"])
def edit_transaction(id):
    if "user_id" not in session:
        return redirect("/login")
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM transactions WHERE transaction_id=%s AND user_id=%s", (id, session["user_id"]))
    trans = cursor.fetchone()

    if not trans:
        cursor.close()
        db.close()
        flash("Transaction not found")
        return redirect("/dashboard")

    if request.method == "POST":
        amount = request.form["amount"]
        category = request.form["category"].strip()
        trans_type = request.form["type"]
        description = request.form.get("description", "").strip()
        date_str = request.form["date"]
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
        except Exception:
            date_obj = trans["date"]

        cursor.execute("""
            UPDATE transactions
            SET amount=%s, category=%s, type=%s, description=%s, date=%s
            WHERE transaction_id=%s AND user_id=%s
        """, (amount, category, trans_type, description, date_obj, id, session["user_id"]))
        db.commit()
        cursor.close()
        db.close()
        return redirect("/dashboard")

    cursor.close()
    db.close()
    return render_template("edit_transaction.html", transaction=trans)

# ---------------- Delete Transaction ----------------
@app.route("/delete/<int:id>", methods=["POST"])
def delete_transaction(id):
    if "user_id" not in session:
        return redirect("/login")
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("DELETE FROM transactions WHERE transaction_id=%s AND user_id=%s", (id, session["user_id"]))
    db.commit()
    cursor.close()
    db.close()
    return redirect("/dashboard")

# ---------------- Logout ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

if __name__ == "__main__":
    app.run(debug=True)

