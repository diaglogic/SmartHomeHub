import re
import html
from datetime import datetime
from email.utils import parsedate_to_datetime
import feedparser
import requests
import yfinance as yf

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "application/rss+xml, application/xml, application/json, "
        "text/xml;q=0.9, */*;q=0.8"
    ),
}

FEEDS = {
    "MarketWatch": [
        "https://feeds.marketwatch.com/marketwatch/topstories/",
        "https://feeds.marketwatch.com/marketwatch/bulletins",
        "https://news.google.com/rss/search?q=when:24h+site:marketwatch.com+(bitcoin+OR+gold+OR+silver+OR+futures+OR+commodities+OR+russell)&hl=en-US&gl=US&ceid=US:en",
    ],
    "Yahoo Finance": [
        "https://feeds.finance.yahoo.com/rss/2.0/headline?s=BTC-USD,GC=F,SI=F,RTY=F,ZR=F&region=US&lang=en-US",
        "https://feeds.finance.yahoo.com/rss/2.0/headline?s=IBIT,GLD,SLV,IWM&region=US&lang=en-US",
    ],
    "Financial Times": [
        "https://www.ft.com/markets?format=rss",
        "https://www.ft.com/commodities?format=rss",
        "https://www.ft.com/currencies?format=rss",
    ],
    "CME Group": [
        "https://www.cmegroup.com/rss/commentary-home-insights-analysis.rss",
        "https://www.cmegroup.com/rss/metals-video-commentary.rss",
        "https://www.cmegroup.com/rss/grains-video-commentary.rss",
        "https://www.cmegroup.com/rss/equities-video-commentary.rss",
    ],
}

# Maps Kaitlyn's TradingView contracts to Yahoo Finance continuous futures symbols
FUTURES_QUOTES = {
    "BTC1! / MBT1!": {"yf": "BTC=F", "name": "Bitcoin", "decimals": 0},
    "ZR1!": {"yf": "ZR=F", "name": "Rough Rice", "decimals": 2},
    "GC1! / MGC1!": {"yf": "GC=F", "name": "Gold", "decimals": 1},
    "RTY1! / M2K1!": {"yf": "RTY=F", "name": "Russell 2000", "decimals": 1},
    "SI1! / SIC1!": {"yf": "SI=F", "name": "Silver", "decimals": 2},
}

# Separate entries for Micro and Standard/Parent TradingView futures tickers
TICKER_RULES = {
    "MBT1!": {
        "label": "Micro Bitcoin (CME)",
        "patterns": [
            r"\bMBT1!\b",
            r"\bMBT\b",
            r"\bmicro bitcoin\b",
            r"\bbitcoin futures\b",
            r"\bbitcoin\b",
            r"\bBTC\b",
            r"\bcrypto\b",
        ],
    },
    "BTC1!": {
        "label": "Standard Bitcoin (CME)",
        "patterns": [
            r"\bBTC1!\b",
            r"\bBTC\b",
            r"\bbitcoin futures\b",
            r"\bbitcoin\b",
            r"\bcrypto\b",
        ],
    },
    "ZR1!": {
        "label": "Rough Rice (CBOT)",
        "patterns": [
            r"\bZR1!\b",
            r"\bZR\b",
            r"\brough rice\b",
            r"\brice futures\b",
            r"\brice\b",
            r"\bgrain futures\b",
        ],
    },
    "MGC1!": {
        "label": "Micro Gold (COMEX)",
        "patterns": [
            r"\bMGC1!\b",
            r"\bMGC\b",
            r"\bmicro gold\b",
            r"\bgold futures\b",
            r"\bgold\b",
            r"\bCOMEX\b",
        ],
    },
    "GC1!": {
        "label": "Standard Gold (COMEX)",
        "patterns": [
            r"\bGC1!\b",
            r"\bGC\b",
            r"\bgold futures\b",
            r"\bgold\b",
            r"\bCOMEX\b",
        ],
    },
    "M2K1!": {
        "label": "Micro Russell 2000 (CME)",
        "patterns": [
            r"\bM2K1!\b",
            r"\bM2K\b",
            r"\bmicro russell\b",
            r"\brussell 2000\b",
            r"\brussell\b",
            r"\bsmall[- ]cap\b",
        ],
    },
    "RTY1!": {
        "label": "E-mini Russell 2000 (CME)",
        "patterns": [
            r"\bRTY1!\b",
            r"\bRTY\b",
            r"\be-mini russell\b",
            r"\brussell 2000\b",
            r"\brussell\b",
            r"\bsmall[- ]cap\b",
        ],
    },
    "SIC1!": {
        "label": "100oz Micro Silver (COMEX)",
        "patterns": [
            r"\bSIC1!\b",
            r"\bSIC\b",
            r"\b100[- ]oz\b",
            r"\bsilver futures\b",
            r"\bsilver\b",
        ],
    },
    "SI1!": {
        "label": "Standard Silver (COMEX)",
        "patterns": [
            r"\bSI1!\b",
            r"\bSI\b",
            r"\b5000[- ]oz\b",
            r"\bsilver futures\b",
            r"\bsilver\b",
        ],
    },
}


