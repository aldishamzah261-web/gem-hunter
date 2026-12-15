import html
import requests


class Telegram:
    def __init__(self, token, chat_id, timeout=15):
        self.token = (token or "").strip()
        self.chat_id = str(chat_id or "").strip()
        self.timeout = timeout

    def send(self, text):
        if not self.token or not self.chat_id or not text:
            return False
        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        try:
            r = requests.post(
                url,
                json={
                    "chat_id": self.chat_id,
                    "text": text,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": True,
                },
                timeout=self.timeout,
            )
            r.raise_for_status()
            return True
        except Exception as e:
            print(f"[warn] telegram send failed: {e}")
            return False


def format_signal(sig, entry, sl, tps):
    arrow = "🟢 LONG" if sig.side == "LONG" else "🔴 SHORT"
    lines = [
        f"<b>{arrow} {html.escape(sig.symbol)}</b>  ({sig.score:.0f}/100)",
        f"الوحدات: {html.escape(', '.join(sig.module.split('+')))}",
    ]
    lines += [html.escape(r) for r in sig.reasons]
    lines.append(f"الدخول: {entry:g}")
    lines.append(f"وقف الخسارة: {sl:g}")
    lines.append("الأهداف: " + " / ".join(f"{t:g}" for t in tps))
    lines.append("⚠️ تنبيه فقط، وليس تنفيذ صفقات ولا نصيحة مالية.")
    return "\n".join(lines)


def format_pump_report(rows):
    if not rows:
        return None
    lines = ["<b>📊 تتبع الانفجارات (30 يومًا)</b>"]
    for r in sorted(rows, key=lambda r: r["max_pct"], reverse=True)[:15]:
        lines.append(
            f"{html.escape(r['symbol'])}: الآن {r['now_pct']:+.1f}% | "
            f"الأعلى {r['max_pct']:+.1f}% | عمر {r['age_days']:.1f} يوم"
        )
    return "\n".join(lines)
