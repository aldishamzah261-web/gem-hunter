import json
import os
import time


class Dedup:
    def __init__(self, state_dir, cooldown_hours=8.0, now_fn=time.time):
        self.path = os.path.join(state_dir, "sent_alerts.json")
        self.cooldown_seconds = float(cooldown_hours) * 3600.0
        self.now_fn = now_fn
        self.records = {}
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                self.records = json.load(f)

    def allow(self, symbol, side):
        key = f"{symbol}:{side}"
        last_ts = self.records.get(key)
        if last_ts is None:
            return True
        return (self.now_fn() - float(last_ts)) >= self.cooldown_seconds

    def mark(self, symbol, side):
        key = f"{symbol}:{side}"
        self.records[key] = self.now_fn()

    def save(self):
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.records, f, indent=2)
