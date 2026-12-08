const catalog = new Map();
const pending = new Map();

export function isExchange(value) {
  return value === 'upbit' || value === 'binance';
}

export async function symbolsResponse(url) {
  const exchange = url.searchParams.get('exchange');
  if (!isExchange(exchange)) return Response.json({ error: '지원하지 않는 거래소입니다.' }, { status: 400 });
  try {
    const symbols = await getSymbols(exchange);
    return Response.json(symbols, { headers: { 'cache-control': 'public, max-age=120' } });
  } catch {
    return Response.json({ error: '종목 목록을 불러오지 못했습니다.' }, { status: 502 });
  }
}

function decimals(tick) {
  return Math.max(0, (String(tick).split('.')[1] ?? '').replace(/0+$/, '').length);
}

async function loadSymbols(exchange) {
  const upbit = exchange === 'upbit';
  const url = upbit ? 'https://api.upbit.com/v1/market/all' : 'https://api.binance.com/api/v3/exchangeInfo?permissions=SPOT&symbolStatus=TRADING';
  const response = await fetch(url, { signal: AbortSignal.timeout(10000) });
  if (!response.ok) throw Error('Exchange HTTP ' + response.status);
  const data = await response.json();
  const symbols = upbit ? data.map(row => {
    const [quote, base] = row.market.split('-');
    return { code: row.market, base, quote, name: row.korean_name, english: row.english_name };
  }) : data.symbols.filter(row => row.status === 'TRADING' && row.isSpotTradingAllowed).map(row => ({
    code: row.symbol, base: row.baseAsset, quote: row.quoteAsset,
    decimals: decimals(row.filters.find(filter => filter.filterType === 'PRICE_FILTER')?.tickSize ?? '0.00000001'),
  }));
  return symbols.sort((a, b) => a.base.localeCompare(b.base) || a.quote.localeCompare(b.quote));
}

async function getSymbols(exchange) {
  const cached = catalog.get(exchange);
  if (cached && Date.now() - cached.time < 300000) return cached.symbols;
  if (!pending.has(exchange)) {
    const request = loadSymbols(exchange).then(symbols => {
      catalog.set(exchange, { time: Date.now(), symbols });
      return symbols;
    }).finally(() => pending.delete(exchange));
    pending.set(exchange, request);
  }
  return pending.get(exchange);
}
