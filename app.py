from flask import Flask, render_template, request, send_file
import csv
import os
import requests
from datetime import datetime

app = Flask(__name__)

LOG_FILE = "attacks.csv"

if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Time", "IP Address", "Country", "City", "Username", "Password"])

@app.route("/")
def home():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")
    ip = request.remote_addr

    try:
        data = requests.get(f"http://ip-api.com/json/{ip}").json()
        country = data.get("country", "Unknown")
        city = data.get("city", "Unknown")
    except:
        country = "Unknown"
        city = "Unknown"

    time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(LOG_FILE, "a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([time, ip, country, city, username, password])

    return """
    <h2 style='color:red;'>Login Failed!</h2>
    <p>Invalid Username or Password.</p>
    <a href="/">Try Again</a>
    """

@app.route("/dashboard")
def dashboard():
    search = request.args.get("search", "").lower()
    logs = []

    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, "r") as file:
            reader = csv.reader(file)
            next(reader)
            logs = list(reader)

    if search:
        logs = [log for log in logs if search in " ".join(log).lower()]

    total_attacks = len(logs)
    unique_ips = len(set(log[1] for log in logs)) if logs else 0

    return render_template(
        "dashboard.html",
        logs=logs,
        total_attacks=total_attacks,
        unique_ips=unique_ips,
        search=search
    )

@app.route("/download")
def download():
    return send_file(LOG_FILE, as_attachment=True)


@app.route("/clear")
def clear_logs():
    with open(LOG_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Time", "IP Address", "Country", "City", "Username", "Password"])

    return """
    <script>
        alert("All logs cleared successfully!");
        window.location.href="/dashboard";
    </script>
    """


if __name__ == "__main__":
    app.run(debug=True)