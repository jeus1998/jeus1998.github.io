import { symbolsResponse } from './lib/catalog.mjs';
import { historyResponse } from './lib/history.mjs';

export default {
  fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/candles' && request.method === 'GET') return historyResponse(url);
    if (url.pathname === '/api/symbols' && request.method === 'GET') return symbolsResponse(url);
    return env.ASSETS.fetch(request);
  }
};
