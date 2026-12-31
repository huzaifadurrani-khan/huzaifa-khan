import '@fontsource-variable/hanken-grotesk';
import './style.css';

// The face is a sequence of rendered pictures; the scroll position picks the picture.
// There are few pictures where the face rests and many where it moves (same list as PLAN in render/seq.py).
const run = (a, b, step = 1) => Array.from({ length: Math.ceil((b - a) / step) }, (_, i) => a + i * step);
const PLAN = [...run(10, 60), ...run(60, 80, 4), ...run(80, 124), ...run(124, 136, 4), ...run(136, 176), ...run(176, 200, 3), 200];
const SETS = {
  wide: { dir: 'land', plan: PLAN, w: 1600, h: 900 },
  tall: { dir: 'port', plan: PLAN.filter((_, i) => i % 2 === 0), w: 720, h: 1280 },
};
const FRAMES = 200;
const calm = matchMedia('(prefers-reduced-motion: reduce)');
const film = document.querySelector('.film');
const canvas = document.querySelector('canvas');
const g = canvas.getContext('2d', { alpha: false });
const load = document.querySelector('.load');
const steps = [...document.querySelectorAll('.step')];
const contact = document.querySelector('.contact');
const isTall = () => innerWidth / innerHeight <= 1;

let set, pics, marks = [], shown = -1, now = 0, raf = 0;
const url = (s, i) => `${import.meta.env.BASE_URL}seq/${s.dir}/${String(s.plan[i]).padStart(3, '0')}.webp`;

// Coarse to fine: every 16th picture first, so any scroll position has something close to show.
function order(n) {
  const out = [], seen = new Set();
  for (const gap of [n - 1, 16, 8, 4, 2, 1]) for (let i = 0; i < n; i += gap) if (!seen.has(i)) { seen.add(i); out.push(i); }
  return out;
}

async function choose() {
  const s = isTall() ? SETS.tall : SETS.wide;
  if (s === set) return;
  set = s; shown = -1;
  const n = s.plan.length;
  const mine = (pics = new Array(n).fill(null));
  const queue = order(n), needed = Math.min(12, n);
  let done = 0, failed = 0;
  load.hidden = false; load.classList.remove('gone');
  const next = async () => {
    while (queue.length && set === s) {
      const i = queue.shift(), img = new Image();
      img.src = url(s, i);
      try { await img.decode(); mine[i] = img; done++; } catch { failed++; }
      if (set !== s) return;
      load.style.setProperty('--p', Math.min(1, (done + failed) / needed));
      if (done + failed >= needed) load.classList.add('gone');
      if (failed && !done && failed >= needed) { load.classList.remove('gone'); load.firstElementChild.textContent = 'The pictures could not be loaded. Reload the page to try again.'; }
      shown = -1; ask();
    }
  };
  await Promise.all(Array.from({ length: 6 }, next));
}

// Each text block says which moment of the film belongs to it (data-at). Between blocks the film runs on.
function measure() {
  const top = film.getBoundingClientRect().top + scrollY;
  marks = steps.map((el) => { const r = el.getBoundingClientRect(); return { y: r.top + scrollY - top + r.height / 2 - innerHeight / 2, at: +el.dataset.at }; });
  marks[0].y = 0;
  const dpr = Math.min(devicePixelRatio || 1, 2);
  canvas.width = Math.round(canvas.clientWidth * dpr); canvas.height = Math.round(canvas.clientHeight * dpr);
  shown = -1;
}
function wanted() {
  const y = scrollY - (film.getBoundingClientRect().top + scrollY);
  let i = marks.findIndex((m) => m.y > y);
  if (i < 0) return marks.at(-1).at;
  if (i === 0) return marks[0].at;
  const a = marks[i - 1], b = marks[i];
  if (calm.matches) return y - a.y < b.y - y ? a.at : b.at;
  return a.at + ((b.at - a.at) * (y - a.y)) / (b.y - a.y);
}
// In a window narrower than the picture: keep the name in view first, then the face.
const ramp = (t) => { const x = Math.min(1, Math.max(0, (t - 0.05) / 0.17)); return x * x * (3 - 2 * x); };
const anchor = (t) => 0.02 + 0.8 * Math.min(1, Math.max(0, (t - 0.05) / 0.25));
function draw(i) {
  let k = -1;
  for (let d = 0; d < pics.length; d++) { if (pics[i - d]) { k = i - d; break; } if (pics[i + d]) { k = i + d; break; } }
  if (k < 0 || k === shown) return;
  const W = canvas.width, H = canvas.height, p = pics[k], tall = set === SETS.tall;
  // The name must fit whole, so the film starts zoomed out and moves in until the picture fills the window.
  const fill = Math.max(W / set.w, H / set.h), whole = tall ? H / set.h : W / set.w, s = whole + (fill - whole) * ramp(now);
  const w = set.w * s, h = set.h * s, x = (W - w) * (tall ? 0.5 : anchor(now)), y = h > H ? (H - h) * (tall ? 0.14 : 0.5) : 0;
  g.imageSmoothingQuality = 'high';
  g.drawImage(p, x, y, w, h);
  // Zoomed out, the plain wall at the picture's edge runs on to the window's edge.
  if (x > 0) { g.drawImage(p, 0, 0, 1, set.h, 0, y, x + 1, h); g.drawImage(p, set.w - 1, 0, 1, set.h, x + w - 1, y, W - x - w + 1, h); }
  if (h < H) g.drawImage(p, 0, set.h - 1, set.w, 1, x, h - 1, w, H - h + 1);
  shown = k; canvas.dataset.frame = k;
}
function tick() {
  raf = 0;
  const to = wanted(), gap = to - now;
  now = calm.matches || Math.abs(gap) < 0.0006 ? to : now + gap * 0.16;
  const f = now * FRAMES;
  let i = set.plan.findIndex((p) => p >= f);
  if (i < 0) i = set.plan.length - 1;
  if (i > 0 && f - set.plan[i - 1] < set.plan[i] - f) i--;
  draw(i);
  // One text at a time: the first lines leave as the letters start to sink, the next waits until they are gone.
  document.body.classList.toggle('moving', now > 0.075);
  document.body.classList.toggle('naming', now < 0.25);
  document.body.classList.toggle('dark', now > 0.77 && contact.getBoundingClientRect().top > 60);
  if (now !== to) ask();
}
function ask() { if (!raf) raf = requestAnimationFrame(tick); }

const show = new IntersectionObserver((es) => es.forEach((e) => { e.target.classList.toggle('in', e.isIntersecting); }), { rootMargin: '-28% 0px -28% 0px' });
steps.forEach((s) => show.observe(s));
addEventListener('scroll', ask, { passive: true });
addEventListener('resize', () => { choose(); measure(); ask(); });
calm.addEventListener('change', ask);
document.fonts.ready.then(() => { measure(); ask(); });
measure(); now = wanted(); choose();

const copied = document.querySelector('.copied');
document.querySelector('.copy').addEventListener('click', async () => {
  const mail = document.querySelector('.mail');
  try { await navigator.clipboard.writeText(mail.textContent); copied.textContent = 'Copied'; }
  catch { getSelection().selectAllChildren(mail); copied.textContent = 'Selected. Press Ctrl+C to copy.'; }
  setTimeout(() => { copied.textContent = ''; }, 4000);
});
