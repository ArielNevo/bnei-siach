function group(root, btns, panels, key, after) {
  const pick = (v) => {
    btns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset[key] === v)));
    panels.forEach((p) => p.classList.toggle('on', p.dataset.for === v));
    if (after) after(v, btns.find((b) => b.dataset[key] === v));
  };
  btns.forEach((b) => b.addEventListener('click', () => pick(b.dataset[key])));
  if (btns[0]) pick(btns[0].dataset[key]);
}
const all = (s, r = document) => [...r.querySelectorAll(s)];
all('[data-topics]').forEach((r) => group(r, all('[data-topic]'), all('.answers', r), 'topic'));
all('[data-scene]').forEach((r) => group(r, all('[data-lens]', r), all('.lens', r), 'lens', (v, b) =>
  r.querySelector('.pic').style.setProperty('--tint', v === 'in' ? 'transparent' : b.style.getPropertyValue('--c'))));
const root = document.documentElement;
all('.disp').forEach((d) => {
  let s = {}; try { s = JSON.parse(localStorage.getItem('bnei-siach') || '{}'); } catch (err) { /* אין אחסון */ }
  const paint = () => {
    root.classList.remove('s1', 's2'); if (s.size) root.classList.add('s' + s.size);
    ['hc', 'calm'].forEach((k) => root.classList.toggle(k, !!s[k]));
    all('[data-size]', d).forEach((b) => b.setAttribute('aria-pressed', String(+b.dataset.size === (s.size || 0))));
    all('[data-flag]', d).forEach((b) => b.setAttribute('aria-pressed', String(!!s[b.dataset.flag])));
  };
  d.addEventListener('click', (ev) => {
    const b = ev.target.closest('button'); if (!b) return;
    if (b.dataset.size) s.size = +b.dataset.size; else s[b.dataset.flag] = !s[b.dataset.flag];
    try { localStorage.setItem('bnei-siach', JSON.stringify(s)); } catch (err) { /* אין אחסון */ }
    paint();
  });
  document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape' && d.open) { d.open = false; d.querySelector('summary').focus(); } });
  document.addEventListener('click', (ev) => { if (d.open && !d.contains(ev.target)) d.open = false; });
  paint();
});
all('[data-logo]').forEach((box) => {
  const svg = box.querySelector('svg'), say = box.querySelector('[data-say-box]'), first = say.textContent;
  const still = () => root.classList.contains('calm') || matchMedia('(prefers-reduced-motion: reduce)').matches;
  if ('IntersectionObserver' in window) { box.classList.add('wait'); new IntersectionObserver((en, o) => en.forEach((x) => { if (x.isIntersecting) { box.classList.remove('wait'); o.disconnect(); } }), { threshold: 0.3 }).observe(box); }
  const on = (a) => { svg.dataset.on = a ? a.dataset.k : ''; say.textContent = a ? a.dataset.say : first; };
  all('.tl', box).forEach((a) => { ['pointerenter', 'focus'].forEach((t) => a.addEventListener(t, () => on(a))); ['pointerleave', 'blur'].forEach((t) => a.addEventListener(t, () => on(null))); });
  box.addEventListener('pointermove', (ev) => {
    if (still()) return; const r = svg.getBoundingClientRect(), x = (ev.clientX - r.left) / r.width - 0.5, y = (ev.clientY - r.top) / r.height - 0.5;
    all('.node', svg).forEach((n, i) => { const d = 10 + (i % 3) * 7; n.style.translate = `${x * d}px ${y * d}px`; });
  });
  box.addEventListener('pointerleave', () => all('.node', svg).forEach((n) => { n.style.translate = ''; }));
});
all('video').forEach((v) => v.addEventListener('play', () => all('video').forEach((o) => { if (o !== v) o.pause(); })));
