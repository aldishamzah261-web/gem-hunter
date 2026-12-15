import sys

from . import config
from .binance import BinanceFutures
from .dedup import Dedup
from .engine import combine
from .http_client import HttpClient, GeoBlocked, ApiError
from .indicators import atr, levels
from .modules import oi_divergence, top_traders, funding_compare, pump_catcher
from .notifier import Telegram, format_signal, format_pump_report


def safe(label, fn, default):
    try:
        return fn()
    except GeoBlocked:
        raise
    except Exception as e:
        print(f"[warn] {label} failed: {e}")
        return default


def run():
    tg = Telegram(config.TELEGRAM_BOT_TOKEN, config.TELEGRAM_CHAT_ID)
    http = HttpClient(config.BINANCE_HOSTS)
    api = BinanceFutures(http)
    dedup = Dedup(config.STATE_DIR, config.ALERT_COOLDOWN_HOURS)
    tracker = pump_catcher.PumpTracker(config.STATE_DIR, config.PUMP_TRACK_DAYS)

    try:
        tickers = api.top_symbols(config.TOP_N)
    except GeoBlocked:
        tg.send("⛔ Binance رفض الاتصال (451). شغّل السكربت من خادم في منطقة مسموحة أو غيّر BINANCE_HOSTS.")
        return 2
    except ApiError as e:
        tg.send(f"⚠️ تعذر جلب بيانات Binance: {e}")
        return 1

    symbols = [t["symbol"] for t in tickers]
    prices = {t["symbol"]: float(t["lastPrice"]) for t in tickers if t.get("lastPrice") is not None}

    signals = []
    signals += safe("OI", lambda: oi_divergence.scan(api, symbols), [])
    signals += safe("WHALES", lambda: top_traders.scan(api, symbols), [])
    signals += safe("FUNDING", lambda: funding_compare.scan(api.funding_rates(), symbols, http.get), [])

    pumps = safe("PUMP", lambda: pump_catcher.scan(
        api, symbols, config.PUMP_MIN_PRICE_CHANGE_PCT, config.PUMP_MIN_VOLUME_SPIKE), [])
    for sig, entry in pumps:
        signals.append(sig)
        tracker.add(sig.symbol, entry)
    tracker.update(prices)

    sent = 0
    for sig in combine(signals):
        if sig.score < config.MIN_SCORE or not dedup.allow(sig.symbol, sig.side):
            continue
        candles = safe("ATR", lambda: api.klines(sig.symbol, "4h", 60), [])
        a = atr([c["high"] for c in candles], [c["low"] for c in candles],
                [c["close"] for c in candles], config.ATR_PERIOD) if candles else None
        if not a:
            continue
        entry = prices.get(sig.symbol) or (candles[-1]["close"] if candles else None)
        if not entry:
            continue
        sl, tps = levels(entry, a, sig.side, config.SL_ATR_MULT, config.TP_ATR_MULTS)
        if tg.send(format_signal(sig, entry, sl, tps)):
            dedup.mark(sig.symbol, sig.side)
            sent += 1

    report = format_pump_report(tracker.report())
    if report and sys.argv[-1] == "--report":
        tg.send(report)

    dedup.save()
    tracker.save()
    print(f"done: {len(signals)} raw signals, {sent} alerts sent")
    return 0


if __name__ == "__main__":
    sys.exit(run())
