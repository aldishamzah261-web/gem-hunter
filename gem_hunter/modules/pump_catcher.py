import json
import os
import time
from ..indicators import pct_change
from ..models import Signal

DAY = 86400


def scan(api, symbols, min_price_pct=5.0, min_vol_spike=3.0):
    out = []
    for sym in symbols:
        candles = api.klines(sym, "15m", 25)
        if len(candles) < 21:
            continue
        avg_vol = sum(c["quote_volume"] for c in candles[-21:-1]) / 20.0
        last = candles[-1]
        prev = candles[-2]
        if avg_vol <= 0:
            continue
        vol_spike = last["quote_volume"] / avg_vol
        p_chg = pct_change(prev["close"], last["close"])
        if p_chg >= min_price_pct and vol_spike >= min_vol_spike:
            score = min(94.0, 72.0 + p_chg * 1.2 + (vol_spike - min_vol_spike) * 3.0)
            sig = Signal(sym, "LONG", "PUMP", score, [
                f"قفزة 15د +{p_chg:.1f}% مع حجم {vol_spike:.1f}x المتوسط"
            ])
            out.append((sig, last["close"]))
    return out


class PumpTracker:
    def __init__(self, state_dir, track_days=30, now_fn=time.time):
        self.path = os.path.join(state_dir, "pump_tracking.json")
        self.track_days = track_days
        self.now_fn = now_fn
        self.items = {}
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                self.items = json.load(f)

    def add(self, symbol, entry_price):
        now = self.now_fn()
        if symbol not in self.items:
            self.items[symbol] = {
                "entry": entry_price,
                "max_price": entry_price,
                "first_seen": now,
            }

    def update(self, prices):
        now = self.now_fn()
        cutoff = now - self.track_days * DAY
        kept = {}
        for sym, rec in self.items.items():
            if rec["first_seen"] < cutoff:
                continue
            p = prices.get(sym)
            if p is not None and p > rec["max_price"]:
                rec["max_price"] = p
            kept[sym] = rec
        self.items = kept

    def report(self):
        now = self.now_fn()
        rows = []
        for sym, rec in self.items.items():
            entry = rec["entry"]
            max_p = rec["max_price"]
            rows.append({
                "symbol": sym,
                "entry": entry,
                "max_price": max_p,
                "max_pct": pct_change(entry, max_p),
                "now_pct": pct_change(entry, max_p),
                "age_days": (now - rec["first_seen"]) / DAY,
            })
        return rows

    def save(self):
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.items, f, indent=2)
