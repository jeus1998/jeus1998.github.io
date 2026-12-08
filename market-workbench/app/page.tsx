'use client';

import { useEffect, useState } from 'react';
import { Activity, CandlestickChart, Clock3, Globe2, TrendingUp } from 'lucide-react';
import MarketChart from './market-chart';
import type { Interval } from '../lib/market';

const choices: [Interval, string][] = [['1m', '1분'], ['5m', '5분'], ['1h', '1시간']];
const zones = ['Asia/Seoul', 'UTC'] as const;
type Zone = typeof zones[number];

export default function Page() {
  const [interval, setInterval] = useState<Interval>('5m');
  const [zone, setZone] = useState<Zone>('Asia/Seoul');
  const [restored, setRestored] = useState(false);
  useEffect(() => {
    const saved = localStorage.getItem('market:interval');
    const timezone = localStorage.getItem('market:zone');
    if (saved === '1m' || saved === '5m' || saved === '1h') setInterval(saved);
    if (timezone === 'UTC' || timezone === 'Asia/Seoul') setZone(timezone);
    setRestored(true);
  }, []);
  return <>
    <header className="site-header">
      <div className="header-inner">
        <div className="brand"><span className="brand-mark"><Activity size={21}/></span> 마켓 워크벤치</div>
        <div className="header-caption"><Globe2 size={16}/> 개인용 시장 대시보드</div>
      </div>
    </header>
    <main className="workspace">
      <section className="page-heading">
        <div className="section-label"><TrendingUp size={15}/> 시장 모니터</div>
        <h1>코인 시세 비교</h1>
        <p>업비트와 바이낸스 현물에서 종목을 골라 차트를 나란히 확인합니다.</p>
      </section>
      <div className="toolbar">
        <div className="tool-group">
          <span className="tool-label"><CandlestickChart size={17}/> 봉 간격</span>
          <div className="segments" aria-label="봉 간격">
            {choices.map(([value, label]) => <button key={value} aria-pressed={interval === value}
              onClick={() => { setInterval(value); localStorage.setItem('market:interval', value); }}>{label}</button>)}
          </div>
        </div>
        <label className="timezone"><Clock3 size={16}/><span>시간대</span>
          <select aria-label="시간대" value={zone} onChange={event => {
            const next = event.target.value as Zone;
            setZone(next);
            localStorage.setItem('market:zone', next);
          }}><option value={zones[0]}>한국시간</option><option value={zones[1]}>UTC</option></select>
        </label>
      </div>
      <div className="chart-grid">
        {restored ? <>
          <MarketChart exchange="upbit" interval={interval} zone={zone}/>
          <MarketChart exchange="binance" interval={interval} zone={zone}/>
        </> : <div className="loading">차트 설정을 불러오는 중</div>}
      </div>
      <footer>시세 출처 업비트 · 바이낸스 <span>차트 KLineChart</span></footer>
    </main>
  </>;
}
