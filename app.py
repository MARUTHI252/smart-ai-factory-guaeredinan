import os
import random
import pandas as pd
from flask import Flask, render_template, jsonify, request

base_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(base_dir)

app = Flask(__name__, template_folder=os.path.join(base_dir, 'templates'))
app.secret_key = 'guardian_v32_no_redirect_fix'

DATA_STORE = {"inventory": []}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/auth/login', methods=['POST'])
def login():
    return jsonify({"status": "success"})


@app.route('/api/upload', methods=['POST'])
def upload_csv():
    if 'file' not in request.files:
        return jsonify({"error": "No file"}), 400

    file = request.files['file']

    try:
        df = pd.read_csv(file)
        df.columns = df.columns.str.strip().str.lower()

        new_inv = []
        for _, row in df.iterrows():
            new_inv.append({
                "id": str(row.get('id', row.get('machine_id', 'MID-' + str(random.randint(100,999))))),
                "name": str(row.get('name', row.get('machine_name', 'Industrial Asset'))),
                "t_limit": float(row.get('temp_limit', row.get('temperature', 85))),
                "p_limit": float(row.get('press_limit', row.get('pressure', 120))),
                "h_limit": float(row.get('hum_limit', row.get('humidity', 60)))
            })

        DATA_STORE["inventory"] = new_inv
        return jsonify({"status": "success", "count": len(new_inv)})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/machines', methods=['GET'])
def get_machines():
    return jsonify({"machines": DATA_STORE["inventory"]})


@app.route('/api/scan', methods=['POST'])
def scan():
    target_id = request.json.get('id')

    m = next((x for x in DATA_STORE["inventory"] if x['id'] == target_id),
             {"t_limit": 85, "p_limit": 120, "h_limit": 60})

    lt = round(random.uniform(m['t_limit'] - 10, m['t_limit'] + 20), 1)
    lp = round(random.uniform(m['p_limit'] - 20, m['p_limit'] + 30), 1)
    lh = round(random.uniform(m['h_limit'] - 10, m['h_limit'] + 15), 1)

    risk_pts = 0
    if lt > m['t_limit']: risk_pts += 1
    if lp > m['p_limit']: risk_pts += 1
    if lh > m['h_limit']: risk_pts += 1

    levels = {
        0: {"color": "#10b981", "status": "OPTIMAL"},
        1: {"color": "#ffcc00", "status": "WARNING"},
        2: {"color": "#ff9500", "status": "HIGH RISK"},
        3: {"color": "#ff3e00", "status": "CRITICAL"}
    }

    cfg = levels[risk_pts]

    return jsonify({
        "live": {
            "temp": lt,
            "press": lp,
            "hum": lh,
            "rpm": random.randint(1500, 3800)
        },
        "limits": m,
        "risk": int((risk_pts / 3) * 100) if risk_pts > 0 else 5,
        "cfg": cfg
    })


# ✅ FIXED CHAT ENDPOINT (was missing)
@app.route('/api/chat', methods=['POST'])
def chat():
    msg = request.json.get("msg", "")

    responses = [
        "System stable. No anomalies detected.",
        "Machine operating within safe parameters.",
        "Warning: monitor temperature trend closely.",
        "All systems nominal in current scan."
    ]

    return jsonify({"resp": random.choice(responses)})


if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=8080, use_reloader=False)