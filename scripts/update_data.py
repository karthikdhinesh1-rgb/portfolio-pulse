import json
import math
from datetime import datetime, timezone
import yfinance as yf

TICKERS = [
    {"ticker": "TMPV", "yf": "TMPV.NS", "exchange": "NSE", "name": "Tata Motors Passenger Vehicles", "category": "india_stock", "sector": "Auto (PV)", "currency": "₹"},
    {"ticker": "TMCV", "yf": "TMCV.NS", "exchange": "NSE", "name": "Tata Motors Commercial Vehicles", "category": "india_stock", "sector": "Auto (CV)", "currency": "₹"},
    {"ticker": "BAJFINANCE", "yf": "BAJFINANCE.NS", "exchange": "NSE", "name": "Bajaj Finance Ltd", "category": "india_stock", "sector": "NBFC / Financials", "currency": "₹"},
    {"ticker": "ITC", "yf": "ITC.NS", "exchange": "NSE", "name": "ITC Ltd", "category": "india_stock", "sector": "FMCG / Consumer", "currency": "₹"},
    {"ticker": "TITAN", "yf": "TITAN.NS", "exchange": "NSE", "name": "Titan Company Ltd", "category": "india_stock", "sector": "Consumer / Jewellery", "currency": "₹"},
    {"ticker": "TCS", "yf": "TCS.NS", "exchange": "NSE", "name": "Tata Consultancy Services Ltd", "category": "india_stock", "sector": "IT Services", "currency": "₹"},
    {"ticker": "INFY", "yf": "INFY.NS", "exchange": "NSE", "name": "Infosys Ltd", "category": "india_stock", "sector": "IT Services", "currency": "₹"},
    {"ticker": "WIPRO", "yf": "WIPRO.NS", "exchange": "NSE", "name": "Wipro Ltd", "category": "india_stock", "sector": "IT Services", "currency": "₹"},
    {"ticker": "CDSL", "yf": "CDSL.NS", "exchange": "NSE", "name": "Central Depository Services", "category": "india_stock", "sector": "Market Infrastructure", "currency": "₹"},
    {"ticker": "CAMS", "yf": "CAMS.NS", "exchange": "NSE", "name": "Computer Age Management Services", "category": "india_stock", "sector": "Financial Services", "currency": "₹"},
    {"ticker": "NATCOPHARM", "yf": "NATCOPHARM.NS", "exchange": "NSE", "name": "Natco Pharma Ltd", "category": "india_stock", "sector": "Pharmaceuticals", "currency": "₹"},
    {"ticker": "IDFCFIRSTB", "yf": "IDFCFIRSTB.NS", "exchange": "NSE", "name": "IDFC First Bank Ltd", "category": "india_stock", "sector": "Private Banking", "currency": "₹"},
    {"ticker": "SOUTHBANK", "yf": "SOUTHBANK.NS", "exchange": "NSE", "name": "South Indian Bank Ltd", "category": "india_stock", "sector": "Private Banking", "currency": "₹"},
    {"ticker": "TATASTEEL", "yf": "TATASTEEL.NS", "exchange": "NSE", "name": "Tata Steel Ltd", "category": "india_stock", "sector": "Metals & Mining", "currency": "₹"},
    {"ticker": "SUZLON", "yf": "SUZLON.NS", "exchange": "NSE", "name": "Suzlon Energy Ltd", "category": "india_stock", "sector": "Renewable Energy", "currency": "₹"},
    {"ticker": "BANKBEES", "yf": "BANKBEES.NS", "exchange": "NSE", "name": "Nippon India ETF Bank BeES", "category": "etf", "sector": "Banking ETF", "currency": "₹"},
    {"ticker": "NIFTYBEES", "yf": "NIFTYBEES.NS", "exchange": "NSE", "name": "Nippon India ETF Nifty 50 BeES", "category": "etf", "sector": "Broad Market ETF", "currency": "₹"},
    {"ticker": "ITBEES", "yf": "ITBEES.NS", "exchange": "NSE", "name": "Nippon India Nifty IT ETF", "category": "etf", "sector": "IT Sector ETF", "currency": "₹"},
    {"ticker": "GOLDBEES", "yf": "GOLDBEES.NS", "exchange": "NSE", "name": "Nippon India ETF Gold BeES", "category": "etf", "sector": "Gold Commodity ETF", "currency": "₹"},
    {"ticker": "NETFPHARMA", "yf": "PHARMABEES.NS", "exchange": "NSE", "name": "Nippon India Nifty Pharma ETF", "category": "etf", "sector": "Pharma ETF", "currency": "₹"},
    {"ticker": "METAL", "yf": "METAL.NS", "exchange": "NSE", "name": "Mirae Asset Nifty Metal ETF", "category": "etf", "sector": "Metals ETF", "currency": "₹"},
    {"ticker": "QQQ", "yf": "QQQ", "exchange": "NASDAQ", "name": "Invesco QQQ Trust", "category": "global", "sector": "US Tech ETF", "currency": "$"},
    {"ticker": "VOO", "yf": "VOO", "exchange": "NYSEARCA", "name": "Vanguard S&P 500 ETF", "category": "global", "sector": "US Broad Market ETF", "currency": "$"},
    {"ticker": "AIR", "yf": "AIR.PA", "exchange": "EPA", "name": "Airbus SE", "category": "global", "sector": "Aerospace & Defense", "currency": "€"},
    {"ticker": "NSE", "yf": "544937.BO", "exchange": "BSE:544937", "name": "National Stock Exchange of India", "category": "india_stock", "sector": "Market Infrastructure", "currency": "₹"},
    {"ticker": "JPL", "yf": "JPL.NS", "exchange": "NSE/BSE", "name": "Jio Platforms Ltd", "category": "india_stock", "sector": "Telecom & Digital", "currency": "₹"},
]

