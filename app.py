
from functools import wraps

from flask import Flask, flash, render_template, Response, request, redirect, session, jsonify, url_for
import os
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__, static_folder='.', static_url_path='', template_folder='.')
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "development-secret-change-me")

DB = 'database.db'

CAMERAS = [
    {"name": "GT Road Junction", "location": "Islamabad", "coordinates": "33.6844,73.0479", "status": "Online"},
    {"name": "Blue Area Camera", "location": "Islamabad", "coordinates": "33.6999,73.0364", "status": "Online"},
    {"name": "Rawalpindi Bypass", "location": "Rawalpindi", "coordinates": "33.5651,73.0169", "status": "Maintenance"},
    {"name": "Saddar Traffic Point", "location": "Rawalpindi", "coordinates": "33.5975,73.0471", "status": "Online"},
]

SIGNAL_STATUSES = [
    {"id": "signal-1", "name": "Junction A", "location": "Islamabad City Center", "state": "green", "timing": "Auto"},
    {"id": "signal-2", "name": "Junction B", "location": "Rawalpindi Bypass", "state": "yellow", "timing": "Auto"},
    {"id": "signal-3", "name": "Junction C", "location": "Saddar Road", "state": "red", "timing": "Auto"},
]

SIGNAL_SYSTEM = {
    "last_event": "System monitoring normal traffic flow across all lanes.",
    "mode": "Automatic AI",
    "ambulance_detected": False,
    "priority_signal": "signal-1",
}

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )''')
    c.execute('''CREATE TABLE IF NOT EXISTS traffic_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        vehicle_count INTEGER,
        density TEXT,
        timestamp TEXT
    )''')
    conn.commit()
    conn.close()

init_db()

def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login', next=request.full_path.rstrip('?')))
        return view(*args, **kwargs)
    return wrapped_view

@app.route('/')
def index():
    return redirect(url_for('home'))

@app.route('/health')
def health():
    return jsonify({"status": "ok"})

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        return do_login()
    return render_template('login.html', next_url=request.args.get('next', ''))

@app.route('/do_login', methods=['POST'])
def do_login():
    u = request.form.get('username', '').strip()
    p = request.form.get('password', '')
    next_url = request.form.get('next') or url_for('home')

    if not u or not p:
        flash('Enter both username and password.')
        return redirect(url_for('login', next=next_url))

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT password FROM users WHERE username=?", (u,))
    password_hashes = [row[0] for row in c.fetchall()]
    conn.close()

    if any(check_password_hash(password_hash, p) for password_hash in password_hashes):
        session['user'] = u
        if not next_url.startswith("/") or next_url.startswith("//"):
            next_url = url_for('home')
        return redirect(next_url)

    flash('Invalid username or password.')
    return redirect(url_for('login', next=next_url))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return redirect('/login')

    u = request.form.get('username', '').strip()
    p = request.form.get('password', '')
    if not u or not p:
        return redirect('/login')

    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT 1 FROM users WHERE username=?", (u,))
    if c.fetchone():
        conn.close()
        return redirect(url_for('login'))
    c.execute("INSERT INTO users (username,password) VALUES (?,?)", (u, generate_password_hash(p)))
    conn.commit()
    conn.close()
    return redirect(url_for('login'))

@app.route('/home')
def home():
    return render_template('home.html', username=session.get('user'))

@app.route('/cameras')
@login_required
def cameras():
    location = (request.args.get('location', '') or '').strip()
    if location:
        filtered = [
            camera for camera in CAMERAS
            if location.lower() in camera['name'].lower() or location.lower() in camera['location'].lower()
        ]
    else:
        filtered = CAMERAS

    return render_template('cameras.html', cameras=filtered, location=location)

@app.route('/signals')
@login_required
def signals():
    return render_template('signals.html', signal_system=SIGNAL_SYSTEM, signal_statuses=SIGNAL_STATUSES)

@app.route('/control_signals', methods=['POST'])
@login_required
def control_signals():
    action = request.form.get('action')

    if action == 'ambulance' and request.form.get('priority_signal') in {
        signal['id'] for signal in SIGNAL_STATUSES
    }:
        SIGNAL_SYSTEM['last_event'] = 'Emergency vehicle priority activated for selected corridor.'
        SIGNAL_SYSTEM['mode'] = 'Emergency Priority'
        SIGNAL_SYSTEM['ambulance_detected'] = True
        SIGNAL_SYSTEM['priority_signal'] = request.form.get('priority_signal', SIGNAL_SYSTEM['priority_signal'])
    elif action == 'resume':
        SIGNAL_SYSTEM['last_event'] = 'Emergency traffic priority cleared. Returning to standard AI control.'
        SIGNAL_SYSTEM['mode'] = 'Automatic AI'
        SIGNAL_SYSTEM['ambulance_detected'] = False
    elif action == 'manual':
        signal_id = request.form.get('signal_id')
        new_state = request.form.get('state')
        if new_state not in {'green', 'yellow', 'red'}:
            return redirect(url_for('signals'))
        for signal in SIGNAL_STATUSES:
            if signal['id'] == signal_id:
                signal['state'] = new_state
                signal['timing'] = 'Manual'
                SIGNAL_SYSTEM['last_event'] = f"Manual override received for {signal['name']} ({new_state})."
                break

    return redirect(url_for('signals'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

@app.route('/dashboard')
def dashboard():
    return render_template('templates/dashboard.html', username=session.get('user'))

@app.route('/video')
def video():
    return jsonify({"status": "off", "message": "The local camera is disabled."}), 503

@app.route('/stats')
def stats():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("SELECT vehicle_count FROM traffic_logs ORDER BY id DESC LIMIT 10")
    data = [x[0] for x in c.fetchall()][::-1]
    conn.close()
    return jsonify(data)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
