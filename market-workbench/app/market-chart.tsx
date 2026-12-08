'use client';

import { useEffect, useRef, useState } from 'react';
import { Activity, ChartNoAxesCombined, Minus, RotateCcw, Trash2 } from 'lucide-react';
import { dispose, init, type Chart, type KLineData } from 'klinecharts';
import { openMarket, readCandle, type Exchange, type Interval, type MarketSymbol } from '../lib/market';

import SymbolPicker from './symbol-picker';

type Status = 'loading' | 'live' | 'reconnecting' | 'error';
type Point = { timestamp?: number; dataIndex?: number; value?: number };
const providers = {
  upbit: { name: '업비트', defaultSymbol: { code: 'KRW-BTC', base: 'BTC', quote: 'KRW' }, mark: 'U' },
  binance: { name: '바이낸스', defaultSymbol: { code: 'BTCUSDT', base: 'BTC', quote: 'USDT', decimals: 2 }, mark: 'B' },
};
const labels: Record<Status, string> = { loading: '연결 중', live: '실시간', reconnecting: '재연결 중', error: '수신 지연' };

export default function MarketChart({ exchange, interval, zone }: { exchange: Exchange; interval: Interval; zone: string }) {
  const provider = providers[exchange];
  const [symbol, setSymbol] = useState<MarketSymbol>(provider.defaultSymbol);
  const symbolKey = `market:symbol:${exchange}`;
  useEffect(() => {
    try {
      const saved = JSON.parse(localStorage.getItem(symbolKey) ?? 'null');
      if (saved?.code && saved?.base && saved?.quote) setSymbol(saved);
    } catch {}
  }, [symbolKey]);
  function selectSymbol(next: MarketSymbol) {
    setSymbol(next);
    localStorage.setItem(symbolKey, JSON.stringify(next));
  }
  const container = useRef<HTMLDivElement>(null);
  const chart = useRef<Chart | null>(null);
  const [status, setStatus] = useState<Status>('loading');
  const [price, setPrice] = useState<number | null>(null);
  const [last, setLast] = useState<number | null>(null);
  const [indicator, setIndicator] = useState(false);
  const [drawing, setDrawing] = useState(false);
  const [count, setCount] = useState(0);
  const [attempt, setAttempt] = useState(0);
  const drawingKey = `market:lines:${exchange}:${interval}${symbol.code === provider.defaultSymbol.code ? '' : ':' + symbol.code}`;
  const indicatorKey = `market:ma:${exchange}`;

  useEffect(() => {
    const element = container.current;
    if (!element) return;
    const current = init(element, { styles: {
      grid: { horizontal: { color: '#202c3d' }, vertical: { color: '#202c3d' } },
      candle: { bar: { upColor: '#39d5ac', downColor: '#fb718b', noChangeColor: '#8693a8',
        upBorderColor: '#39d5ac', downBorderColor: '#fb718b', upWickColor: '#39d5ac', downWickColor: '#fb718b' } },
      xAxis: { axisLine: { color: '#28364b' }, tickText: { color: '#a1afc4' } },
      yAxis: { axisLine: { color: '#28364b' }, tickText: { color: '#a1afc4' } },
    } });
    if (!current) return;
    chart.current = current;
    current.createIndicator('VOL', false, { height: 67 });
    const observer = new ResizeObserver(() => current.resize());
    observer.observe(element);
    const enabled = localStorage.getItem(indicatorKey) === 'on';
    if (enabled) current.createIndicator({ name: 'MA', calcParams: [20] }, false, { id: 'candle_pane' });
    setIndicator(enabled);
    return () => { observer.disconnect(); dispose(element); chart.current = null; };
  }, [indicatorKey]);

  useEffect(() => { chart.current?.setTimezone(zone); }, [zone]);

  useEffect(() => {
    const current = chart.current;
    if (!current) return;
    let active = true;
    function setPrecision(close: number) {
      const digits = symbol.decimals ?? (symbol.quote === 'KRW' ? close >= 100 ? 0 : close >= 1 ? 2 : close >= 0.01 ? 4 : 8 : 8);
      current!.setPriceVolumePrecision(Math.min(12, digits), 4);
    }
    let socket: WebSocket | undefined;
    let reconnect: ReturnType<typeof setTimeout> | undefined;
    let controller: AbortController | undefined;
    let generation = 0;
    let delay = 1000;
    let observedAt = 0;
    let lastEventAt = 0;
    let connectedAt = 0;
    let readingHistory = false;
    let precisionSet = false;
    let historyReady = false;
    let buffered = new Map<number, { bar: KLineData; time: number }>();

    setStatus('loading');
    setPrice(null);
    setLast(null);
    setDrawing(false);
    current.removeOverlay();
    current.applyNewData([]);
    let stored: Point[][] = [];
    try { stored = JSON.parse(localStorage.getItem(drawingKey) ?? '[]'); } catch {}
    if (!Array.isArray(stored)) stored = [];
    for (const points of stored) {
      if (Array.isArray(points) && points.length === 2) current.createOverlay({ name: 'segment', points, lock: true, onRightClick: () => true });
    }
    setCount(stored.length);

    async function reloadHistory(token: number) {
      controller?.abort();
      const request = new AbortController();
      controller = request;
      readingHistory = true;
      try {
        const response = await fetch(`/api/candles?exchange=${exchange}&interval=${interval}&symbol=${encodeURIComponent(symbol.code)}`, { signal: request.signal });
        if (!response.ok) throw new Error('시세 기록 오류');
        const rows = await response.json() as KLineData[];
        if (!active || token !== generation || request.signal.aborted) return;
        const merged = new Map(rows.map(bar => [bar.timestamp, bar]));
        for (const { bar } of buffered.values()) {
          const snapshot = merged.get(bar.timestamp);
          if (!snapshot || (bar.volume ?? 0) >= (snapshot.volume ?? 0)) merged.set(bar.timestamp, bar);
        }
        const bars = [...merged.values()].sort((a, b) => a.timestamp - b.timestamp);
        if (!precisionSet && bars.length) { setPrecision(bars.at(-1)!.close); precisionSet = true; }
        current!.applyNewData(bars);
        setPrice(bars.at(-1)?.close ?? null);
        historyReady = true;
        if (lastEventAt) {
          setStatus('live');
          setLast(Math.max(...[...buffered.values()].map(item => item.time)));
        }
        buffered.clear();
      } catch {
        if (active && token === generation && !request.signal.aborted) setStatus('error');
      } finally {
        if (controller === request) readingHistory = false;
      }
    }

    function connect() {
      const token = ++generation;
      buffered = new Map();
      historyReady = false;
      observedAt = 0;
      lastEventAt = 0;
      const ws = openMarket(exchange, interval, symbol.code);
      socket = ws;
      connectedAt = Date.now();
      void reloadHistory(token);
      ws.onmessage = async ({ data }) => {
        try {
          const payload = await readCandle(exchange, data);
          if (!payload || !active || token !== generation) return;
          const previous = buffered.get(payload.bar.timestamp);
          if (previous && previous.time > payload.time) return;
          lastEventAt = Date.now();
          delay = 1000;
          if (!historyReady) {
            buffered.set(payload.bar.timestamp, payload);
            if (buffered.size > 220) buffered.delete(buffered.keys().next().value!);
            return;
          }
          const latest = current!.getDataList().at(-1);
          if (latest && payload.bar.timestamp < latest.timestamp) return;
          setStatus('live');
          setLast(payload.time);
          if (payload.time < observedAt || (latest && payload.bar.timestamp === latest.timestamp &&
            (payload.bar.volume ?? 0) < (latest.volume ?? 0))) return;
          observedAt = payload.time;
          current!.updateData(payload.bar);
          setPrice(payload.bar.close);
        } catch {
          if (active && token === generation) ws.close();
        }
      };
      ws.onerror = () => ws.close();
      ws.onclose = () => {
        if (!active || token !== generation) return;
        setStatus('reconnecting');
        reconnect = setTimeout(connect, delay);
        delay = Math.min(delay * 2, 12000);
      };
    }

    connect();
    const check = window.setInterval(() => {
      if (socket && socket.readyState < WebSocket.CLOSING && Date.now() - (lastEventAt || connectedAt) > 30000) socket.close();
      if (!historyReady && !readingHistory && socket?.readyState === WebSocket.OPEN) void reloadHistory(generation);
    }, 10000);
    return () => {
      active = false;
      clearTimeout(reconnect);
      clearInterval(check);
      controller?.abort();
      socket?.close();
    };
  }, [exchange, interval, drawingKey, attempt, symbol.code, symbol.decimals, symbol.quote]);

  function toggleIndicator() {
    const current = chart.current;
    if (!current) return;
    if (indicator) current.removeIndicator('candle_pane', 'MA');
    else current.createIndicator({ name: 'MA', calcParams: [20] }, false, { id: 'candle_pane' });
    localStorage.setItem(indicatorKey, indicator ? 'off' : 'on');
    setIndicator(!indicator);
  }

  function addLine() {
    if (drawing || price === null) return;
    const id = chart.current?.createOverlay({ name: 'segment', lock: true, onRightClick: () => true, onDrawEnd: ({ overlay }) => {
      let stored: Point[][] = [];
      try { stored = JSON.parse(localStorage.getItem(drawingKey) ?? '[]'); } catch {}
      if (!Array.isArray(stored)) stored = [];
      stored.push(overlay.points.map(({ timestamp, value }) => ({ timestamp, value })));
      localStorage.setItem(drawingKey, JSON.stringify(stored));
      setCount(stored.length);
      setDrawing(false);
      return false;
    } });
    if (id) setDrawing(true);
  }

  function clearLines() {
    chart.current?.removeOverlay();
    localStorage.removeItem(drawingKey);
    setCount(0);
    setDrawing(false);
  }

  return <section className="market-card" aria-label={provider.name + ' 차트'}>
    <div className="market-header">
      <span className={`exchange-mark ${exchange}`}>{provider.mark}</span>
      <div className="market-title"><SymbolPicker exchange={exchange} value={symbol} onChange={selectSymbol}/><span>{provider.name} · 현물</span></div>
      <div className={`status ${status}`}><span/>{labels[status]}</div>
    </div>
    <div className="quote">
      <strong>{price === null ? '—' : price.toLocaleString('ko-KR', { minimumFractionDigits: Math.min(12, symbol.decimals ?? 0), maximumFractionDigits: Math.min(12, symbol.decimals ?? 8) })}</strong>
      <span>{symbol.quote}</span>
    </div>
    <div className="chart-tools">
      <button aria-pressed={indicator} onClick={toggleIndicator}><ChartNoAxesCombined size={15}/> MA 20</button>
      <button aria-pressed={drawing} onClick={addLine} disabled={price === null}><Minus size={16}/> 추세선</button>
      <button title="추세선 지우기" aria-label="추세선 지우기" onClick={clearLines} disabled={!drawing && !count}><Trash2 size={15}/></button>
      <button className="retry" title="시세 다시 연결" aria-label={provider.name + ' 시세 다시 연결'} onClick={() => setAttempt(attempt + 1)}><RotateCcw size={15}/></button>
    </div>
    <div className="plot-wrap">
      <div className="plot" ref={container}/>
      {price === null && <div className="plot-message">{status === 'error' ? '시세 요청 실패. 다시 연결해 주세요.' : '과거 시세를 불러오는 중'}</div>}
    </div>
    <div className="chart-footer"><span><Activity size={14}/> {drawing ? '차트 위 두 지점을 선택하세요' : `추세선 ${count}개`}</span>
      <span>{last ? new Intl.DateTimeFormat('ko-KR', { timeZone: zone, hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }).format(last) : '—'}</span>
    </div>
  </section>;
}
