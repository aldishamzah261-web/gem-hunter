from .models import Signal


def combine(signals):
    by_key = {}
    for s in signals:
        key = (s.symbol, s.side)
        if key not in by_key:
            by_key[key] = Signal(
                symbol=s.symbol,
                side=s.side,
                module=s.module,
                score=float(s.score),
                reasons=list(s.reasons),
            )
        else:
            cur = by_key[key]
            modules = cur.module.split("+")
            if s.module not in modules:
                modules.append(s.module)
                cur.module = "+".join(modules)
                cur.score = min(99.0, max(cur.score, float(s.score)) + 5.0)
            else:
                cur.score = max(cur.score, float(s.score))
            cur.reasons.extend(s.reasons)
    return sorted(by_key.values(), key=lambda x: x.score, reverse=True)
