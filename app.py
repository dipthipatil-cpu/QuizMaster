 
from flask import Flask, request, send_from_directory, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "quizmaster_local_dev_key"


# Create database
def create_database():
    with sqlite3.connect("quizmaster.db") as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)


create_database()


# Homepage
@app.route("/")
@app.route("/index.html")
def home():
    return send_from_directory(app.root_path, "index.html")
@app.route("/style.css")
def stylesheet():
    return send_from_directory(app.root_path, "style.css")
@app.route("/ai-generator.html")
def ai_generator():
    return send_from_directory(app.root_path, "ai-generator.html")
@app.route("/quiz.html")
def quiz():
    return send_from_directory(app.root_path, "quiz.html")
@app.route("/result.html")
def result():
    return send_from_directory(app.root_path, "result.html")



# Registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return send_from_directory(app.root_path, "register.html")

    name = request.form["name"]
    email = request.form["email"]
    password = request.form["password"]
    confirm = request.form["confirmPassword"]

    if password != confirm:
        return "Passwords do not match! Please try again."

    hashed_password = generate_password_hash(password)

    try:
        with sqlite3.connect("quizmaster.db") as conn:
            conn.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )

        return "Registration Successful! Welcome to QuizMaster!"

    except sqlite3.IntegrityError:
        return "This email is already registered!"


# Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "GET":
        return send_from_directory(app.root_path, "login.html")

    email = request.form["email"]
    password = request.form["password"]

    with sqlite3.connect("quizmaster.db") as conn:
        conn.row_factory = sqlite3.Row

        user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

    if user and check_password_hash(user["password"], password):
        session["user_id"] = user["id"]
        session["user_name"] = user["name"]

        return redirect("/")

    return "Invalid email or password! Please try again."

# Check login status
@app.route("/auth-status")
def auth_status():
    if "user_id" in session:
        return {
            "logged_in": True,
            "name": session["user_name"]
        }

    return {"logged_in": False}
# Logout
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
