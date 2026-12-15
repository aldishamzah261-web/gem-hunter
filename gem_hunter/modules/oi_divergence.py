from ..indicators import pct_change
from ..models import Signal


def scan(api, symbols):
    out = []
    for sym in symbols:
        candles = api.klines(sym, "1h", 5)
        oi = api.open_interest_hist(sym, "1h", 5)
        if len(candles) < 5 or len(oi) < 5:
            continue
        p_chg = pct_change(candles[0]["close"], candles[-1]["close"])
        oi_chg = pct_change(oi[0], oi[-1])
        if oi_chg > 15 and p_chg < -2:
            score = min(95.0, 72.0 + abs(p_chg) * 1.5 + (oi_chg - 15) * 0.4)
            out.append(Signal(sym, "SHORT", "OI", score, [
                f"OI +{oi_chg:.1f}% مع هبوط السعر {p_chg:.1f}% (امتصاص/توزيع)"
            ]))
        elif oi_chg > 15 and p_chg > 2:
            score = min(92.0, 70.0 + p_chg * 1.4 + (oi_chg - 15) * 0.4)
            out.append(Signal(sym, "LONG", "OI", score, [
                f"OI +{oi_chg:.1f}% مع صعود السعر +{p_chg:.1f}% (دخول سيولة)"
            ]))
    return out