holdings = []
for item in TICKERS:
    try:
        t = yf.Ticker(item["yf"])
        hist = t.history(period="15d")
        if hist.empty or "Close" not in hist:
            print(f"Skipping {item['ticker']}: no data")
            continue

        # Drop any blank/NaN rows (fixes Indian ETF NaN errors)
        close_series = hist["Close"].dropna()
        if len(close_series) < 2:
            print(f"Skipping {item['ticker']}: insufficient valid closes")
            continue

        last_5 = close_series.tail(5)
        closes = [round(float(x), 2) for x in last_5.tolist()]
        dates = [d.strftime("%b %d") for d in last_5.index]
        price = closes[-1]
        prev_close = closes[-2]
        if any(math.isnan(v) or math.isinf(v) for v in closes) or prev_close == 0:
            print(f"Skipping {item['ticker']}: invalid numeric value")
            continue

        change_abs = round(price - prev_close, 2)
        change_pct = round(((price - prev_close) / prev_close) * 100, 2)

        headlines = []
        for n in (t.news or [])[:2]:
            content = n.get("content", {})
            title = content.get("title") or n.get("title")
            url = (content.get("canonicalUrl") or {}).get("url") or n.get("link")
            if title:
                headlines.append({"title": title, "url": url})

        holdings.append({
            "ticker": item["ticker"],
            "exchange": item["exchange"],
            "name": item["name"],
            "category": item["category"],
            "sector": item["sector"],
            "currency": item["currency"],
            "price": price,
            "changePct": change_pct,
            "changeAbs": change_abs,
            "history": closes,
            "dates": dates,
            "source": f"Yahoo Finance ({item['yf']})",
            "fundamentals": None,
            "shares": None,
            "headlines": headlines or [{"title": f"Latest close: {item['currency']}{price:.2f}", "url": None}],
        })
    except Exception as e:
        print(f"Error fetching {item['ticker']}: {e}")

payload = {
    "updatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
    "holdings": holdings,
}

with open("data.json", "w", encoding="utf-8") as f:
    json.dump(payload, f, indent=2, ensure_ascii=False, allow_nan=False)

print(f"Wrote valid data.json with {len(holdings)} holdings")
