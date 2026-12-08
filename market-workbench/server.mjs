import { symbolsResponse } from './lib/catalog.mjs';
import { createServer } from 'node:http';
import next from 'next';
import { historyResponse } from './lib/history.mjs';

const hostname = '127.0.0.1';
const port = Number(process.env.PORT ?? 3100);
const app = next({ dev: true, hostname, port });
await app.prepare();
const handle = app.getRequestHandler();
createServer(async (req, res) => {
  const url = new URL(req.url, `http://${hostname}:${port}`);
  const api = { '/api/candles': historyResponse, '/api/symbols': symbolsResponse }[url.pathname];
  if (!api || req.method !== 'GET') return handle(req, res);
  const response = await api(url);
  res.writeHead(response.status, Object.fromEntries(response.headers));
  res.end(await response.text());
}).listen(port, hostname, () => console.log(`Local: http://${hostname}:${port}`));
