// 화면 확인용 스크린샷: node tools/shot.mjs <wsUrl> <출력 접두어> <주소#장> [기다림...]
//   기다림: 숫자 = → 누르고 그만큼(ms) 기다린 뒤 찍기, 'w1500' = 키 없이 기다리기만
//   환경 변수 VW, VH (창 크기, 기본 1920×1080), MOBILE=1 (터치 기기 흉내)
import { writeFileSync } from 'node:fs';
const [,, wsUrl, out, url, ...waits] = process.argv;
const VW = +(process.env.VW || 1920), VH = +(process.env.VH || 1080), MOBILE = process.env.MOBILE === '1';
const ws = new WebSocket(wsUrl); let id = 0; const pend = {};
const send = (method, params = {}) => new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) pend[m.id](m.result); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
ws.onopen = async () => {
  await send('Network.enable'); await send('Network.setCacheDisabled', { cacheDisabled: true });
  await send('Emulation.setDeviceMetricsOverride', { width: VW, height: VH, deviceScaleFactor: 1, mobile: MOBILE });
  const [base, hash] = url.split('#');
  await send('Page.navigate', { url: `${base}${base.includes('?') ? '&' : '?'}v=${Date.now()}#${hash || 1}` });
  await sleep(1800);
  const shot = async tag => { const r = await send('Page.captureScreenshot', { format: 'png' }); writeFileSync(`${out}-${tag}.png`, Buffer.from(r.data, 'base64')); };
  await shot('0');
  let n = 0;
  for (const w of waits) {
    n++;
    if (!String(w).startsWith('w')) {
      await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'ArrowRight', code: 'ArrowRight', windowsVirtualKeyCode: 39 });
      await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'ArrowRight', code: 'ArrowRight', windowsVirtualKeyCode: 39 });
    }
    await sleep(+String(w).replace('w', ''));
    await shot(String(n));
  }
  const st = await send('Runtime.evaluate', { returnByValue: true, expression: 'location.hash + " step=" + document.querySelector(".slide.on").getAttribute("data-step") + [...document.querySelectorAll(".slide.on video")].map(v => " video t=" + v.currentTime.toFixed(1) + " paused=" + v.paused).join("")' });
  console.log(out, st.result.value);
  ws.close(); process.exit(0);
};
