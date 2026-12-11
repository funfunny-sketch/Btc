Bybit market-data fix for BTCUSDT Futures Lab

Files:
- app.py: replacement FastAPI backend. Reads public Bybit linear perpetual ticker and kline endpoints; no API key is required.
- patch_index.py: script to patch an existing index.html (source labels, TradingView symbol, Bybit live WebSocket, and REST ticker fallback).

Important:
1. Replace the repository's app.py with this app.py.
2. Run patch_index.py in a local copy of the repository folder containing index.html, OR make the same changes manually in GitHub.
3. Commit both files to the main branch. Render should redeploy automatically if auto-deploy is enabled.
4. Test:
   /api/health
   /api/ticker
   /api/klines?interval=1m&limit=50
5. No trading orders are sent. Public market-data endpoints need no API key. Availability may still vary by hosting region/network.

To run the patch script locally, place patch_index.py next to index.html and run:
  python patch_index.py
