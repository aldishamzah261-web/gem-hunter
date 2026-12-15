class BinanceFutures:
    def __init__(self, http):
        self.http = http

    def top_symbols(self, n):
        tickers = self.http.get("/fapi/v1/ticker/24hr")
        usdt = [t for t in tickers
                if t["symbol"].endswith("USDT") and "_" not in t["symbol"]]
        usdt.sort(key=lambda t: float(t["quoteVolume"]), reverse=True)
        return usdt[:n]

    def klines(self, symbol, interval, limit):
        rows = self.http.get("/fapi/v1/klines",
                             {"symbol": symbol, "interval": interval, "limit": limit})
        return [{"open": float(r[1]), "high": float(r[2]), "low": float(r[3]),
                 "close": float(r[4]), "volume": float(r[5]),
                 "quote_volume": float(r[7])} for r in rows]

    def open_interest_hist(self, symbol, period="1h", limit=6):
        rows = self.http.get("/futures/data/openInterestHist",
                             {"symbol": symbol, "period": period, "limit": limit})
        return [float(r["sumOpenInterestValue"]) for r in rows]

    def top_trader_ratio(self, symbol, period="1h", limit=6):
        rows = self.http.get("/futures/data/topLongShortPositionRatio",
                             {"symbol": symbol, "period": period, "limit": limit})
        return [float(r["longShortRatio"]) for r in rows]

    def crowd_ratio(self, symbol, period="1h", limit=6):
        rows = self.http.get("/futures/data/globalLongShortAccountRatio",
                             {"symbol": symbol, "period": period, "limit": limit})
        return [float(r["longShortRatio"]) for r in rows]

    def funding_rates(self):
        rows = self.http.get("/fapi/v1/premiumIndex")
        return {r["symbol"]: float(r["lastFundingRate"]) for r in rows
                if r.get("lastFundingRate") not in (None, "")}
