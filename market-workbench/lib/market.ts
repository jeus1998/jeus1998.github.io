import type { KLineData } from 'klinecharts';

export type Interval = '1m' | '5m' | '1h';
export type Exchange = 'upbit' | 'binance';

export type MarketSymbol = { code: string; base: string; quote: string; name?: string; english?: string; decimals?: number };

const upbitIntervals = { '1m': '1m', '5m': '5m', '1h': '60m' };

export function openMarket(exchange: Exchange, interval: Interval, symbol: string) {
  if (exchange === 'binance') {
    return new WebSocket(`wss://stream.binance.com:443/ws/${symbol.toLowerCase()}@kline_${interval}`);
  }
  const socket = new WebSocket('wss://api.upbit.com/websocket/v1');
  socket.addEventListener('open', () => socket.send(JSON.stringify([
    { ticket: crypto.randomUUID() },
    { type: `candle.${upbitIntervals[interval]}`, codes: [symbol] },
  ])));
  return socket;
}

export async function readCandle(exchange: Exchange, raw: string | Blob) {
  const row = JSON.parse(typeof raw === 'string' ? raw : await raw.text());
  if (row.error) throw new Error('거래소 구독 오류');
  let bar: KLineData;
  let time: number;
  if (exchange === 'binance' && row.k) {
    const k = row.k;
    bar = { timestamp: k.t, open: +k.o, high: +k.h, low: +k.l, close: +k.c, volume: +k.v };
    time = row.E;
  } else if (exchange === 'upbit' && row.candle_date_time_utc) {
    bar = {
      timestamp: Date.parse(row.candle_date_time_utc + 'Z'),
      open: row.opening_price, high: row.high_price, low: row.low_price,
      close: row.trade_price, volume: row.candle_acc_trade_volume,
    };
    time = row.timestamp;
  } else return null;
  if (![time, bar.timestamp, bar.open, bar.high, bar.low, bar.close, bar.volume].every(Number.isFinite)) return null;
  return { bar, time };
}
