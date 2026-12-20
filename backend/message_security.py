import hashlib
import hmac
import json


# Development-only shared secret.
# Do not use this fixed key for a real deployment.
SHARED_SECRET = b"trusttwin-demo-secret-change-later"


SIGNED_FIELDS = [
    "device_id",
    "seq",
    "timestamp",
    "temp_c",
    "current_rms_a",
    "vib_rms_g",
    "sample_window_ms",
    "firmware_version",
    "scenario",
]


def normalize_message(message: dict) -> dict:
    return {
        "device_id": str(message["device_id"]),
        "seq": int(message["seq"]),
        "timestamp": str(message["timestamp"]),
        "temp_c": float(message["temp_c"]),
        "current_rms_a": float(message["current_rms_a"]),
        "vib_rms_g": float(message["vib_rms_g"]),
        "sample_window_ms": int(message["sample_window_ms"]),
        "firmware_version": str(message["firmware_version"]),
        "scenario": str(message["scenario"]),
    }


def canonical_payload(message: dict) -> bytes:
    normalized = normalize_message(message)

    payload = {
        field: normalized[field]
        for field in SIGNED_FIELDS
    }

    serialized = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
    )

    return serialized.encode("utf-8")


def generate_hmac(message: dict) -> str:
    payload = canonical_payload(message)

    digest = hmac.new(
        SHARED_SECRET,
        payload,
        hashlib.sha256,
    )

    return digest.hexdigest()


def verify_hmac(message: dict, received_hmac: str) -> bool:
    try:
        expected_hmac = generate_hmac(message)
    except (KeyError, TypeError, ValueError):
        return False

    return hmac.compare_digest(
        expected_hmac,
        str(received_hmac),
    )