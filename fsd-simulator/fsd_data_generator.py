import time
import random
import json
import numpy as np # Adding numpy here as it was missing in the original simplified version

def generate_fsd_data(is_attack=False):
    """Generates a single FSD data snapshot."""
    # Base parameters for normal driving
    base_speed = random.uniform(20, 100)
    base_steer = random.uniform(-1.0, 1.0) # -1.0 (left) to 1.0 (right)

    if is_attack:
        # Simulate a sensor spoofing attack: a large, uncommanded steering change
        spoofed_steer = base_steer + random.uniform(5.0, 10.0)
        security_flag = 'ATTACK'
    else:
        spoofed_steer = base_steer
        security_flag = 'NORMAL'

    data = {
        'timestamp': time.time(),
        'vehicle_id': 'AV-001',
        'speed_kph': round(base_speed + random.uniform(-5, 5), 2),
        'commanded_steer_angle': round(base_steer, 4),
        'sensor_steer_reading': round(spoofed_steer, 4),
        'security_state': security_flag
    }
    return data
    
if __name__ == '__main__':
    # Test generation for a few seconds
    print("--- Testing FSD Data Generation ---")
    for i in range(4):
        print(json.dumps(generate_fsd_data(is_attack=i > 2)))
        time.sleep(0.5)