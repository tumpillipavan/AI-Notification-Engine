from datetime import datetime, timedelta
from typing import Dict, List

class FatigueController:
    def __init__(self, max_per_hour: int = 5, cooldown_minutes: int = 2):
        self.max_per_hour = max_per_hour
        self.cooldown_minutes = cooldown_minutes
        self.history: Dict[str, List[datetime]] = {}

    def _cleanup_history(self, user_id: str):
        if user_id not in self.history:
            return
        cutoff = datetime.now() - timedelta(hours=1)
        self.history[user_id] = [ts for ts in self.history[user_id] if ts > cutoff]

    def check_fatigue(self, user_id: str) -> tuple[bool, str]:
        self._cleanup_history(user_id)
        user_history = self.history.get(user_id, [])

        if len(user_history) >= self.max_per_hour:
            return False, f"User exceeded hourly limit of {self.max_per_hour}"

        if user_history:
            last_sent = user_history[-1]
            if datetime.now() < last_sent + timedelta(minutes=self.cooldown_minutes):
                return False, f"Cooldown active. Wait {self.cooldown_minutes} minutes between push alerts."

        return True, ""

    def record_sent(self, user_id: str):
        if user_id not in self.history:
            self.history[user_id] = []
        self.history[user_id].append(datetime.now())
