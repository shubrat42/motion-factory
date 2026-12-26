// Tiny Chrome DevTools driver for checks (stills, console errors, FPS).
// Usage: node checks/cdp.mjs <url> <out.png> [width] [height] [waitMs] [evalExpr]
// Needs Chrome running with --remote-debugging-port=9333 (see checks/run.sh).

const [url, out, w = '1440', h = '900', waitMs = '1500', expr = ''] = process.argv.slice(2);
const fs = await import('node:fs');

const list = await (await fetch('http://127.0.0.1:9333/json/list')).json();
const page = list.find((t) => t.type === 'page');
if (!page) throw new Error('no page target');

const ws = new WebSocket(page.webSocketDebuggerUrl);
let id = 0;
const pending = new Map();
const events = [];
ws.onmessage = (ev) => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) {
    const { resolve, reject } = pending.get(m.id);
    pending.delete(m.id);
    if (m.error) reject(new Error(JSON.stringify(m.error)));
    else resolve(m.result);
  } else if (m.method) {
    events.push(m);
  }
};
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
const send = (method, params = {}) =>
  new Promise((resolve, reject) => {
    const i = ++id;
    pending.set(i, { resolve, reject });
    ws.send(JSON.stringify({ id: i, method, params }));
  });

await send('Network.enable');
await send('Network.setCacheDisabled', { cacheDisabled: true });
await send('Page.enable');
await send('Runtime.enable');
await send('Log.enable');
await send('Emulation.setDeviceMetricsOverride', {
  width: +w, height: +h, deviceScaleFactor: 1, mobile: +w < 500,
});

await send('Page.navigate', { url });
await new Promise((r) => setTimeout(r, +waitMs));

if (expr) {
  const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
  console.log('EVAL:', JSON.stringify(r.result?.value ?? r.result?.description ?? r.exceptionDetails));
}

const shot = await send('Page.captureScreenshot', { format: 'png' });
fs.writeFileSync(out, Buffer.from(shot.data, 'base64'));
console.log('saved', out);

const logs = events
  .filter((e) => e.method === 'Runtime.consoleAPICalled' || e.method === 'Runtime.exceptionThrown' || e.method === 'Log.entryAdded')
  .map((e) => {
    if (e.method === 'Runtime.exceptionThrown') return 'EXCEPTION: ' + (e.params.exceptionDetails.exception?.description || e.params.exceptionDetails.text);
    if (e.method === 'Log.entryAdded') return `LOG ${e.params.entry.level}: ${e.params.entry.text}`;
    return `CONSOLE ${e.params.type}: ` + e.params.args.map((a) => a.value ?? a.description ?? '').join(' ');
  });
console.log(logs.length ? logs.join('\n') : 'console: clean');
ws.close();
process.exit(0);
