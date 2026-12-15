from gem_hunter.http_client import HttpClient, GeoBlocked
from gem_hunter.indicators import atr, pct_change, levels
from gem_hunter.engine import combine
from gem_hunter.models import Signal


class DummyResp:
    def __init__(self, status_code, payload=None, headers=None):
        self.status_code = status_code
        self._payload = payload or {}
        self.headers = headers or {}

    def json(self):
        return self._payload


class DummySession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def get(self, url, params=None, timeout=15):
        self.calls.append((url, params))
        item = self.responses.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def test_http_client_failover_on_451():
    s = DummySession([
        DummyResp(451),
        DummyResp(200, {"ok": True}),
    ])
    client = HttpClient(["https://host1.example", "https://host2.example"], session=s, sleep=lambda _: None)
    assert client.get("/ping") == {"ok": True}
    assert len(s.calls) == 2


def test_http_client_all_451_raises_geo_blocked():
    s = DummySession([DummyResp(451), DummyResp(451)])
    client = HttpClient(["https://host1.example", "https://host2.example"], session=s, sleep=lambda _: None)
    try:
        client.get("/ping")
        assert False, "expected GeoBlocked"
    except GeoBlocked:
        assert True


def test_atr_levels_and_combine():
    highs = [10 + i for i in range(20)]
    lows = [9 + i for i in range(20)]
    closes = [9.5 + i for i in range(20)]
    val = atr(highs, lows, closes, period=14)
    assert val is not None and val > 0
    assert pct_change(100, 110) == 10.0

    sl, tps = levels(100.0, 2.0, "SHORT", 1.5, (1.5, 3.0))
    assert sl == 103.0
    assert tps == [97.0, 94.0]

    merged = combine([
        Signal("ETHUSDT", "LONG", "OI", 82.0, ["r1"]),
        Signal("ETHUSDT", "LONG", "PUMP", 86.0, ["r2"]),
    ])
    assert len(merged) == 1
    assert merged[0].score == 91.0
