import os
from pathlib import Path
from typing import Optional
import httpx
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()
app = FastAPI(title="Bitcoin Futures Lab", version="0.1.0")
BASE = Path(__file__).parent
STATIC_DIR = BASE / "static"
if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

BINANCE = "https://fapi.binance.com"
COINGLASS = "https://open-api-v4.coinglass.com"

@app.get("/")
def home():
    return FileResponse(BASE / "index.html")

@app.get("/api/health")
def health():
    return {"ok": True, "symbol": "BTCUSDT", "mode": "research-only", "orders_enabled": False}

@app.get("/api/klines")
async def klines(
    interval: str = Query("1m", pattern="^(1m|3m|5m|15m|30m|1h|4h)$"),
    limit: int = Query(1000, ge=50, le=1500),
    startTime: Optional[int] = None,
    endTime: Optional[int] = None,
):
    params = {"symbol": "BTCUSDT", "interval": interval, "limit": limit}
    if startTime is not None: params["startTime"] = startTime
    if endTime is not None: params["endTime"] = endTime
    async with httpx.AsyncClient(timeout=15) as client:
        try:
            r = await client.get(f"{BINANCE}/fapi/v1/klines", params=params)
            r.raise_for_status()
            raw = r.json()
        except Exception as e:
            raise HTTPException(502, f"Binance market data unavailable: {e}")
    return [{
        "time": int(x[0] // 1000), "open": float(x[1]), "high": float(x[2]),
        "low": float(x[3]), "close": float(x[4]), "volume": float(x[5]),
        "closeTime": int(x[6]), "quoteVolume": float(x[7]), "trades": int(x[8])
    } for x in raw]

@app.get("/api/ticker")
async def ticker():
    async with httpx.AsyncClient(timeout=10) as client:
        try:
            r = await client.get(f"{BINANCE}/fapi/v1/ticker/price", params={"symbol":"BTCUSDT"})
            r.raise_for_status()
            return r.json()
        except Exception as e:
            raise HTTPException(502, f"Binance ticker unavailable: {e}")

@app.get("/api/coinglass/open-interest")
async def coinglass_open_interest():
    key = os.getenv("COINGLASS_API_KEY", "").strip()
    if not key:
        raise HTTPException(424, "CoinGlass API key not configured. Add COINGLASS_API_KEY to server .env.")
    headers = {"accept": "application/json", "CG-API-KEY": key}
    params = {"exchange": "Binance", "symbol": "BTCUSDT", "interval": "1h"}
    async with httpx.AsyncClient(timeout=15) as client:
        try:
            r = await client.get(f"{COINGLASS}/api/futures/open-interest", headers=headers, params=params)
            if r.status_code >= 400:
                raise HTTPException(r.status_code, f"CoinGlass returned HTTP {r.status_code}: check API plan and endpoint docs.")
            return r.json()
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(502, f"CoinGlass request failed: {e}")
