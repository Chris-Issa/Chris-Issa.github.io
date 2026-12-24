/* The record corner. The room is a rendered picture; only the record, the arm and the label are separate pieces,
   placed by the same camera that made the picture. Colours: daylight.css. Pictures: source/corner.py, then source/pack.py. */
(() => {
'use strict';
const A = '../../media/audio/', $ = (q, e = document) => e.querySelector(q), TAU = Math.PI*2;
/* lufs: how loud the file is, used to play all songs equally loud. from: second it starts at */
const SONGS = [
  {id: 'latin-foj-30', title: 'Foj 30', by: 'Latin, graduation song', did: 'Songwriting, composition, production, mix, master', from: 30, dark: 1},
  {id: 'hubbi-elik', title: 'Hubbi Elik Zay Flisteen', by: 'Khalil Ghadban', did: 'Production, recording, mix, master', from: 17},
  {id: 'blu-penguin', title: 'Promotional jingle', by: 'Blu Penguin', did: 'Commercial production, mix, master', from: 0, dark: 1},
  {id: 'law-biwaata', title: 'Law Biwa’ata', by: 'Edleen Issa', did: 'Arrangement, recording, mix, master', from: 0},
  {id: 'mutran-foj-66', title: 'Foj 66', by: 'Mutran, graduation song', did: 'Songwriting, composition, production, mix, master', from: 13}];
const LUFS = {"law-biwaata":-13.7,"hubbi-elik":-15.5,"blu-penguin":-11.6,"latin-foj-30":-11.3,"mutran-foj-66":-10.6}, quiet = Math.min(...Object.values(LUFS));
/* the two pictures: camera and where things stand, in metres. x right, y into the wall, z up */
const VIEW = {
  wide: {w: 1440, h: 900, x0: -1.09, x1: 1.51, zb: -.075, cx: .1, disc: -.02, box: [440, 430], contact: [1375, 0], sleeves: [0,1,2,3,4].map(i => [(i-2)*.331, .95])},
  tall: {w: 390, h: 844, x0: -.62, x1: .62, zb: -.34, cx: 0, disc: -.10, box: [80, 490], sleeves: [[-.342, 1.44], [0, 1.44], [.342, 1.44], [-.342, 1], [0, 1]]}};
const D = 4.2, CZ = 1.9, DY = -.215, ZR = .7094, PIV = [.205, .105], ARM = {L: .20497, d: .23033, out: .145, in: .064, keys: [62.9,58.5,54,50,46,42,38.4,34.4,30.4,26.4,22.4,18.4,14.9]}, REST = ARM.keys[0];
const calm = matchMedia('(prefers-reduced-motion: reduce)'), set = $('#set'), say = $('#say');
let V, P, mode = '', k = 1, flat = '';
const project = (x, y, z) => { const s = D/(y+D), f = V.w/(V.x1-V.x0); return [(V.cx+(x-V.cx)*s-V.x0)*f, V.h-(CZ+(z-CZ)*s-V.zb)*f]; };
/* screen point -> point on the record's plane, seen from the spindle */
const unproject = (px, py) => { const f = V.w/(V.x1-V.x0), s = (CZ-(V.zb+(V.h-py)/f))/(CZ-ZR); return [V.cx+(px/f+V.x0-V.cx)/s-V.disc, D/s-D-DY]; };
/* the flat transform that carries four points to four others. Always measured from the middle of the piece:
   then a browser that ignores the perspective part (one Safari engine does) is still right to within a pixel or two.
   For the same reason the position sits on the outer layer (.hold) and only the shape on the piece itself */
function warp(a, b) {
  const M = [], n = 8; a.forEach(([x, y], i) => { const [u, v] = b[i]; M.push([x, y, 1, 0, 0, 0, -u*x, -u*y, u], [0, 0, 0, x, y, 1, -v*x, -v*y, v]); });
  for (let c = 0; c < n; c++) { let p = c; for (let r = c; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r; [M[c], M[p]] = [M[p], M[c]]; for (let r = 0; r < n; r++) if (r !== c) { const q = M[r][c]/M[c][c]; for (let j = c; j <= n; j++) M[r][j] -= q*M[c][j]; } }
  const h = M.map((r, i) => r[n]/r[i]); return `matrix3d(${[h[0],h[3],0,h[6], h[1],h[4],0,h[7], 0,0,1,0, h[2],h[5],0,1].map(q => +q.toFixed(9)).join()})`; }
const UNIT = [[-50,-50],[50,-50],[50,50],[-50,50]], from = (pts, o) => pts.map(p => [p[0]-o[0], p[1]-o[1]]);
/* lay piece e down as a disc of radius r; tilt 0 lies flat, 90 faces the room. Returns the shape */
const disc = (e, x, y, z, r, tilt) => { const c = Math.cos(tilt)*r, s = Math.sin(tilt)*r, o = project(x, y, z); e.parentNode.style.transform = `translate(${o[0].toFixed(2)}px,${o[1].toFixed(2)}px)`; return e.style.transform = warp(UNIT, from([[x-r, y+c, z+s], [x+r, y+c, z+s], [x+r, y-c, z-s], [x-r, y-c, z-s]].map(p => project(...p)), o)); };

/* ---- pieces ---- */
const make = (tag, cls, id) => { const e = document.createElement(tag); if (cls) e.className = cls; if (id) e.id = id; if (/pic|flat/.test(cls)) { const h = document.createElement('div'); h.className = 'hold'; h.append(e); set.append(h); } else set.append(e); return e; };
const shade0 = make('div', 'flat', 'shade'), rec = make('div', 'pic', 'record'), label = make('div', 'flat', 'label'), ink = document.createElement('i'), pin = make('div', '', 'pin'), arm = make('div', 'pic', 'arm'); label.append(ink); label.setAttribute('aria-hidden', 'true');
SONGS.forEach(s => { s.disc = make('div', 'flat disc'); s.disc.innerHTML = '<i></i><b></b>'; s.disc.firstChild.style.background = `var(--label-${s.id})`; s.cover = make('div', 'cover'); s.btn = make('button', 'sleeve'); s.btn.setAttribute('aria-label', `Play ${s.title}, ${s.by}`); s.up = 0; });
const spin = make('div', '', 'spin'), armhit = make('button', '', 'armhit');

/* ---- state ---- */
let loaded = SONGS[1], next = null, busy = false, on = false, angle = REST, lift = 0, turn = 0, speed = 0, failed = false, hold = null, wanted = null, shown = null;
const audio = new Audio(); audio.preload = 'none';
const dur = () => (isFinite(audio.duration) && audio.duration) || 1;
const radiusAngle = r => Math.acos((ARM.L**2+ARM.d**2-r*r)/(2*ARM.L*ARM.d))*180/Math.PI;
const groove = t => radiusAngle(ARM.out+(ARM.in-ARM.out)*Math.min(1, t/dur()));
const at = () => wanted ?? audio.currentTime;

/* ---- drawing ---- */
function drawArm() {
  let i = 0; ARM.keys.forEach((a, j) => { if (Math.abs(a-angle) < Math.abs(ARM.keys[i]-angle)) i = j; });
  const [x, y, w, h, top] = P.arm[i], q = 1/P.scale, L = V.box[0]+x*q, T = V.box[1]+y*q, z = ZR+.012, t = (angle-ARM.keys[i])*Math.PI/180, c = Math.cos(t), s = Math.sin(t), px = V.disc+PIV[0], py = DY+PIV[1];
  const mid = [L+w*q/2, T+h*q/2], sq = [[-.2,-.2],[.2,-.2],[.2,.2],[-.2,.2]], a = sq.map(([u, v]) => project(px+u, py+v, z)), b = sq.map(([u, v]) => project(px+u*c-v*s, py+u*s+v*c, z)).map(p => [p[0], p[1]-lift*V.w/(V.x1-V.x0)*.008]);
  Object.assign(arm.style, {left: L+'px', top: T+'px', width: w*q+'px', height: h*q+'px', backgroundSize: `${P.sheet[0]*q}px ${P.sheet[1]*q}px`, backgroundPosition: `0 ${-top*q}px`, transform: warp(from(a, mid), from(b, mid))}); }
const drawTurn = () => { label.style.transform = `${flat} rotate(${turn.toFixed(2)}deg)`; };
const ease = t => t < .5 ? 4*t*t*t : 1-(-2*t+2)**3/2, out = t => 1-(1-t)**3, clamp = (t, a = 0, b = 1) => Math.min(b, Math.max(a, t));
/* a record on its way: 0 in the sleeve, 1 clear above it, 2 on the platter */
function drawFlight(s, p) {
  const [sx, sz] = V.sleeves[SONGS.indexOf(s)], z0 = sz+.158, lean = 84*Math.PI/180, st = s.disc.style; s.p = p;
  st.visibility = p > 0 && p < 2 ? 'visible' : 'hidden'; s.cover.style.visibility = p > 0 && p <= 1 ? 'visible' : 'hidden'; if (p <= 0 || p >= 2) return;
  s.disc.parentNode.style.zIndex = p > 1 ? 4 : 1; s.cover.style.zIndex = 2;
  if (p <= 1) { s.disc.lastChild.style.opacity = 0; disc(s.disc, sx, -.045, z0+.335*p, .151, lean); st.opacity = 1; return; }
  const t = p-1, u = 1-t, B = (a, b, c, d) => u*u*u*a+3*u*u*t*b+3*u*t*t*c+t*t*t*d, z = B(z0+.335, z0+.40, ZR+.20, ZR), tilt = lean*(1-ease(clamp((t-.05)/.8)));
  s.disc.lastChild.style.opacity = clamp((t-.3)/.7);
  disc(s.disc, B(sx, sx, V.disc, V.disc), B(-.045, -.5, -.34, DY), z, .151, tilt); shade0.style.opacity = clamp((t-.55)/.45)*.8; }
function showRecord(s) { rec.style.visibility = label.style.visibility = pin.style.visibility = s ? 'visible' : 'hidden'; if (s) { ink.style.background = `var(--label-${s.id})`; ink.className = s.dark ? 'dark' : ''; ink.textContent = s.title; } }

/* ---- time ---- */
function glide(ms, f, e = ease) { if (calm.matches) { f(1); return Promise.resolve(); } return new Promise(done => { const t0 = performance.now(); const step = n => { const t = clamp((n-t0)/ms); f(e(t)); t < 1 ? requestAnimationFrame(step) : done(); }; requestAnimationFrame(step); }); }
const swing = async (to, e = ease) => { const a = angle; await glide(180+Math.abs(to-a)*11, t => { angle = a+(to-a)*t; drawArm(); }, e); };
const raise = async v => { const a = lift; if (a !== v) await glide(v ? 140 : 260, t => { lift = a+(v-a)*t; drawArm(); }); };
let last = 0, running = false;
function wake() { if (!running) { running = true; last = performance.now(); requestAnimationFrame(tick); } }
function tick(n) { const dt = Math.min(.05, (n-last)/1000); last = n; const goal = on && !hold ? 200 : 0; speed += (goal-speed)*Math.min(1, dt*(goal ? 3.5 : 2.2)); if (Math.abs(speed) < .5 && !goal) speed = 0;
  if (!calm.matches && !hold) { turn = (turn+speed*dt)%360; drawTurn(); }
  if (!busy && on && !lift) { const g = groove(at()); if (Math.abs(g-angle) > .02) { angle = g; drawArm(); } }
  if (speed || on) requestAnimationFrame(tick); else running = false; }

/* ---- sound ---- */
/* phones only allow sound that begins with a touch, so the file is opened silently at the touch and heard when the needle is down */
function open(s) { failed = false; heard = false; if (audio.dataset.id !== s.id || audio.error) { audio.dataset.id = s.id; audio.src = A+s.id+'.m4a'; wanted = s.from; } audio.volume = 10**((quiet-LUFS[s.id])/20); if (audio.paused) { audio.muted = true; audio.play().then(() => { if (!heard) { audio.pause(); audio.currentTime = wanted ?? audio.currentTime; } }, () => {}); }
  if ('mediaSession' in navigator) navigator.mediaSession.metadata = new MediaMetadata({title: s.title, artist: s.by}); }
let heard = false;
function hear() { heard = true; audio.muted = false; if (wanted != null && audio.readyState) { audio.currentTime = wanted; wanted = null; } return audio.play().catch(e => { if (e.name !== 'AbortError') { failed = true; halt(); } }); }
audio.addEventListener('loadedmetadata', () => { if (wanted != null) { audio.currentTime = wanted; if (heard) wanted = null; } });
audio.addEventListener('error', () => { if (audio.dataset.id) { failed = true; if (!busy) halt(); } });
audio.addEventListener('ended', () => { wanted = 0; halt(); });
audio.addEventListener('timeupdate', () => { if (heard) times(); });
if ('mediaSession' in navigator) for (const [a, f] of [['play', () => play(loaded)], ['pause', () => halt()]]) try { navigator.mediaSession.setActionHandler(a, f); } catch {}

/* ---- what happens ---- */
const tell = t => { $('#status').textContent = t; };
function words(s) { if (shown !== s) { shown = s; $('#now h2').textContent = s.title; $('#now .by').textContent = s.by; $('#now .did').textContent = s.did; $('#now').classList.toggle('long', s.did.length > 40); } $('#ask').classList.add('off'); $('#now').classList.remove('off'); sync(); }
function sync() { const go = on || next; $('.stop').textContent = go ? 'Stop' : 'Play'; armhit.setAttribute('aria-label', (go ? 'Stop ' : 'Play ')+(next || loaded).title); if (failed) $('#now .did').textContent = 'Couldn’t load. Press play to retry.'; else if (shown) $('#now .did').textContent = shown.did;
  SONGS.forEach(s => s.btn.setAttribute('aria-pressed', String(s === (next || loaded) && !!go))); times(); }
const clock = t => `${Math.floor(t/60)}:${String(Math.floor(t%60)).padStart(2, '0')}`;
function times() { const t = at(), d = dur(); seek.max = d; if (!seek.matches(':active')) seek.value = t; seek.style.setProperty('--at', (d > 1 ? t/d*100 : 0)+'%'); seek.setAttribute('aria-valuetext', `${clock(t)} of ${clock(d)}`); }
const seek = $('#seek');
/* one thing at a time: a new wish while the arm is busy is kept, and carried out as soon as the hand is free */
function play(s) { next = s; open(s); words(s); if (!busy) work(); }
function halt() { if (heard && !audio.ended && wanted == null) wanted = audio.currentTime; next = null; audio.pause(); on = false; sync(); if (!busy) work(); }
async function work() {
  busy = true;
  while (next ? !(on && loaded === next && !lift) : lift || angle !== REST) {
    const s = next;
    if (!s) { await raise(1); if (next) continue; await swing(REST); if (next) continue; await raise(0); continue; }
    if (s !== loaded) {
      on = false; if (angle !== REST) { await raise(1); await swing(REST); await raise(0); }
      const old = loaded; let back = Promise.resolve(); if (old) { loaded = null; showRecord(null); shade0.style.opacity = 0; back = glide(620, t => drawFlight(old, 2-t)).then(() => glide(300, t => drawFlight(old, 1-t), out)); }
      if (!calm.matches && old) await new Promise(r => setTimeout(r, 260));
      const p0 = Math.min(1, s.p || 0); await glide(320*(1-p0)+1, t => drawFlight(s, p0+(1-p0)*t), out); await glide(780, t => drawFlight(s, 1+Math.min(t, .9999))); loaded = s; showRecord(s); drawFlight(s, 2); shade0.style.opacity = 0; await back; continue; }
    /* the record lies there: turn it, bring the arm over, let it down */
    on = true; wake(); await raise(1); if (next !== s) { on = false; continue; }
    await swing(groove(at())); if (next !== s) { on = false; continue; }
    await raise(0); if (next !== s) { on = false; continue; }
    if (failed) { next = null; on = false; continue; }
    hear(); tell(`Playing ${s.title}, ${s.by}`); }
  busy = false; sync(); }
const toggle = () => { if (on || next) { halt(); tell('Stopped'); } else play(next || loaded || SONGS[1]); };

/* ---- hands ---- */
SONGS.forEach(s => { s.btn.onclick = () => { if (s === loaded && !next || s === next) { toggle(); return; } play(s); };
  const peek = to => { if (s === loaded || s === next || (s.p || 0) > .1001) return; const a = s.p || 0, id = s.peek = {}; glide(180, t => { if (s.peek === id && s !== next && s !== loaded) drawFlight(s, a+(to-a)*t); }, out); };
  s.btn.onpointerenter = e => { if (e.pointerType === 'mouse') peek(.1); }; s.btn.onpointerleave = () => peek(0); s.btn.onfocus = () => { if (s.btn.matches(':focus-visible')) peek(.1); }; s.btn.onblur = () => peek(0); });
armhit.onclick = $('.stop').onclick = toggle;
const PER_TURN = 10;   // seconds of music in one full turn by hand
const hand = e => { const [x, y] = unproject((e.clientX-ox)/k, (e.clientY-oy)/k); return Math.atan2(-y, x)*180/Math.PI; };
function move(t) { t = clamp(t, 0, dur()-.5); if (audio.readyState) { audio.currentTime = t; wanted = heard && on ? null : t; } else wanted = t; if (on && !busy && !lift) { angle = groove(t); drawArm(); } times(); }
spin.onpointerdown = e => { if (busy || !loaded) return; spin.setPointerCapture(e.pointerId); hold = {a: hand(e), t: at(), sum: 0, was: on}; };
spin.onpointermove = e => { if (!hold) return; const a = hand(e), d = ((a-hold.a+540)%360)-180; hold.a = a; hold.sum += d; hold.far = Math.max(hold.far || 0, Math.abs(hold.sum)); if (hold.far > 4) { if (hold.was) audio.pause(); turn = (turn+d)%360; drawTurn(); if (audio.dataset.id === loaded.id) move(hold.t+hold.sum/360*PER_TURN); } };
spin.onpointerup = spin.onpointercancel = e => { const h = hold; hold = null; if (!h) return; if ((h.far || 0) <= 4) { if (e.type === 'pointerup') toggle(); } else if (h.was && on) { hear(); wake(); } };
seek.addEventListener('input', () => move(+seek.value));
seek.addEventListener('keydown', e => { const d = {ArrowRight: 5, ArrowUp: 5, ArrowLeft: -5, ArrowDown: -5}[e.key]; if (d) { e.preventDefault(); move(at()+d); seek.value = at(); } });
document.addEventListener('visibilitychange', () => { if (!document.hidden && on) wake(); });

/* ---- fit the picture to the window ---- */
let ox = 0, oy = 0;
function fit() {
  const w = innerWidth, h = innerHeight, r = w/h, m = r < .68 ? 'tall' : 'wide', more = m === 'wide' && r < 1.6;
  V = VIEW[m]; P = PARTS[m];
  if (m === 'tall') { k = Math.max(w/390, h/844); ox = (w-390*k)/2; oy = 0; }
  else { k = Math.max(w/1440, h/1920); ox = w-1440*k; oy = r > 1.6 ? Math.max((h-900*k)/2, 60-160*k) : (h-900*k)/2; }
  document.body.classList.toggle('small', m === 'wide' && k < .72); document.body.classList.toggle('short', m === 'wide' && h < 500);
  set.style.transform = `translate(${ox}px,${oy}px) scale(${k})`; set.style.setProperty('--k', k);
  const c = $('.contact').style; c.left = c.right = ''; if (m === 'wide') c.right = Math.max(20, w-(ox+1375*k))+'px'; else c.right = '20px';
  const key = m+more; if (key !== mode) { mode = key; document.body.classList.toggle('tall', m === 'tall'); const src = `img/${m}${more ? '-more' : ''}.webp`, ph = more ? 1920 : V.h, pl = $('#plate'); pl.src = src; Object.assign(pl.style, {width: V.w+'px', height: ph+'px', top: (V.h-ph)/2+'px'});
    const q = 1/P.scale, [x, y, rw, rh] = P.record; Object.assign(rec.style, {left: V.box[0]+x*q+'px', top: V.box[1]+y*q+'px', width: rw*q+'px', height: rh*q+'px', background: `url(img/${m}-record.webp) 0 0/100% 100%`}); arm.style.backgroundImage = `url(img/${m}-arm.webp)`; arm.style.backgroundRepeat = 'no-repeat';
    flat = disc(label, V.disc, DY, ZR+.0004, .0497, 0); drawTurn(); { const [x, y] = project(V.disc, DY, ZR), u = V.w/(V.x1-V.x0); Object.assign(pin.style, {left: x-u*.0024+'px', top: y-u*.0105+'px'}); } disc(shade0, V.disc, DY, ZR, .158, 0);
    SONGS.forEach((s, i) => { const [sx, sz] = V.sleeves[i], t = .315*Math.sin(6*Math.PI/180), z = .315*Math.cos(6*Math.PI/180), c = [[-.1575, 0, z], [.1575, 0, z], [.1575, 1, 0], [-.1575, 1, 0]].map(([a, b, zz]) => project(sx+a, b ? -.0539 : -.0539+t, sz+zz)), xs = c.map(p => p[0]), ys = c.map(p => p[1]), l = Math.min(...xs), T = Math.min(...ys);
      Object.assign(s.btn.style, {left: l+'px', top: T+'px', width: Math.max(...xs)-l+'px', height: Math.max(...ys)-T+'px'}); Object.assign(s.cover.style, {background: `url(${src}) 0 ${(V.h-ph)/2}px/${V.w}px ${ph}px no-repeat`, clipPath: `polygon(${c.map(p => p.map(n => n.toFixed(2)+'px').join(' ')).join()})`}); drawFlight(s, s === loaded ? 0 : Math.min(s.p || 0, .0)); });
    const a = project(V.disc-.151, DY, ZR), b = project(V.disc+.151, DY, ZR), f = project(V.disc, DY-.151, ZR), g = project(V.disc, DY+.151, ZR); Object.assign(spin.style, {left: a[0]+'px', width: b[0]-a[0]+'px', top: g[1]+'px', height: f[1]-g[1]+'px'});
    const n = project(V.disc+.155, DY-.13, ZR), o = project(V.disc+.29, DY+.2, ZR+.05); Object.assign(armhit.style, {left: n[0]+'px', top: o[1]+'px', width: o[0]-n[0]+'px', height: n[1]-o[1]+'px'}); }
  drawArm(); }
addEventListener('resize', fit); showRecord(loaded); fit(); drawTurn(); sync();
window.CORNER = {state: () => ({loaded: loaded?.id, next: next?.id, busy, on, angle, lift, t: at(), paused: audio.paused, muted: audio.muted, failed, speed}), SONGS};
})();
