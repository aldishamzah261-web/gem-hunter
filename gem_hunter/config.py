import os

BINANCE_HOSTS = [h for h in os.getenv(
    "BINANCE_HOSTS", "https://fapi.binance.com"
).split(",") if h]

TOP_N = int(os.getenv("TOP_N", "50"))
MIN_SCORE = int(os.getenv("MIN_SCORE", "85"))
ALERT_COOLDOWN_HOURS = float(os.getenv("ALERT_COOLDOWN_HOURS", "8"))

ATR_PERIOD = 14
SL_ATR_MULT = 1.5
TP_ATR_MULTS = (1.5, 3.0, 4.5)

PUMP_MIN_PRICE_CHANGE_PCT = float(os.getenv("PUMP_MIN_PRICE_CHANGE_PCT", "5"))
PUMP_MIN_VOLUME_SPIKE = float(os.getenv("PUMP_MIN_VOLUME_SPIKE", "3"))
PUMP_TRACK_DAYS = 30

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

STATE_DIR = os.getenv("STATE_DIR", "state")
