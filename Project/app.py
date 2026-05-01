from flask import Flask, render_template, request, redirect, session, flash
import sqlite3
import pickle
import os
import sys
from functools import wraps

app = Flask(__name__)
app.secret_key = "heartcare_secret"

DB_NAME = "heartcare.db"


# -----------------------------
# LOGIN REQUIRED DECORATOR
# -----------------------------
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            return redirect("/")
        return f(*args, **kwargs)
    return decorated_function


# -----------------------------
# DATABASE INIT
# -----------------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS predictions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        age REAL,
        gender REAL,
        bp REAL,
        cholesterol REAL,
        heart_rate REAL,
        bmi REAL,
        diabetes REAL,
        smoking REAL,
        exercise INTEGER,
        diet INTEGER,
        alcohol INTEGER,
        stress INTEGER,
        sleep REAL,
        risk TEXT
    )
    """)

    conn.commit()
    conn.close()


init_db()


# -----------------------------
# LOAD ML MODEL
# -----------------------------
MODEL_PATH = os.path.join("model", "heart_model.pkl")

if not os.path.exists(MODEL_PATH):
    print("❌ Model file not found!")
    sys.exit()

with open(MODEL_PATH, "rb") as file:
    model = pickle.load(file)


# -----------------------------
# LOGIN
# -----------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect("/home")

        flash("Invalid Username or Password")
        return redirect("/")

    return render_template("login.html")


# -----------------------------
# SIGNUP
# -----------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO users(username,password) VALUES(?,?)",
                (username, password)
            )
            conn.commit()

        except sqlite3.IntegrityError:
            flash("User already exists")
            return redirect("/signup")

        finally:
            conn.close()

        flash("Account Created Successfully")
        return redirect("/")

    return render_template("signup.html")


# -----------------------------
# LOGOUT
# -----------------------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged Out Successfully")
    return redirect("/")


# -----------------------------
# HOME
# -----------------------------
@app.route("/home")
@login_required
def home():
    return render_template("home.html")


# -----------------------------
# ANALYSIS
# -----------------------------
@app.route("/analysis", methods=["GET", "POST"])
@login_required
def analysis():

    if request.method == "POST":

        age = float(request.form["age"])
        gender = float(request.form["gender"])
        bp = float(request.form["bp"])
        cholesterol = float(request.form["cholesterol"])
        heart_rate = float(request.form["heart_rate"])
        bmi = float(request.form["bmi"])
        diabetes = float(request.form["diabetes"])
        smoking = float(request.form["smoking"])

        exercise = int(request.form["exercise"])
        diet = int(request.form["diet"])
        alcohol = int(request.form["alcohol"])
        stress = int(request.form["stress"])
        sleep = float(request.form["sleep"])

        model_input = [
            age, gender, bp, cholesterol,
            heart_rate, bmi, diabetes, smoking
        ]

        prediction = model.predict([model_input])[0]
        risk = "High Risk" if prediction == 1 else "Low Risk"

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO predictions(
            age, gender, bp, cholesterol, heart_rate, bmi,
            diabetes, smoking,
            exercise, diet, alcohol, stress, sleep, risk
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            age, gender, bp, cholesterol, heart_rate, bmi,
            diabetes, smoking,
            exercise, diet, alcohol, stress, sleep,
            risk
        ))

        conn.commit()
        conn.close()

        return render_template("result.html", risk=risk)

    return render_template("analysis.html")


# -----------------------------
# DASHBOARD
# -----------------------------
@app.route("/dashboard")
@login_required
def dashboard():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM predictions")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM predictions WHERE risk='High Risk'")
    high = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM predictions WHERE risk='Low Risk'")
    low = cursor.fetchone()[0]

    cursor.execute("""
    SELECT id, age, bp, cholesterol, risk
    FROM predictions
    ORDER BY id DESC
    LIMIT 10
    """)
    recent = cursor.fetchall()

    conn.close()

    low_percent = (low / total * 100) if total else 0
    high_percent = (high / total * 100) if total else 0

    return render_template(
        "dashboard.html",
        total=total,
        high=high,
        low=low,
        recent=recent,
        low_percent=round(low_percent, 2),
        high_percent=round(high_percent, 2)
    )


# -----------------------------
# ABOUT
# -----------------------------
@app.route("/about")
@login_required
def about():
    return render_template("about.html")


# -----------------------------
# RUN APP
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)