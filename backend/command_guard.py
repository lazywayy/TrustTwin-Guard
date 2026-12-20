import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from typing import Set

# Shared secret for HMAC verification
SHARED_SECRET = b"trusttwin-demo-secret-change-later"

AUTHORIZED_ISSUERS = {
    "operator-console-01": {"operator", "admin"},
    "admin-workstation-01": {"admin"},
}

ALLOWLIST_ACTIONS = {
    "START_MOTOR",
    "STOP_MOTOR",
    "SET_SPEED",
    "RESET_ALARM",
    "REQUEST_RECOVERY",
}

@dataclass
class CommandDecision:
    is_approved: bool
    status: str  # "APPROVED" or "BLOCKED"
    reason: str
    command_id: str

class CommandGuard:
    def __init__(self, max_message_age_ms: int = 60000):
        self.max_message_age_ms = max_message_age_ms
        self.seen_nonces: Set[str] = set()

    def evaluate_command(
        self,
        command: dict,
        current_physical_risk: str,
        current_system_state: str,
    ) -> CommandDecision:
        cmd_id = command.get("command_id", "unknown")

        # 1. Check required fields
        required_fields = {
            "command_id", "issuer_id", "role", "action",
            "requested_at_ms", "expires_at_ms", "reason", "nonce", "signature"
        }
        if not required_fields.issubset(command.keys()):
            return CommandDecision(
                is_approved=False,
                status="BLOCKED",
                reason=f"Missing fields: {required_fields - set(command.keys())}",
                command_id=cmd_id,
            )

        # 2. Check HMAC / Signature
        if not self._verify_signature(command):
            return CommandDecision(
                is_approved=False,
                status="BLOCKED",
                reason="Invalid command signature/HMAC",
                command_id=cmd_id,
            )

        # 3. Check authorization (issuer and role)
        issuer = command["issuer_id"]
        role = command["role"]
        if issuer not in AUTHORIZED_ISSUERS or role not in AUTHORIZED_ISSUERS[issuer]:
            return CommandDecision(
                is_approved=False,
                status="BLOCKED",
                reason=f"Unauthorized issuer '{issuer}' or role '{role}'",
                command_id=cmd_id,
            )

        # 4. Check action allowlist
        action = command["action"]
        if action not in ALLOWLIST_ACTIONS:
            return CommandDecision(
                is_approved=False,
                status="BLOCKED",
                reason=f"Action '{action}' is not on the allowlist",
                command_id=cmd_id,
            )

        # 5. Check freshness & expiration
        now_ms = int(time.time() * 1000)
        if command["expires_at_ms"] < now_ms:
            return CommandDecision(
                is_approved=False,
                status="BLOCKED",
                reason="Command has expired",
                command_id=cmd_id,
            )
        if (now_ms - command["requested_at_ms"]) > self.max_message_age_ms:
            return CommandDecision(
                is_approved=False,
                status="BLOCKED",
                reason="Command is too old (stale)",
                command_id=cmd_id,
            )

        # 6. Check replay (nonce)
        nonce = command["nonce"]
        if nonce in self.seen_nonces:
            return CommandDecision(
                is_approved=False,
                status="BLOCKED",
                reason="Replayed command (nonce already seen)",
                command_id=cmd_id,
            )
        self.seen_nonces.add(nonce)

        # 7. Check physical state & twin risk
        if action == "START_MOTOR":
            if current_physical_risk in {"HIGH", "CRITICAL"}:
                return CommandDecision(
                    is_approved=False,
                    status="BLOCKED",
                    reason="Restart denied: elevated trusted thermal/physical risk",
                    command_id=cmd_id,
                )
            if current_system_state in {"SAFE_MODE", "FAULT_OR_ATTACK_SUSPECTED"}:
                return CommandDecision(
                    is_approved=False,
                    status="BLOCKED",
                    reason=f"Cannot start motor while in {current_system_state}",
                    command_id=cmd_id,
                )

        return CommandDecision(
            is_approved=True,
            status="APPROVED",
            reason="Command authorized and safe to execute",
            command_id=cmd_id,
        )

    def _verify_signature(self, command: dict) -> bool:
        signed_fields = [
            "command_id", "issuer_id", "role", "action",
            "requested_at_ms", "expires_at_ms", "reason", "nonce"
        ]
        try:
            payload = {field: command[field] for field in signed_fields}
            serialized = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
            expected_hmac = hmac.new(SHARED_SECRET, serialized, hashlib.sha256).hexdigest()
            return hmac.compare_digest(expected_hmac, str(command["signature"]))
        except Exception:
            return False

def generate_command_signature(command: dict) -> str:
    signed_fields = [
        "command_id", "issuer_id", "role", "action",
        "requested_at_ms", "expires_at_ms", "reason", "nonce"
    ]
    payload = {field: command[field] for field in signed_fields}
    serialized = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hmac.new(SHARED_SECRET, serialized, hashlib.sha256).hexdigest()
