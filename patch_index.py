from pathlib import Path
import re

p = Path("index.html")
html = p.read_text(encoding="utf-8")

html = html.replace("سوق Binance Futures", "سوق Bybit Futures")
html = html.replace("بانتظار بيانات Binance", "بانتظار بيانات Bybit")
html = html.replace("مصدر الشموع المستخدمة في الحساب والاختبار هو Binance Futures", "مصدر الشموع المستخدمة في الحساب والاختبار هو Bybit Linear Futures")
html = html.replace("السعر حي، والشموع تُحدّث دورياً", "السعر من Bybit، والشموع تُحدّث دورياً")
html = html.replace("BINANCE:BTCUSDT.P", "BYBIT:BTCUSDT.P")
html = html.replace('<option value="1500">1500</option>', '')

# Use Bybit's public linear perpetual WebSocket ticker for live price.
new_ws = r"""function connectWS(){
  try {
    ws = new WebSocket('wss://stream.bybit.com/v5/public/linear');
    ws.onopen = () => {
      $('wsstate').textContent = 'السعر الحي متصل · Bybit';
      ws.send(JSON.stringify({ op: 'subscribe', args: ['tickers.BTCUSDT'] }));
    };
    ws.onmessage = e => {
      const msg = JSON.parse(e.data);
      const d = msg && msg.data;
      if (d && d.lastPrice) setPrice(d.lastPrice);
    };
    ws.onerror = () => { $('wsstate').textContent = 'مشكلة اتصال Bybit؛ استخدام تحديث REST'; };
    ws.onclose = () => {
      $('wsstate').textContent = 'انقطع اتصال Bybit؛ إعادة المحاولة';
      setTimeout(connectWS, 3000);
    };
  } catch(e) {
    $('wsstate').textContent = 'تحديث السعر عبر REST';
  }
}
"""
html, count = re.subn(r'function connectWS\(\)\{.*?\n(?=function calcSize)', new_ws, html, count=1, flags=re.S)
if count != 1:
    raise SystemExit("Could not safely find connectWS() in index.html; no file changed.")

# Fallback polling keeps the price updating if WebSocket is blocked.
html = html.replace(
    "refreshCandles();connectWS();initTV();setInterval(refreshCandles,15000);",
    """async function refreshTicker(){
  try {
    const r = await fetch('/api/ticker');
    if (!r.ok) throw new Error(await r.text());
    const d = await r.json();
    if (d.price) setPrice(d.price);
  } catch(e) {
    $('wsstate').textContent = 'تعذر تحديث السعر؛ تحقق من اتصال الخادم';
  }
}
refreshCandles();connectWS();refreshTicker();initTV();
setInterval(refreshCandles,15000);setInterval(refreshTicker,5000);"""
)
p.write_text(html, encoding="utf-8")
print("Patched index.html for Bybit. Review and commit the file.")
