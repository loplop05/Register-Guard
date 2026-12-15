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
    await evaluate(`(() => {const r=document.querySelector('[data-course-id="${id}"] .nodrag').getBoundingClientRect(); window.scrollTo({top:scrollY+r.y-innerHeight/2,behavior:'instant'})})()`);
    await evaluate('new Promise((resolve)=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))');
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
  const controlClick = async (kind, order) => {
    const selector = kind === 'completed' ? 'label span' : 'button[aria-label] span:last-child';
    const control = `[data-course-id="0114150"] [class*="tileActions"] ${selector}`;
    const state = kind === 'completed'
      ? 'document.querySelector(\'[data-course-id="0114150"] input[type=checkbox]\').checked'
      : 'document.querySelector(\'[data-course-id="0114150"] [aria-label^="Desired"], [data-course-id="0114150"] [aria-label^="مرغوب"]\').getAttribute("aria-pressed")==="true"';
    const before = await evaluate(state);
    await evaluate('new Promise((resolve)=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))');
    await evaluate(`(() => {const r=document.querySelector(${JSON.stringify(control)}).getBoundingClientRect(); window.scrollTo({top:scrollY+r.y-innerHeight/2,behavior:'instant'})})()`);
    await evaluate('new Promise((resolve)=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))');
    let point;
    for (let attempt=0; attempt<10; attempt++) {
      point = await evaluate(`(() => {
        const el=document.querySelector(${JSON.stringify(control)});
        const r=el.getBoundingClientRect(); return {x:r.x+r.width/2,y:r.y+r.height/2};
      })()`);
      await send('Input.dispatchMouseEvent', { type: 'mouseMoved', ...point });
      await evaluate('new Promise(requestAnimationFrame)');
      const valid = await evaluate(`(() => {
        const r=document.querySelector(${JSON.stringify(control)}).getBoundingClientRect();
        const hit=document.elementFromPoint(${point.x},${point.y});
        return ${point.x}>=r.left && ${point.x}<=r.right && ${point.y}>=r.top && ${point.y}<=r.bottom &&
          (hit?.closest('[class*="tileActions"]') || hit?.matches('.react-flow__pane')) ? true : false;
      })()`);
      if (valid) break;
      if (attempt===9) assert.fail('control has no visible hit target');
    }
    const hide = () => evaluate(`(() => {
      const style=document.createElement('style'); style.id='s04-test-hit';
      style.textContent='.react-flow__node[data-id="0114150"], .react-flow__node[data-id="0114150"] * {pointer-events:none!important}';
      document.head.append(style);
    })()`);
    const show = () => evaluate("document.getElementById('s04-test-hit')?.remove(); new Promise(resolve=>setTimeout(resolve,120))");
    if (order === 'pane-first') await hide();
    const hit = await evaluate(`document.elementFromPoint(${point.x},${point.y})?.matches('.react-flow__pane.draggable')`);
    if (order === 'pane-first') assert.equal(hit, true, 'expected pane hit');
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', ...point, button: 'left', clickCount: 1 });
    if (order === 'control-first') await hide();
    else if (order === 'pane-first') await show();
    if (order === 'control-first') {
      assert.equal(await evaluate(`document.elementFromPoint(${point.x},${point.y})?.matches('.react-flow__pane.draggable')`), true);
    }
    const release = order === 'drag' ? {x:point.x+25,y:point.y+10} : point;
    if (order === 'drag') await send('Input.dispatchMouseEvent', { type:'mouseMoved', ...release, button:'left', buttons:1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', ...release, button: 'left', clickCount: 1 });
    await show();
    await evaluate('new Promise((resolve)=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))');
    const after = await evaluate(state);
    assert.equal(after, order === 'drag' ? before : !before, `${kind}: ${order}`);
    assert.equal(await evaluate(`document.querySelector('[class*="detailTop"] bdi')?.textContent`), '0114150');
  };
  const panAndZoom = async () => {
    await evaluate(`document.querySelector('[aria-label="Zoom Out"]').focus({preventScroll:true})`);
    const zoomBefore = await evaluate("document.querySelector('.react-flow__viewport').getAttribute('style')");
    await send('Input.dispatchKeyEvent', { type:'keyDown', key:' ', code:'Space', windowsVirtualKeyCode:32 });
    await send('Input.dispatchKeyEvent', { type:'keyUp', key:' ', code:'Space', windowsVirtualKeyCode:32 });
    await evaluate('new Promise((resolve)=>setTimeout(resolve,400))');
    assert.notEqual(await evaluate("document.querySelector('.react-flow__viewport').getAttribute('style')"), zoomBefore, 'canvas did not zoom');
    await evaluate(`document.querySelector('[data-course-id="0114150"] input').scrollIntoView({block:'center',behavior:'instant'})`);
    const pane = await evaluate(`(() => {
      for(let y=150;y<innerHeight-70;y+=30) for(let x=100;x<innerWidth-100;x+=30)
        if(document.elementFromPoint(x,y)?.matches('.react-flow__pane.draggable')) return {x,y};
    })()`);
    assert.ok(pane, 'no canvas pan target');
    const before = await evaluate("document.querySelector('.react-flow__viewport').getAttribute('style')");
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', ...pane, button: 'left', clickCount: 1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseMoved', x:pane.x+25, y:pane.y+15, button:'left', buttons:1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x:pane.x+25, y:pane.y+15, button:'left', clickCount:1 });
    assert.notEqual(await evaluate("document.querySelector('.react-flow__viewport').getAttribute('style')"), before, 'canvas did not pan');
  };
  const key = async (name, shift = false) => {
    const code = { Tab: 9, Enter: 13, Space: 32 }[name];
    const key = name === 'Space' ? ' ' : name;
    const text = name === 'Space' ? ' ' : name === 'Enter' ? '\r' : undefined;
    const params = { key, code: name, windowsVirtualKeyCode: code, modifiers: shift ? 8 : 0 };
    await send('Input.dispatchKeyEvent', { type: 'keyDown', ...params, ...(text ? { text, unmodifiedText: text } : {}) });
    await send('Input.dispatchKeyEvent', { type: 'keyUp', ...params });
  };
  const settle = () => evaluate('new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))');
  const tabTo = async (condition) => {
    for (let i = 0; i < 400; i++) {
      if (await evaluate(`Boolean(document.activeElement && (${condition}))`)) return;
      await key('Tab');
    }
    assert.fail(`keyboard target not reached: ${condition}`);
  };
  const checkKeyboard = async () => {
    const tile = `document.activeElement.matches('[data-course-id] button[class*="tileSelect"]')`;
    const activeId = () => evaluate(`document.activeElement.closest('[data-course-id]')?.getAttribute('data-course-id')`);
    const focused = (selector) => evaluate(`document.activeElement.matches(${JSON.stringify(selector)})`);
    const focusRing = () => evaluate(`(() => {const el=document.activeElement;const style=getComputedStyle(el);return el.matches(':focus-visible') && style.outlineStyle!=='none' && parseFloat(style.outlineWidth)>0})()`);
    for (const width of [1024, 1440]) for (const locale of ['en', 'ar']) {
      await send('Emulation.setDeviceMetricsOverride', { width, height: 900, deviceScaleFactor: 1, mobile: false });
      await send('Page.navigate', { url: process.env.S04_URL ?? 'http://127.0.0.1:5175/workspace/tree' });
      await evaluate(`new Promise((resolve,reject)=>{const end=Date.now()+10000;const check=()=>document.querySelectorAll('.react-flow__node').length===45 ? resolve(true) : Date.now()>end ? reject(Error('catalog timeout')) : setTimeout(check,50);check()})`);
      if (await evaluate('document.documentElement.lang') !== locale) {
        const label = locale === 'ar' ? 'العربية' : 'English';
        await tabTo(`document.activeElement.tagName==='BUTTON' && document.activeElement.textContent.trim()===${JSON.stringify(label)}`);
        await key('Enter');
        await settle();
      }
      assert.equal(await evaluate('document.documentElement.lang'), locale);
      assert.equal(await evaluate('document.documentElement.dir'), locale === 'ar' ? 'rtl' : 'ltr');
      await tabTo(tile);
      const first = await activeId();
      await key('Enter'); await settle();
      assert.equal(await evaluate(`document.querySelector('[class*="detailTop"] bdi')?.textContent`), first);
      await key('Tab'); await settle();
      assert.ok(await focused('[data-course-id] input[type=checkbox]'));
      assert.ok(await focusRing(), 'completed focus indicator missing');
      if ((locale === 'en' && width === 1440) || (locale === 'ar' && width === 1024)) await screenshot(`completed-${locale}-${width}.png`);
      const checked = () => evaluate('document.activeElement.checked');
      const completedBefore = await checked();
      await key('Space'); await settle(); assert.equal(await checked(), !completedBefore);
      await key('Enter'); await settle(); assert.equal(await checked(), !completedBefore);
      await key('Space'); await settle(); assert.equal(await checked(), completedBefore);
      await key('Tab'); await settle();
      assert.ok(await focused('[data-course-id] button[data-course-action]'));
      assert.ok(await focusRing(), 'desired focus indicator missing');
      if ((locale === 'en' && width === 1440) || (locale === 'ar' && width === 1024)) await screenshot(`desired-${locale}-${width}.png`);
      const pressed = () => evaluate(`document.activeElement.getAttribute('aria-pressed')`);
      const desiredBefore = await pressed();
      await key('Space'); await settle(); assert.notEqual(await pressed(), desiredBefore);
      await key('Enter'); await settle(); assert.equal(await pressed(), desiredBefore);
      await key('Tab', true); await settle(); assert.ok(await focused('[data-course-id] input[type=checkbox]'));
      await key('Tab', true); await settle(); assert.ok(await focused('[data-course-id] button[class*="tileSelect"]'));
      await tabTo(`${tile} && document.activeElement.closest('[data-course-id]')?.getAttribute('data-course-id')!==${JSON.stringify(first)}`);
      await evaluate('new Promise(resolve=>setTimeout(resolve,160))');
      const focusStyle = await evaluate(`(() => {const tile=document.activeElement.closest('[data-course-id]');const style=getComputedStyle(tile);return {opacity:Number(style.opacity),outline:style.outlineStyle,visible:document.activeElement.matches(':focus-visible')}})()`);
      await screenshot(`keyboard-${locale}-${width}.png`);
      assert.ok(focusStyle.visible && focusStyle.opacity >= 0.9 && focusStyle.outline !== 'none', `invisible focus: ${JSON.stringify(focusStyle)}`);
      const second = await activeId();
      await key('Enter'); await settle();
      assert.equal(await evaluate(`document.querySelector('[class*="detailTop"] bdi')?.textContent`), second);
      await tabTo(`document.activeElement.matches('aside a[href^="/workspace/course/"]')`);
      await key('Enter'); await settle();
      assert.equal(await evaluate('location.pathname'), `/workspace/course/${second}`);
    }
  };

  await send('Page.navigate', { url: process.env.S04_URL ?? 'http://127.0.0.1:5175/workspace/tree' });
  assert.equal(await evaluate(`new Promise((resolve, reject) => { const end = Date.now()+10000; const check = () => { if (document.querySelectorAll('.react-flow__node').length === 45) resolve(true); else if (Date.now()>end) reject(Error('real catalog did not load')); else setTimeout(check, 50); }; check(); })`), true);
  await evaluate('new Promise((resolve) => setTimeout(resolve, 1000))');
  await screenshot('before-en.png');
  await clickCourse('0114150');
  await clickCourse('0101221', true);
  await clickCourse('0114150');
  assert.equal(await evaluate(`document.querySelector('[class*="detailTop"] bdi')?.textContent`), '0114150');
  for (const kind of ['completed','desired']) for (const order of ['normal','control-first','pane-first','drag','normal']) await controlClick(kind, order);
  await panAndZoom();
  for (const kind of ['completed','desired']) for (const order of ['control-first','pane-first','normal','normal']) await controlClick(kind, order);
  await screenshot('after-en.png');
  await evaluate(`Array.from(document.querySelectorAll('button')).find(button => button.textContent?.trim() === 'العربية').click()`);
  assert.equal(await evaluate(`new Promise((resolve, reject) => { const end=Date.now()+10000; const check=()=> { if (document.documentElement.lang==='ar' && document.querySelector('[data-course-id="0101221"] button')?.getAttribute('aria-label')?.includes('جبر')) resolve(true); else if(Date.now()>end) reject(Error('Arabic graph did not load')); else setTimeout(check,50) }; check() })`), true);
  await evaluate(`Array.from(document.querySelectorAll('button')).find(button => button.textContent?.trim()==='ملاءمة الشجرة').click()`);
  await evaluate('new Promise((resolve) => setTimeout(resolve, 1000))');
  await evaluate(`document.querySelector('[data-course-id="0114150"] .nodrag').click()`);
  await evaluate('new Promise((resolve)=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))');
  assert.equal(await evaluate(`document.querySelector('[class*="detailTop"] bdi')?.textContent`), '0114150');
  for (const kind of ['completed','desired']) for (const order of ['normal','control-first','pane-first','normal']) await controlClick(kind, order);
  await panAndZoom();
  for (const kind of ['completed','desired']) for (const order of ['control-first','pane-first','normal','normal']) await controlClick(kind, order);
  await screenshot('after-ar.png');
  await checkKeyboard();
  console.log('S04 real-browser pointer and keyboard selection: PASS');
} finally {
  socket?.close();
  chrome.kill();
  await new Promise((resolve) => chrome.once('exit', resolve));
  await rm(profile, { recursive: true, force: true, maxRetries: 10, retryDelay: 100 });
}
