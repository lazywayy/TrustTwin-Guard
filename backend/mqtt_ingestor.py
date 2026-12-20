import paho.mqtt.client as mqtt
import json
import sys
import time
from pathlib import Path

# Ensure the project root is on sys.path so the script can be run
# directly (e.g. `python backend/mqtt_ingestor.py`) from any
# working directory.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.telemetry_validator import validate_record
from backend.run_pipeline import main as pipeline_main

# MQTT Broker Configuration
MQTT_BROKER = "localhost"
MQTT_PORT = 1883
MQTT_TOPICS = {
    "trusttwin/motor01/telemetry/raw": "telemetry_raw",
    "trusttwin/motor01/command/request": "command_request"
}

# Shared secret for HMAC verification
SHARED_SECRET = b"trusttwin-demo-secret-change-later"

# Mock function to simulate HMAC generation (for testing)
def generate_hmac(data: dict) -> str:
    import hmac
    import hashlib
    import json

    SIGNED_FIELDS = [
        "device_id", "seq", "timestamp", "temp_c", "current_rms_a",
        "vib_rms_g", "sample_window_ms", "firmware_version", "scenario"
    ]

    payload = {field: data[field] for field in SIGNED_FIELDS}
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hmac.new(SHARED_SECRET, serialized, hashlib.sha256).hexdigest()


def on_connect(client, userdata, flags, rc):
    print(f"Connected with result code {rc}")
    for topic, _ in MQTT_TOPICS.items():
        client.subscribe(topic)


def on_message(client, userdata, msg, manager):
    topic = msg.topic
    payload = msg.payload.decode("utf-8")

    try:
        data = json.loads(payload)

        if topic == MQTT_TOPICS["telemetry_raw"]:
            # Process telemetry data
            record = {"device_id": "motor01-node01", **data}
            validation_status, validation_reason = validate_record(record, previous_sequence=None)
            print(f"Telemetry validation: {validation_status} | Reason: {validation_reason}")
            # Prepare a simple telemetry payload for WebSocket clients
            telemetry_msg = {
                "timestamp": data.get("timestamp", ""),
                "temperature": data.get("temp_c"),
                "current": data.get("current_rms_a"),
                "vibration": data.get("vib_rms_g"),
                "trusted": validation_status == "VALID",
            }
            # Broadcast asynchronously (fire‑and‑forget)
            asyncio.create_task(manager.broadcast(telemetry_msg))

        elif topic == MQTT_TOPICS["command_request"]:
            print(f"Received command: {data}")
            # Future: could forward command decisions back via WS

    except Exception as e:
        print(f"Error processing message: {e}")

def run_mqtt_ingestor(manager):
    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = lambda client, userdata, msg: on_message(client, userdata, msg, manager)

    client.connect(MQTT_BROKER, MQTT_PORT)
    client.loop_start()
    # Keep the thread alive while FastAPI runs
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    run_mqtt_ingestor()