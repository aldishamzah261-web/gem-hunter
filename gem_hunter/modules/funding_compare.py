from ..models import Signal


def bybit_funding_rates(get_json):
    try:
        data = get_json("https://api.bybit.com/v5/market/tickers", {"category": "linear"})
        rows = (data.get("result") or {}).get("list") or []
        return {r["symbol"]: float(r["fundingRate"]) for r in rows
                if r.get("symbol") and r.get("fundingRate") not in (None, "")}
    except Exception:
        return {}


def scan(binance_rates, symbols, get_json=None):
    bybit = bybit_funding_rates(get_json) if get_json else {}
    out = []
    for sym in symbols:
        b = binance_rates.get(sym)
        if b is None:
            continue
        diff = abs(b - bybit[sym]) if sym in bybit else 0.0
        if b < -0.0005 and diff > 0.0004:
            score = min(90.0, 72.0 + abs(b) * 15000 + diff * 15000)
            out.append(Signal(sym, "LONG", "FUNDING", score, [
                f"تمويل Binance سالب ({b*100:.3f}%) وفارق {diff*100:.3f}% عن Bybit"
            ]))
        elif b > 0.0008 and diff > 0.0004:
            score = min(90.0, 72.0 + b * 12000 + diff * 15000)
            out.append(Signal(sym, "SHORT", "FUNDING", score, [
                f"تمويل Binance مرتفع (+{b*100:.3f}%) وفارق {diff*100:.3f}% عن Bybit"
            ]))
    return out