def fetch_futures_data() -> dict:
    """Fetches current price, daily % change, and 15m intraday candles for each contract."""
    market_data = {}
    for label, meta in FUTURES_QUOTES.items():
        try:
            ticker = yf.Ticker(meta["yf"])
            daily = ticker.history(period="5d", interval="1d")
            intraday = ticker.history(period="2d", interval="15m")

            if daily.empty:
                continue

            last_price = float(daily["Close"].iloc[-1])
            prev_close = float(daily["Close"].iloc[-2]
                               ) if len(daily) >= 2 else last_price
            pct_change = ((last_price - prev_close) /
                          prev_close * 100) if prev_close else 0.0

            candles = intraday.tail(
                36) if not intraday.empty else daily.tail(10)

            market_data[label] = {
                "name": meta["name"],
                "price": last_price,
                "pct_change": pct_change,
                "decimals": meta["decimals"],
                "candles": candles,
            }
        except Exception:
            continue
    return market_data


def _clean_text(raw: str) -> str:
    if not raw:
        return ""
    no_tags = re.sub(r"<[^>]+>", " ", raw)
    return re.sub(r"\s+", " ", html.unescape(no_tags)).strip()


def _parse_timestamp(entry) -> datetime:
    for field in ("published", "updated"):
        val = entry.get(field)
        if val:
            try:
                dt = parsedate_to_datetime(val)
                return dt.replace(tzinfo=None)
            except Exception:
                pass
    return datetime.min


def match_tickers(text: str) -> list[str]:
    matches = []
    for symbol, rule in TICKER_RULES.items():
        if any(re.search(pat, text, flags=re.IGNORECASE) for pat in rule["patterns"]):
            matches.append(symbol)
    return matches


def fetch_fear_and_greed() -> dict | None:
    url = "https://production.dataviz.cnn.io/index/fearandgreed/graphdata"
    try:
        resp = requests.get(url, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        fg = resp.json().get("fear_and_greed", {})
        score = fg.get("score")
        rating = fg.get("rating", "").title()
        prev_close = fg.get("previous_close")
        if score is not None:
            return {
                "score": round(float(score), 1),
                "rating": rating,
                "delta": round(float(score) - float(prev_close), 1) if prev_close is not None else None,
            }
    except Exception:
        return None
    return None


def fetch_all_articles() -> tuple[list[dict], list[str]]:
    articles = []
    seen_links = set()
    seen_titles = set()
    errors = []

    for outlet, urls in FEEDS.items():
        for url in urls:
            try:
                resp = requests.get(url, headers=HEADERS, timeout=10)
                resp.raise_for_status()
                parsed = feedparser.parse(resp.content)
                for entry in parsed.entries:
                    link = entry.get("link", "").strip()
                    title = _clean_text(entry.get("title", ""))
                    if not title:
                        continue

                    title_key = title.lower()
                    if (link and link in seen_links) or title_key in seen_titles:
                        continue
                    if link:
                        seen_links.add(link)
                    seen_titles.add(title_key)

                    summary = _clean_text(
                        entry.get("summary", entry.get("description", ""))
                    )
                    if len(summary) > 260:
                        summary = summary[:257].rsplit(" ", 1)[0] + "..."

                    dt = _parse_timestamp(entry)
                    matched = match_tickers(f"{title} {summary}")

                    articles.append(
                        {
                            "outlet": outlet,
                            "title": title,
                            "summary": summary,
                            "link": link,
                            "published_dt": dt,
                            "published_str": (
                                dt.strftime("%b %d, %I:%M %p")
                                if dt != datetime.min
                                else "Recent"
                            ),
                            "tickers": matched,
                        }
                    )
            except Exception as exc:
                errors.append(f"{outlet}: {exc}")

    articles.sort(key=lambda x: x["published_dt"], reverse=True)
    return articles, errors
