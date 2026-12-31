// playwright-cli run-code --filename=qa/check.js   (server on 9001)
async page => {
  const U = 'http://127.0.0.1:9001/', out = [], ok = (n, v, x = '') => out.push((v ? 'PASS ' : 'FAIL ') + n + (x !== '' ? ' ' + x : ''));
  const errors = []; page.on('pageerror', e => errors.push(e.message)); page.on('response', r => r.status() >= 400 && errors.push(r.status() + ' ' + r.url()));
  const frame = () => page.evaluate(() => +document.querySelector('canvas').dataset.frame);
  const go = async (y) => { await page.evaluate(v => scrollTo({ top: v, behavior: 'instant' }), y); await page.waitForTimeout(1100); };
  const at = (s) => page.evaluate(q => { const r = document.querySelector(q).getBoundingClientRect(); return r.top + scrollY + r.height / 2 - innerHeight / 2; }, s);
  const ready = () => page.waitForFunction(() => document.querySelector('.load').classList.contains('gone') && document.querySelector('canvas').dataset.frame !== undefined);
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await page.setViewportSize({ width: 1440, height: 810 }); await page.goto(U); await ready(); await page.waitForLoadState('networkidle');
  ok('starts with the name', await frame() === 0);
  const seen = []; for (const s of ['#look', '#move', '#run']) { await go(await at(s)); seen.push(await frame()); ok('text readable at ' + s, await page.evaluate(q => getComputedStyle(document.querySelector(q + '>div')).opacity === '1', s)); }
  ok('film moves forward with the text', seen.every((v, i) => !i || v > seen[i - 1]), seen.join(','));
  ok('ends on the last picture', seen[2] === 150);
  await go(0); ok('scrolling back brings the name back', await frame() === 0);
  await page.click('nav a[href="#work"]'); await page.waitForTimeout(2600); ok('menu link goes to the work', await page.evaluate(() => Math.abs(document.querySelector('#work').getBoundingClientRect().top) < 5));
  ok('menu turns light on the dark part', await page.evaluate(() => document.body.classList.contains('dark')));
  await page.evaluate(async () => { for (const i of document.images) { i.loading = 'eager'; await i.decode().catch(() => {}); } }); ok('all project pictures load', await page.evaluate(() => [...document.images].every(i => i.naturalWidth > 0)));
  ok('email link opens a message to the right address', await page.evaluate(() => document.querySelector('.mail').getAttribute('href') === 'mailto:' + document.querySelector('.mail').textContent && document.querySelector('.mail').textContent === 'huzaifakhandurrani@yahoo.com'));
  await page.context().grantPermissions(['clipboard-read', 'clipboard-write']).catch(() => {}); await page.click('nav a[href="#contact"]'); await page.waitForTimeout(2600); await page.click('.copy'); await page.waitForTimeout(200); ok('copy button answers', /Copied|Selected/.test(await page.evaluate(() => document.querySelector('.copied').textContent)));
  for (const w of [320, 390, 768, 1440, 1920]) { await page.setViewportSize({ width: w, height: 800 }); ok('address fits at ' + w, await page.evaluate(() => document.querySelector('.mail').getBoundingClientRect().right <= innerWidth && document.documentElement.scrollWidth <= innerWidth && document.querySelector('nav').getBoundingClientRect().left > document.querySelector('.logo').getBoundingClientRect().right)); }
  for (const [w, h] of [[360, 740], [390, 844], [768, 1024], [789, 889], [1000, 1000], [1024, 768], [1440, 810], [1920, 1080], [844, 390]]) {
    await page.setViewportSize({ width: w, height: h }); await page.goto(U); await ready(); let bad = '';
    for (const s of ['.hero', '#look', '#move', '#run']) { await go(await at(s)); const r = await page.evaluate(q => { const b = document.querySelector(q + '>div').getBoundingClientRect(); return { l: b.left, r: b.right, t: b.top, b: b.bottom, W: innerWidth, H: innerHeight, sw: document.documentElement.scrollWidth }; }, s); if (r.l < 0 || r.r > r.W + 1 || r.t < 56 || r.b > r.H || r.sw > r.W) bad += s + JSON.stringify(r); }
    ok('text fits at ' + w + 'x' + h, !bad, bad);
  }
  await page.setViewportSize({ width: 390, height: 844 }); await page.goto(U); await ready(); ok('phones get the phone pictures', await page.evaluate(() => performance.getEntriesByType('resource').some(r => r.name.includes('/seq/port/')) && !performance.getEntriesByType('resource').some(r => r.name.includes('/seq/land/'))));
  await page.emulateMedia({ reducedMotion: 'reduce' }); await page.setViewportSize({ width: 1440, height: 810 }); await page.goto(U); await ready(); const a = await at('.hero'), b = await at('#look'); await go(a + (b - a) * .3); ok('calm mode holds still between texts', await frame() === 0); await go(b); ok('calm mode still shows each step', await frame() === seen[0], await frame());
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  ok('no errors', errors.length === 0, errors.slice(0, 3).join(' | '));
  return out.join('\n');
}
