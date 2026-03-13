import os
import requests

BASE_URL = os.environ.get("VIRTUNODE_BASE", "http://172.17.0.1:8000")
SESSION_ID = os.environ.get("SESSION_ID", "default")

def read_sensor(sensor_id: str):
    """Read a sensor value from the digital twin."""
    try:
        r = requests.get(
            f"{BASE_URL}/session/{SESSION_ID}/state",
            timeout=2
        )
        return r.json().get(sensor_id, 0)
    except Exception as e:
        print(f"[virtunode] Could not read sensor '{sensor_id}': {e}")
        return 0

def set_output(key: str, value):
    """Write an output value back to the digital twin."""
    try:
        requests.patch(
            f"{BASE_URL}/session/{SESSION_ID}/state",
            json={"updates": {key: value}},
            timeout=2
        )
    except Exception as e:
        print(f"[virtunode] Could not set output '{key}': {e}")

def get_all():
    """Get all sensor values at once."""
    try:
        r = requests.get(
            f"{BASE_URL}/session/{SESSION_ID}/state",
            timeout=2
        )
        return r.json()
    except Exception:
        return {}
