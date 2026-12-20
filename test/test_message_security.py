from backend.message_security import generate_hmac, verify_hmac


def make_message() -> dict:
    return {
        "device_id": "motor01-node01",
        "seq": 1,
        "timestamp": "2026-10-07T17:30:00+00:00",
        "temp_c": 42.5,
        "current_rms_a": 0.82,
        "vib_rms_g": 0.06,
        "sample_window_ms": 1000,
        "firmware_version": "simulator-1.0.0",
        "scenario": "NORMAL",
    }


def test_original_message_is_valid():
    message = make_message()
    message_hmac = generate_hmac(message)

    assert verify_hmac(message, message_hmac) is True


def test_modified_message_is_invalid():
    message = make_message()
    message_hmac = generate_hmac(message)

    modified_message = message.copy()
    modified_message["temp_c"] = 25.0

    assert verify_hmac(modified_message, message_hmac) is False


def test_changed_sequence_is_invalid():
    message = make_message()
    message_hmac = generate_hmac(message)

    modified_message = message.copy()
    modified_message["seq"] = 2

    assert verify_hmac(modified_message, message_hmac) is False