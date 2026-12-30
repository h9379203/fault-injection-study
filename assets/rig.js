// 실험 장치 그림과 단계 재생. 단계 자료는 각 .case 안의 JSON 에 있다.
(() => {
const N = { // 부품: x, y, 폭, 이름
  M:[290,14,180,'관리 서버'], SA:[34,116,138,'에이전트'], SJ:[34,176,138,'저널 수집기'], SE:[190,176,138,'복제 엔진'],
  SF:[34,236,138,'파일 필터'], SB:[190,236,138,'초기복제 송신'],
  TA:[588,116,138,'에이전트'], TE:[432,176,138,'복제 엔진'], TB:[432,236,138,'초기복제 수신'] };
const D = { SD:[34,304,294,'원본 디스크'], TD:[432,304,294,'대상 디스크'] };
const L = { // 연결: 경로, 이름, 이름 위치, ✕ 위치
  cS:['M320 58 L103 116','제어',196,78,255,75], cT:['M440 58 L657 116','제어',564,78,505,75],
  rt:['M328 198 H432','실시간',380,186,380,198], is:['M328 258 H432','초기복제',380,246,380,258] };
const IN = { a:'M103 236 V220', b:'M172 198 H190', c:'M259 304 V280', d:'M501 280 V304', e:'M570 198 H640 V304' };
const NAME = { M:'관리 서버', SA:'원본 에이전트', SJ:'저널 수집기', SE:'원본 복제 엔진', SF:'파일 필터', SB:'초기복제 송신', SD:'원본 디스크', S:'원본 서버',
  TA:'대상 에이전트', TE:'대상 복제 엔진', TB:'초기복제 수신', TD:'대상 디스크', T:'대상 서버', cS:'제어 연결(원본)', cT:'제어 연결(대상)', rt:'실시간 연결', is:'초기복제 연결' };
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const val = v => { const [k, ...r] = String(v || '').split('|'); return { k, t: r.join('|') }; };
const BASE = { mir:{ is:'idle', SB:'idle', TB:'idle' }, init:{} };

function draw(base, st, hit) {
  const s = { ...BASE[base], ...st };
  const wrap = (id, cls, body) => hit ? `<g class="hit ${cls}" data-k="${id}" role="button" tabindex="0" aria-label="${NAME[id]}">${body}</g>` : `<g class="${cls}">${body}</g>`;
  let o = '';
  for (const [k, x, name] of [['S', 18, '원본 서버'], ['T', 416, '대상 서버']]) {
    const v = val(s[k]), off = v.k === 'off';
    o += wrap(k, '', `<rect class="vm ${off ? 'off' : ''}" x="${x}" y="82" width="326" height="292" rx="10"/><text class="h" x="${k === 'S' ? x + 16 : x + 16}" y="104">${name}</text>` +
      (v.t ? `<text class="badge s ${v.k === 'new' ? '' : 'fault'}" x="${x + 310}" y="104" text-anchor="end">${esc(v.t)}</text>` : ''));
  }
  const dark = k => (k[0] === 'S' && val(s.S).k === 'off') || (k[0] === 'T' && val(s.T).k === 'off');
  const inner = { a:'SF', b:'SJ', c:'SB', d:'TB', e:'TE' };
  for (const k in IN) { const v = val(s[inner[k]]).k; o += `<path class="ln ${dark(inner[k]) || ['idle','dead','pause','gone'].includes(v) ? 'idle' : ''}" d="${IN[k]}"/>`; }
  for (const k in L) {
    const [d, n, lx, ly, cx, cy] = L[k], v = val(s[k]);
    const hot = v.k === 'cut' || v.k === 'block', amb = v.k === 'slow' || v.k === 'lossy';
    o += wrap(k, '', (hit ? `<path d="${d}" fill="none" stroke="transparent" stroke-width="26"/>` : '') + `<path class="ln ${v.k}" d="${d}"/>` +
      `<text class="lab ${hot ? 'hot' : amb ? 'amb' : ''}" x="${lx}" y="${hot && k !== 'cS' && k !== 'cT' ? ly - 6 : ly}">${esc(v.t || n)}</text>` +
      (hot ? `<circle class="x" cx="${cx}" cy="${cy}" r="11"/><path class="xl" d="M${cx-4} ${cy-4}l8 8m0-8l-8 8"/>` : ''));
  }
  for (const k in N) {
    const [x, y, w, n] = N[k]; let v = val(s[k]); if (dark(k)) v = { k:'idle', t:'' };
    o += wrap(k, v.k, `<rect class="nd" x="${x}" y="${y}" width="${w}" height="44" rx="6"/><text class="t" x="${x + w/2}" y="${v.t ? y + 19 : y + 27}" text-anchor="middle">${n}</text>` +
      (v.t ? `<text class="s" x="${x + w/2}" y="${y + 36}" text-anchor="middle">${esc(v.t)}</text>` : ''));
  }
  for (const k in D) { // 디스크 상태는 'fill:비율' 도 받는다
    const [x, y, w, n] = D[k]; const v = val(s[k]); const m = /fill:(\d+)/.exec(v.k), pct = m ? +m[1] : 45;
    const cls = m ? (pct > 90 ? 'bad' : '') : v.k;
    o += wrap(k, cls, `<rect class="nd" x="${x}" y="${y}" width="${w}" height="54" rx="8"/>` + (v.k === 'gone' ? '' : `<rect class="fill" x="${x+4}" y="${y+40}" width="${(w-8)*pct/100}" height="10" rx="3"/>`) +
      `<text class="t" x="${x+14}" y="${y+25}">${n}</text><text class="s" x="${x+w-14}" y="${y+25}" text-anchor="end">${esc(v.t)}</text>`);
  }
  return `<svg class="rig" viewBox="0 0 760 388" role="${hit ? 'group' : 'img'}" aria-label="${hit ? '실험 장치. 부품을 고르면 관련 스크립트가 나온다' : '원본 서버, 대상 서버, 관리 서버의 상태'}">${o}</svg>`;
}

const PH = { ready:'준비', fault:'장애', hold:'지켜보기', heal:'복구', check:'확인' };
document.querySelectorAll('.case[id]').forEach(c => {
  const V = JSON.parse(c.querySelector('script[type="application/json"]').textContent), box = c.querySelector('.play');
  let vi = 0, i = 0;
  const go = (n, focus) => { i = n; render(); if (focus) box.querySelector(`[data-i="${i}"]`).focus({ preventScroll: true }); };
  function render() {
    const v = V[vi], s = v.steps[i];
    box.innerHTML = `<div class="scroll">${draw(v.base, s[3])}</div>
      <ol class="track">${v.steps.map((x, k) => `<li class="${x[0]}"><button data-i="${k}" aria-pressed="${k === i}"><b>${PH[x[0]]}</b>${esc(x[1])}</button></li>`).join('')}</ol>
      <p class="say" aria-live="polite">${esc(s[2])}</p>
      <div class="ctl"><button data-m="-1" ${i ? '' : 'disabled'}>이전 단계</button><button class="go" data-m="1" ${i < v.steps.length - 1 ? '' : 'disabled'}>다음 단계</button></div>`;
    c.querySelectorAll('.vars button').forEach((b, k) => b.setAttribute('aria-pressed', k === vi));
    // 좁은 화면: 이 단계에서 바뀐 부품이 보이게 그림을 옆으로 민다
    const sc = box.querySelector('.scroll'), k0 = Object.keys(s[3])[0];
    if (k0 && sc.scrollWidth > sc.clientWidth) {
      const x = k0[0] === 'S' ? 0 : k0 === 'T' || k0[0] === 'T' || k0 === 'cT' ? 760 : 380;
      sc.scrollLeft = x / 760 * sc.scrollWidth - sc.clientWidth / 2;
    }
  }
  box.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return;
    if (b.dataset.i) go(+b.dataset.i, true);
    else { const m = b.dataset.m; go(i + +m); const n = box.querySelector(`[data-m="${m}"]`); (n.disabled ? box.querySelector(`[data-m="${-m}"]`) : n).focus({ preventScroll: true }); } });
  const pick = n => { vi = n; i = 0; render(); };
  c.querySelectorAll('.vars button').forEach((b, k) => b.addEventListener('click', () => pick(k)));
  // 표에서 #스크립트ID 로 들어오면 그 변형을 연다
  const open = () => { const k = V.findIndex(v => '#' + v.id === location.hash); if (k >= 0) { pick(k); c.scrollIntoView(); } };
  render(); open(); addEventListener('hashchange', open);
});

