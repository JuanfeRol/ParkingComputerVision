from flask import Flask, render_template, send_from_directory, jsonify, request, redirect, url_for, session
import pickle
import csv
import os

APP_DIR = os.path.dirname(__file__)
COORD_FILE = os.path.join(APP_DIR, 'CarParkPos')
STATE_FILE = os.path.join(APP_DIR, 'state.csv')

app = Flask(__name__)
app.secret_key = 'replace-this-with-a-better-secret'


ADMIN_USER = 'root'
ADMIN_PASS = 'root'

STATE_CHANGES_FILE = os.path.join(APP_DIR, 'state_changes.csv')


def load_positions():
    try:
        with open(COORD_FILE, 'rb') as f:
            posList = pickle.load(f)
    except Exception:
        posList = []
    # Assign numeric ids (0..n-1) to positions
    return [{'id': i, 'x': p[0], 'y': p[1]} for i, p in enumerate(posList)]


def load_states():
    states = {}
    if not os.path.exists(STATE_FILE):
        # create default CSV with all spots marked 'free'
        pos = load_positions()
        if pos:
            with open(STATE_FILE, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['id', 'state'])
                for p in pos:
                    writer.writerow([p['id'], 'free'])
    try:
        with open(STATE_FILE, 'r', newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:
                states[int(row['id'])] = row['state']
    except Exception:
        pass
    return states


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/positions')
def api_positions():
    pos = load_positions()
    states = load_states()
    # merge
    for p in pos:
        p['state'] = states.get(p['id'], 'free')
    return jsonify(pos)


def load_change_log():
    logs = []
    if os.path.exists(STATE_CHANGES_FILE):
        try:
            with open(STATE_CHANGES_FILE, 'r', newline='') as f:
                reader = csv.DictReader(f)
                for r in reader:
                    logs.append(r)
        except Exception:
            pass
    return logs


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        user = request.form.get('username')
        pw = request.form.get('password')
        if user == ADMIN_USER and pw == ADMIN_PASS:
            session['admin'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin_login.html', error='Credenciales inválidas')
    return render_template('admin_login.html')


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin', None)
    return redirect(url_for('admin_login'))


@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin'):
        return redirect(url_for('admin_login'))
    logs = load_change_log()
    return render_template('admin_dashboard.html', logs=logs)


if __name__ == '__main__':
    app.run(debug=True)
