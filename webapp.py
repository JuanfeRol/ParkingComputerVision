from flask import Flask, render_template, send_from_directory, jsonify
import pickle
import csv
import os

APP_DIR = os.path.dirname(__file__)
COORD_FILE = os.path.join(APP_DIR, 'CarParkPos')
STATE_FILE = os.path.join(APP_DIR, 'state.csv')

app = Flask(__name__)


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


if __name__ == '__main__':
    app.run(debug=True)
