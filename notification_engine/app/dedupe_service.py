import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Optional

class DedupeService:
    def __init__(self, window_minutes: int = 10):
        self.window_minutes = window_minutes
        self.recent_messages: Dict[str, List[tuple]] = {}

    def _get_hash(self, text: str) -> str:
        return hashlib.md5(text.lower().strip().encode()).hexdigest()

    def _cleanup_old_messages(self, user_id: str):
        if user_id not in self.recent_messages:
            return
        cutoff = datetime.now() - timedelta(minutes=self.window_minutes)
        self.recent_messages[user_id] = [
            msg for msg in self.recent_messages[user_id] if msg[1] > cutoff
        ]

    def check_exact_duplicate(self, user_id: str, dedupe_key: str) -> bool:
        self._cleanup_old_messages(user_id)
        if user_id not in self.recent_messages:
            return False
        for msg_hash, _ in self.recent_messages[user_id]:
            if msg_hash == dedupe_key:
                return True
        return False

    def check_near_duplicate(self, user_id: str, message: str) -> Optional[float]:
        self._cleanup_old_messages(user_id)
        if user_id not in self.recent_messages or not message:
            return None
        new_tokens = set(message.lower().split())
        if not new_tokens:
            return None
        return None

    def add_to_cache(self, user_id: str, message: str, dedupe_key: Optional[str] = None):
        if user_id not in self.recent_messages:
            self.recent_messages[user_id] = []
        msg_hash = dedupe_key if dedupe_key else self._get_hash(message)
        self.recent_messages[user_id].append((msg_hash, datetime.now()))

    def semantic_similarity_simulated(self, msg1: str, msg2: str) -> float:
        tokens1 = set(msg1.lower().split())
        tokens2 = set(msg2.lower().split())
        if not tokens1 or not tokens2:
            return 0.0
        intersection = tokens1.intersection(tokens2)
        union = tokens1.union(tokens2)
        return len(intersection) / len(union)
