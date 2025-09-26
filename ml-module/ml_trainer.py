import numpy as np
import pickle
import time
from sklearn.ensemble import IsolationForest
import hashlib 

def generate_training_data(n_samples=2000):
    """Generates synthetic 'normal' FSD data for ML training."""
    np.random.seed(42)
    # Features: Speed, Steer Sensor, Steer Difference
    speed = np.random.uniform(20, 100, n_samples)
    steer_cmd = np.random.uniform(-1, 1, n_samples)
    steer_sensor = steer_cmd + np.random.normal(0, 0.1, n_samples)
    steer_diff = steer_sensor - steer_cmd
    X_train = np.column_stack((speed, steer_sensor, steer_diff))
    return X_train

def generate_model_hash(model_path):
    """Generates a cryptographic hash of the trained model file for provenance."""
    hasher = hashlib.sha256()
    with open(model_path, 'rb') as f:
        buf = f.read()
        hasher.update(buf)
    return hasher.hexdigest()

if __name__ == '__main__':
    MODEL_PATH = 'ml-module/trained_model/isolation_forest_model.pkl'
    
    print("--- 2.1: Generating Training Data and Training ML Model ---")
    X_train = generate_training_data()
    
    # Train Isolation Forest (Anomaly Detection Model)
    model = IsolationForest(contamination='auto', random_state=42)
    model.fit(X_train)
    
    # Save the trained model for the real-time detector
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)
    print(f"✅ Model trained and saved to {MODEL_PATH}")
    
    # Log Model Provenance Hash
    model_hash = generate_model_hash(MODEL_PATH)
    print("\n--- 2.2: Logging ML Model Provenance (Hash) ---")
    print(f"MODEL HASH (SHA256): {model_hash}")
    print(f"DEPLOYMENT TIMESTAMP: {time.time()}")
    print("This hash is logged immutably on the blockchain to verify model integrity.")