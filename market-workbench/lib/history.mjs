import { isExchange } from './catalog.mjs';

const periods = { '1m': 1, '5m': 5, '1h': 60 };
const cache = new Map();
const pending = new Map();

export async function historyResponse(url) {
  const exchange = url.searchParams.get('exchange');
  const interval = url.searchParams.get('interval');
  const symbol = url.searchParams.get('symbol') ?? (exchange === 'upbit' ? 'KRW-BTC' : 'BTCUSDT');
  const symbolPattern = exchange === 'upbit' ? /^[A-Z0-9]{2,12}-[A-Z0-9]{1,24}$/ : /^[A-Z0-9]{2,32}$/;
  if (!isExchange(exchange) || !Object.hasOwn(periods, interval) || !symbolPattern.test(symbol)) {
    return Response.json({ error: '지원하지 않는 시장 또는 봉입니다.' }, { status: 400 });
  }
  const key = exchange + ':' + symbol + ':' + interval;
  const cached = cache.get(key);
  if (cached && Date.now() - cached.time < 2500) return Response.json(cached.data);
  try {
    if (!pending.has(key)) {
      const request = loadHistory(exchange, interval, symbol).finally(() => pending.delete(key));
      pending.set(key, request);
    }
    const data = await pending.get(key);
    if (cache.size >= 120) cache.delete(cache.keys().next().value);
    cache.set(key, { time: Date.now(), data });
    return Response.json(data, { headers: { 'cache-control': 'no-store' } });
  } catch {
    return Response.json({ error: '거래소의 과거 시세를 불러오지 못했습니다.' }, { status: 502 });
  }
}

async function loadHistory(exchange, interval, symbol) {
  const upbit = exchange === 'upbit';
  const endpoint = upbit
    ? `https://api.upbit.com/v1/candles/minutes/${periods[interval]}?market=${symbol}&count=200`
    : `https://api.binance.com/api/v3/klines?symbol=${symbol}&interval=${interval}&limit=200`;
  const response = await fetch(endpoint, { signal: AbortSignal.timeout(8000) });
  if (!response.ok) throw new Error('Exchange HTTP ' + response.status);
  const rows = await response.json();
  return rows.map(row => upbit ? {
    timestamp: Date.parse(row.candle_date_time_utc + 'Z'),
    open: row.opening_price, high: row.high_price, low: row.low_price,
    close: row.trade_price, volume: row.candle_acc_trade_volume
  } : {
    timestamp: row[0], open: +row[1], high: +row[2], low: +row[3],
    close: +row[4], volume: +row[5]
  }).sort((a, b) => a.timestamp - b.timestamp);
}
