'use client';

import { useEffect, useRef, useState } from 'react';
import { ChevronDown, Search, X } from 'lucide-react';
import type { Exchange, MarketSymbol } from '../lib/market';

const requests = new Map<Exchange, Promise<MarketSymbol[]>>();

function loadSymbols(exchange: Exchange) {
  let request = requests.get(exchange);
  if (!request) {
    request = fetch(`/api/symbols?exchange=${exchange}`).then(response => {
      if (!response.ok) throw Error('Symbol list unavailable');
      return response.json() as Promise<MarketSymbol[]>;
    }).catch(error => { requests.delete(exchange); throw error; });
    requests.set(exchange, request);
  }
  return request;
}

export default function SymbolPicker({ exchange, value, onChange }: {
  exchange: Exchange;
  value: MarketSymbol;
  onChange: (value: MarketSymbol) => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const [symbols, setSymbols] = useState<MarketSymbol[]>([]);
  const [query, setQuery] = useState('');
  const [quote, setQuote] = useState('');
  const [state, setState] = useState<'loading' | 'ready' | 'error'>('loading');
  const [limit, setLimit] = useState(80);
  const term = query.toUpperCase().trim().replace(/[\s/\-]/g, '');
  const quotes = [...new Set(symbols.map(symbol => symbol.quote))].sort();
  const matches = symbols.filter(symbol => (!quote || quote === symbol.quote) && (
    [symbol.code, symbol.base, symbol.name ?? '', symbol.english ?? '']
      .some(text => text.toUpperCase().replace(/[\s/\-]/g, '').includes(term))
    || (symbol.base + symbol.quote).includes(term)
  ));
  if (term) matches.sort((a, b) => Number(b.base === term) - Number(a.base === term) ||
    Number((b.base + b.quote) === term) - Number((a.base + a.quote) === term));

  useEffect(() => { setLimit(80); }, [query, quote]);

  function open() {
    setQuery('');
    setQuote('');
    if (!dialog.current?.open) dialog.current?.showModal();
    input.current?.focus();
    if (state === 'ready') return;
    setState('loading');
    void loadSymbols(exchange).then(data => { setSymbols(data); setState('ready'); }, () => setState('error'));
  }

  function choose(symbol: MarketSymbol) {
    onChange(symbol);
    dialog.current?.close();
  }

  return <>
    <button type="button" className="symbol-trigger" onClick={open} aria-label={`${exchange === 'upbit' ? '업비트' : '바이낸스'} 종목 검색`}>
      {value.base}/{value.quote} <ChevronDown size={15}/>
    </button>
    <dialog ref={dialog} className="symbol-dialog" aria-label="현물 종목 검색">
      <header><h2>현물 종목 검색</h2><button type="button" aria-label="종목 검색 닫기" onClick={() => dialog.current?.close()}><X size={19}/></button></header>
      <form className="symbol-filters" onSubmit={event => { event.preventDefault(); if (term && matches[0]) choose(matches[0]); }}>
        <label className="symbol-input"><Search size={17}/><input ref={input} type="search" placeholder="심볼 또는 코인 이름" aria-label="심볼 또는 코인 이름" value={query} onChange={event => setQuery(event.target.value)}/></label>
        <select aria-label="기준 통화" value={quote} onChange={event => setQuote(event.target.value)}>
          <option value="">전체 통화</option>
          {quotes.map(asset => <option key={asset}>{asset}</option>)}
        </select>
      </form>
      {state === 'loading' ? <p className="symbol-info">거래소의 종목 목록을 불러오는 중</p>
        : state === 'error' ? <p className="symbol-info">목록을 불러오지 못했습니다. <button type="button" onClick={open}>다시 시도</button></p>
        : <>
          <p className="symbol-info">{matches.length.toLocaleString('ko-KR')}개 거래쌍</p>
          <ul className="symbol-results">
            {matches.slice(0, limit).map(symbol => <li key={symbol.code}><button type="button" onClick={() => choose(symbol)} aria-current={value.code === symbol.code ? 'true' : undefined}>
              <strong>{symbol.base}/{symbol.quote}</strong><span>{symbol.name ?? symbol.code}</span>
            </button></li>)}
            {matches.length > limit && <li><button type="button" onClick={() => setLimit(limit + 80)}>더 보기</button></li>}
          </ul>
        </>}
    </dialog>
  </>;
}