document.querySelectorAll('.quiz').forEach(q => q.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  q.querySelectorAll('button').forEach(x => { x.classList.toggle('right', 'ok' in x.dataset); x.classList.toggle('wrong', x === b && !('ok' in x.dataset)); });
  q.querySelector('.ans').hidden = false;
}));

const map = document.getElementById('map');
if (map) {
  const A = JSON.parse(document.getElementById('all').textContent), out = document.getElementById('hits');
  map.innerHTML = draw('init', {}, true);
  const pick = k => {
    map.querySelectorAll('.hit').forEach(g => g.setAttribute('aria-pressed', g.dataset.k === k));
    const r = A.filter(a => a.hit.includes(k));
    out.innerHTML = `<h3>${NAME[k]}: ${r.length}개</h3><ul>${r.map(a => `<li><a class="id" href="lessons/${a.ch}.html#${a.id}">${a.id}</a><br>${esc(a.t)}</li>`).join('') || '<li>직접 건드리는 스크립트가 없다.</li>'}</ul>`;
  };
  map.addEventListener('click', e => { const g = e.target.closest('.hit'); if (g) pick(g.dataset.k); });
  map.addEventListener('keydown', e => { const g = e.target.closest('.hit'); if (g && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); pick(g.dataset.k); } });
  pick('SE');
  const f = document.getElementById('days');
  f.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return;
    f.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
    document.querySelectorAll('#list tbody tr').forEach(t => { t.hidden = b.dataset.d && t.dataset.d !== b.dataset.d; }); });
}
})();
