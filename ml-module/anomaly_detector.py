import pickle
import numpy as np
import json
import requests 
import hashlib
import time
import sys

# --- Configuration ---
MODEL_PATH = 'ml-module/trained_model/isolation_forest_model.pkl'
API_URL = 'http://127.0.0.1:5000/api/log_alert' 
ANOMALY_THRESHOLD = 0.0 

# Ensure Python can find the generator file
# REPLACE WITH:
sys.path.append('./fsd-simulator') # Use the original folder name again
from fsd_data_generator import generate_fsd_data

def load_model(path):
    with open(path, 'rb') as f:
        return pickle.load(f)

def send_alert_to_blockchain(alert_data):
    """Sends the alert to the Flask API for logging on the blockchain."""
    try:
        response = requests.post(API_URL, json=alert_data)
        if response.status_code == 200:
            tx_id = response.json()['blockchain_details']['tx_id']
            print(" | ✅ Alert logged (TX ID: {0}...)".format(tx_id[:10]))
        else:
            print(" | ❌ Failed to log alert. Status: {0}".format(response.status_code))
    except requests.exceptions.ConnectionError:
        print(" | ❌ Could not connect to Blockchain API. Is the API running?")

if __name__ == '__main__':
    print("--- 5.1: Starting ML Anomaly Detector and Integration Test ---")
    
    # CRITICAL: This requires the Blockchain API server to be running in the other terminal!
    
    try:
        model = load_model(MODEL_PATH)
    except FileNotFoundError:
        print("ERROR: Model file not found. STOPPING. Ensure ml_trainer.py was run successfully.")
        sys.exit(1)

    print("\nStarting data stream (First 10 cycles are Normal, next 10 are ATTACK):")
    
    for i in range(20):
        is_attack = (i >= 10) 
        fsd_data = generate_fsd_data(is_attack)
        
        # Features for detection
        steer_diff = fsd_data['sensor_steer_reading'] - fsd_data['commanded_steer_angle']
        X = np.array([[
            fsd_data['speed_kph'], 
            fsd_data['sensor_steer_reading'],
            steer_diff
        ]])
        
        anomaly_score = model.decision_function(X)[0] 
        
        print("[{0}] Score: {1:.3f} | Actual: {2}".format(i+1, anomaly_score, fsd_data['security_state']), end="")

        if anomaly_score < ANOMALY_THRESHOLD:
            print(" | 🚨 ML ALERT!", end="")
            
            # Hash the raw data for immutable logging
            data_to_hash = json.dumps(fsd_data, sort_keys=True).encode('utf-8')
            data_hash = hashlib.sha256(data_to_hash).hexdigest()
            
            alert_payload = {
                'event_type': 'ML_ANOMALY_DETECTED',
                'vehicle_id': fsd_data['vehicle_id'],
                'anomaly_score': float(anomaly_score),
                'timestamp': fsd_data['timestamp'],
                'data_hash': data_hash,
            }
            send_alert_to_blockchain(alert_payload)
            
        else:
            print("")
            
        time.sleep(0.5)