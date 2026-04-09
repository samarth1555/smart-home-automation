from flask import Flask, render_template, jsonify, request, session, redirect
import threading, time
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret123"

USER = {"username": "admin", "password": "1234"}

devices = {"Light": False, "Fan": False, "AC": False}
history = []
temperature = 28

# LOGIN
@app.route('/', methods=["GET","POST"])
def login():
    if request.method == "POST":
        if request.form["username"]=="admin" and request.form["password"]=="1234":
            session["user"]="admin"
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid login")
    return render_template("login.html")

# DASHBOARD
@app.route('/dashboard')
def dashboard():
    if "user" not in session:
        return redirect("/")
    return render_template("index.html")

# API: GET DATA
@app.route('/api/status')
def status():
    return jsonify({
        "devices": devices,
        "history": history[-5:],
        "temperature": temperature,
        "time": datetime.now().strftime("%H:%M:%S")
    })

# TOGGLE
@app.route('/api/toggle/<device>')
def toggle(device):
    devices[device] = not devices[device]
    history.append(f"{device} toggled at {datetime.now().strftime('%H:%M:%S')}")
    return jsonify({"ok":True})

# AUTO OFF
def auto_off(device):
    time.sleep(5)
    devices[device] = False
    history.append(f"{device} auto OFF")

@app.route('/api/auto/<device>')
def auto(device):
    threading.Thread(target=auto_off, args=(device,)).start()
    return jsonify({"ok":True})

# TEMP SIMULATION
def temp_loop():
    global temperature
    while True:
        if devices["AC"]:
            temperature -= 1
        elif devices["Fan"]:
            temperature -= 0.5
        else:
            temperature += 0.5

        temperature = max(16, min(40, temperature))
        time.sleep(3)

threading.Thread(target=temp_loop, daemon=True).start()

# LOGOUT
@app.route('/logout')
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True, port=5500)