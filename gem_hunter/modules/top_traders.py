from ..models import Signal


def scan(api, symbols):
    out = []
    for sym in symbols:
        top = api.top_trader_ratio(sym, "1h", 4)
        crowd = api.crowd_ratio(sym, "1h", 4)
        if not top or not crowd:
            continue
        t_last, c_last = top[-1], crowd[-1]
        if t_last > 1.8 and c_last < 1.0:
            score = min(92.0, 70.0 + (t_last - 1.8) * 12.0 + (1.0 - c_last) * 10.0)
            out.append(Signal(sym, "LONG", "WHALES", score, [
                f"نسبة الحيتان LONG/SHORT = {t_last:.2f} مقابل الجمهور {c_last:.2f}"
            ]))
        elif t_last < 0.65 and c_last > 1.3:
            score = min(92.0, 70.0 + (0.65 - t_last) * 18.0 + (c_last - 1.3) * 10.0)
            out.append(Signal(sym, "SHORT", "WHALES", score, [
                f"نسبة الحيتان LONG/SHORT = {t_last:.2f} مقابل الجمهور {c_last:.2f}"
            ]))
    return out
