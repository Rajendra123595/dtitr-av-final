from flask import Flask, request, jsonify, render_template # <-- render_template added
import time
import random
import datetime # <-- datetime added

app = Flask(__name__)
# A simple list to simulate the immutable, append-only ledger storage
LEDGER = [] 

# Utility function to convert Unix timestamp to human-readable format
@app.template_filter('timestamp_to_local')
def timestamp_to_local(timestamp):
    return datetime.datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')

def submit_transaction_to_blockchain(data):
    """SIMULATED: In a real system, this sends a transaction to a Smart Contract."""
    
    log_entry = data.copy()
    log_entry["block_time"] = time.time()
    log_entry["tx_id"] = "TX-{0}".format(int(time.time() * 1000))
    log_entry["block_hash"] = "BLOCK_HASH_{0:x}".format(random.getrandbits(128))
    
    LEDGER.append(log_entry)
    
    print("🌐 Blockchain TX submitted: {0} | Event: {1}".format(log_entry["tx_id"], log_entry.get('event_type')))
    
    return {"tx_id": log_entry["tx_id"], "block_hash": log_entry["block_hash"]}

@app.route('/api/log_alert', methods=['POST'])
def log_alert():
    """Endpoint for the ML detector to log an anomaly alert."""
    alert_data = request.json
    
    if not alert_data:
        return jsonify({"status": "error", "message": "No data provided"}), 400

    confirmation = submit_transaction_to_blockchain(alert_data)
    
    return jsonify({
        "status": "success",
        "message": "Alert successfully logged to blockchain.",
        "blockchain_details": confirmation
    }), 200

@app.route('/api/audit_log', methods=['GET'])
def get_audit_log():
    """API Endpoint for auditors to view the immutable ledger."""
    return jsonify(LEDGER), 200

# NEW ROUTE: The actual Web UI endpoint
@app.route('/dashboard')
def dashboard():
    """Renders the HTML dashboard, passing the audit log to the template."""
    # Reverse the list so the newest events appear at the top
    return render_template('dashboard.html', audit_log=LEDGER[::-1]) 

if __name__ == '__main__':
    print("--- 4.1: Starting Blockchain Integration API (Flask) on port 5000 ---")
    app.run(host='0.0.0.0', port=5000)