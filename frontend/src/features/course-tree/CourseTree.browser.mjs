// Run against the real Catalog API and Vite app: S04_URL=http://127.0.0.1:5175/workspace/tree node CourseTree.browser.mjs
import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { spawn } from 'node:child_process';

const profile = await mkdtemp(join(tmpdir(), 's04-pointer-'));
const chrome = spawn(process.env.CHROME_BIN ?? '/usr/bin/google-chrome', [
  '--headless=new', '--no-sandbox', '--disable-gpu', '--remote-debugging-port=0',
  `--user-data-dir=${profile}`, '--window-size=1280,800', '--force-device-scale-factor=1', 'about:blank',
], { stdio: 'ignore' });

let socket;
try {
  let port;
  for (let attempt = 0; attempt < 100; attempt += 1) {
    try { port = Number((await readFile(join(profile, 'DevToolsActivePort'), 'utf8')).split('\n')[0]); break; }
    catch { await new Promise((resolve) => setTimeout(resolve, 50)); }
  }
  assert.ok(port, 'Chrome DevTools did not start');
  const pages = await (await fetch(`http://127.0.0.1:${port}/json`)).json();
  socket = new WebSocket(pages.find((page) => page.type === 'page').webSocketDebuggerUrl);
  await new Promise((resolve, reject) => { socket.addEventListener('open', resolve, { once: true }); socket.addEventListener('error', reject, { once: true }); });
  let nextId = 0;
  const pending = new Map();
  socket.addEventListener('message', ({ data }) => {
    const message = JSON.parse(data);
    if (!message.id) return;
    const request = pending.get(message.id);
    pending.delete(message.id);
    if (message.error) request.reject(new Error(message.error.message)); else request.resolve(message.result);
  });
  const send = (method, params = {}) => new Promise((resolve, reject) => {
    const id = ++nextId;
    pending.set(id, { resolve, reject });
    socket.send(JSON.stringify({ id, method, params }));
  });
  const evaluate = async (expression) => {
    const result = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
    if (result.exceptionDetails) throw new Error(result.exceptionDetails.text);
    return result.result.value;
  };
  const screenshot = async (name) => {
    if (!process.env.S04_EVIDENCE_DIR) return;
    await mkdir(process.env.S04_EVIDENCE_DIR, { recursive: true });
    const image = await send('Page.captureScreenshot', { format: 'png' });
    await writeFile(join(process.env.S04_EVIDENCE_DIR, name), Buffer.from(image.data, 'base64'));
  };
  const clickCourse = async (id, releaseOutside = false) => {
    for (let attempt = 0; attempt < 5; attempt += 1) {
      const point = await evaluate(`(() => { const r = document.querySelector('[data-course-id="${id}"] .nodrag').getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2}; })()`);
      await send('Input.dispatchMouseEvent', { type: 'mouseMoved', ...point });
      await evaluate('new Promise(requestAnimationFrame)');
      await evaluate(`window.__pointerTarget=null; document.addEventListener('pointerdown', event => { window.__pointerTarget=event.target.closest('[data-course-id]')?.getAttribute('data-course-id') }, {capture:true,once:true})`);
      await send('Input.dispatchMouseEvent', { type: 'mousePressed', ...point, button: 'left', clickCount: 1 });
      const target = await evaluate('window.__pointerTarget');
      // A moving canvas can leave the pointer outside the node before mouseup.
      const release = releaseOutside && target === id ? { x: point.x + 145, y: point.y } : point;
      await send('Input.dispatchMouseEvent', { type: 'mouseReleased', ...release, button: 'left', clickCount: 1 });
      if (target === id) {
        await evaluate('new Promise(requestAnimationFrame)');
        assert.equal(await evaluate(`document.querySelector('[data-course-id="${id}"] .nodrag')?.getAttribute('aria-pressed')`), 'true', `pointer click did not select ${id}`);
        return;
      }
    }
    assert.fail(`headless Chrome never hit node ${id}`);
  };

  await send('Page.navigate', { url: process.env.S04_URL ?? 'http://127.0.0.1:5175/workspace/tree' });
  assert.equal(await evaluate(`new Promise((resolve, reject) => { const end = Date.now()+10000; const check = () => { if (document.querySelectorAll('.react-flow__node').length === 45) resolve(true); else if (Date.now()>end) reject(Error('real catalog did not load')); else setTimeout(check, 50); }; check(); })`), true);
  await evaluate('new Promise((resolve) => setTimeout(resolve, 1000))');
  await screenshot('before-en.png');
  await clickCourse('0101221', true);
  await clickCourse('0114150');
  assert.equal(await evaluate(`document.querySelector('[class*="detailTop"] bdi')?.textContent`), '0114150');
  await screenshot('after-en.png');
  await evaluate(`Array.from(document.querySelectorAll('button')).find(button => button.textContent?.trim() === 'العربية').click()`);
  assert.equal(await evaluate(`new Promise((resolve, reject) => { const end=Date.now()+10000; const check=()=> { if (document.documentElement.lang==='ar' && document.querySelector('[data-course-id="0101221"] button')?.getAttribute('aria-label')?.includes('جبر')) resolve(true); else if(Date.now()>end) reject(Error('Arabic graph did not load')); else setTimeout(check,50) }; check() })`), true);
  await evaluate('new Promise((resolve) => setTimeout(resolve, 1000))');
  await clickCourse('0101221');
  assert.equal(await evaluate(`document.querySelector('[class*="detailTop"] bdi')?.textContent`), '0101221');
  await screenshot('after-ar.png');
  console.log('S04 real-browser pointer selection: PASS');
} finally {
  socket?.close();
  chrome.kill();
  await new Promise((resolve) => chrome.once('exit', resolve));
  await rm(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 100 });
}
