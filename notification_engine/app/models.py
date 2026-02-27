from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json
import hashlib
import secrets

class DB:
    def __init__(self):
        self.rules: List[Dict[str, Any]] = []
        self.notification_logs: List[Dict[str, Any]] = []
        self.deferred_events: List[Dict[str, Any]] = []
        self._next_rule_id = 1
        self._next_log_id = 1
        self._next_deferred_id = 1
        self.users: Dict[str, str] = {}
        self.sessions: Dict[str, str] = {}

    def _hash_password(self, password: str) -> str:
        return hashlib.sha256(password.encode()).hexdigest()

    def add_user(self, email: str, password: str) -> bool:
        if email.lower() in self.users:
            return False
        self.users[email.lower()] = self._hash_password(password)
        return True

    def verify_user(self, email: str, password: str) -> bool:
        stored = self.users.get(email.lower())
        if not stored:
            return False
        return stored == self._hash_password(password)

    def create_session(self, email: str) -> str:
        token = secrets.token_hex(32)
        self.sessions[token] = email.lower()
        return token

    def get_session_user(self, token: str) -> Optional[str]:
        return self.sessions.get(token)

    def email_exists(self, email: str) -> bool:
        return email.lower() in self.users

    def delete_session(self, token: str):
        self.sessions.pop(token, None)

    def add_rule(self, event_type: str, max_per_hour: int, decision_override: str, version: int = 1):
        for rule in self.rules:
            if rule["event_type"] == event_type:
                rule["active_flag"] = False

        rule = {
            "id": self._next_rule_id,
            "event_type": event_type,
            "max_per_hour": max_per_hour,
            "decision_override": decision_override,
            "version": version,
            "active_flag": True,
            "created_at": datetime.utcnow()
        }
        self.rules.append(rule)
        self._next_rule_id += 1
        return rule

    def add_log(self, user_id: str, event_type: str, message_hash: str, decision: str, reason: str, rule_applied: str, trace: List[str], fallback: bool, latency: float):
        log = {
            "id": self._next_log_id,
            "user_id": user_id,
            "event_type": event_type,
            "message_hash": message_hash,
            "decision": decision,
            "reason": reason,
            "rule_applied": rule_applied,
            "trace": trace,
            "fallback_triggered": fallback,
            "latency_ms": latency,
            "timestamp": datetime.utcnow()
        }
        self.notification_logs.append(log)
        self._next_log_id += 1
        return log

    def add_deferred(self, user_id: str, event_type: str, message: str, dedupe_key: str, priority_hint: str, expires_at: datetime):
        deferred = {
            "id": self._next_deferred_id,
            "user_id": user_id,
            "event_type": event_type,
            "message": message,
            "dedupe_key": dedupe_key,
            "priority_hint": priority_hint,
            "expires_at": expires_at,
            "retry_after": datetime.utcnow() + timedelta(minutes=5),
            "status": "pending"
        }
        self.deferred_events.append(deferred)
        self._next_deferred_id += 1
        return deferred

db_instance = DB()
