// Scroll showcase (#shop). The cards are in the HTML already; this adds the option
// chips, the quantity stepper with a live cost estimate, and the sticky stage that
// follows whichever card is in the middle of the screen.
document.addEventListener('DOMContentLoaded', () => {
  const dataEl = document.getElementById('sc-data');
  const list = document.getElementById('sc-cards');
  if (!dataEl || !list) return;
  const ACTORS = JSON.parse(dataEl.textContent);
  const cards = [...list.querySelectorAll('.sc-card')];
  const QTY = [100, 1000, 5000, 10000, 50000, 100000];
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const money = v => v === 0 ? '$0' : v < 0.1 ? '$' + v.toFixed(3) : '$' + v.toFixed(2);
  const state = ACTORS.map(a => ({ chip: 0, q: a.q0 ?? 1 }));
  const per = (a, s) => a.chips[s.chip].p ?? a.price;
  const sampleOf = (a, s) => a.samples[a.chips[s.chip].s || '*'] || a.samples['*'];
  const table = sm => ({
    head: '<tr>' + sm.cols.map(c => `<th>${esc(c)}</th>`).join('') + '</tr>',
    body: sm.rows.map(r => '<tr>' + r.map((v, i) => `<td title="${esc(v)}">${sm.cols[i] === 'color'
      ? `<span class="sc-sw" style="background:${esc(v)}"></span>` : ''}${esc(v)}</td>`).join('') + '</tr>').join('')
  });
  let active = 0;

  function refresh(i) {
    const a = ACTORS[i], s = state[i], el = cards[i];
    const qs = a.qty || QTY, n = qs[s.q], p = per(a, s);
    el.querySelector('[data-k=rate]').textContent = money(p * 1000);
    el.querySelector('[data-k=qty]').textContent = n.toLocaleString('en-US') + ' ' + a.unit;
    el.querySelector('[data-k=cost]').textContent = money(n * p + a.start);
    const [minus, plus] = el.querySelectorAll('.sc-stepper button');
    minus.disabled = s.q === 0; plus.disabled = s.q === qs.length - 1;
    el.querySelectorAll('.sc-chip').forEach((b, j) => { b.setAttribute('aria-checked', j === s.chip); b.tabIndex = j === s.chip ? 0 : -1; });
    const t = table(sampleOf(a, s));
    el.querySelector('.sc-visual thead').innerHTML = t.head;
    el.querySelector('.sc-visual tbody').innerHTML = t.body;
    if (i === active) paint(false);
  }

  list.addEventListener('click', e => {
    const card = e.target.closest('.sc-card'); if (!card) return;
    const i = cards.indexOf(card), s = state[i], qs = ACTORS[i].qty || QTY;
    const chip = e.target.closest('.sc-chip'), step = e.target.closest('.sc-stepper button');
    if (chip) { s.chip = +chip.dataset.j; refresh(i); return; }
    if (step) { s.q = Math.max(0, Math.min(qs.length - 1, s.q + +step.dataset.d)); refresh(i); return; }
    // anywhere else on the card (not a control, link or selected text) opens its article;
    // clicking the title link keeps the click tracking in script.js
    if (e.target.closest('a, button, .sc-ctrl') || String(getSelection())) return;
    card.querySelector('.sc-title').click();
  });
  list.addEventListener('keydown', e => {
    const chip = e.target.closest('.sc-chip'); if (!chip) return;
    const d = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key]; if (!d) return;
    e.preventDefault();
    const i = cards.indexOf(chip.closest('.sc-card')), n = ACTORS[i].chips.length;
    state[i].chip = (state[i].chip + d + n) % n; refresh(i);
    cards[i].querySelectorAll('.sc-chip')[state[i].chip].focus();
  });

  // sticky stage (desktop only; hidden by CSS below 900px)
  const tile = document.getElementById('sc-tile'), logo = document.getElementById('sc-logo');
  const mini = document.getElementById('sc-mini'), dots = document.getElementById('sc-dots');
  dots.innerHTML = ACTORS.map(() => '<span></span>').join('');
  tile.addEventListener('click', () => cards[active].querySelector('.sc-title').click());
  function paint(swap) {
    const a = ACTORS[active], s = state[active];
    tile.style.setProperty('--t', `var(--${a.tint})`);
    document.getElementById('sc-pill').innerHTML = `${esc(a.chipLabel)} · <b>${esc(a.chips[s.chip].t)}</b>`;
    document.getElementById('sc-count').textContent = String(active + 1).padStart(2, '0') + ' / ' + String(ACTORS.length).padStart(2, '0');
    document.getElementById('sc-tag').textContent = a.title;
    [...dots.children].forEach((d, j) => d.classList.toggle('on', j === active));
    const t = table(sampleOf(a, s));
    const apply = () => { mini.querySelector('thead').innerHTML = t.head; mini.querySelector('tbody').innerHTML = t.body; mini.classList.remove('swap'); };
    if (!swap) { logo.src = `images/${a.logo}.webp`; apply(); return; }
    logo.classList.add('out'); mini.classList.add('swap');
    setTimeout(() => { logo.src = `images/${a.logo}.webp`; logo.classList.remove('out'); apply(); }, 260);
  }

  const io = new IntersectionObserver(es => es.forEach(en => {
    if (!en.isIntersecting) return;
    const i = cards.indexOf(en.target);
    cards.forEach(c => c.classList.toggle('on', c === en.target));
    if (i !== active) { active = i; paint(true); }
  }), { rootMargin: '-48% 0px -48% 0px' });
  const reveal = new IntersectionObserver(es => es.forEach(en => {
    if (en.isIntersecting) { en.target.classList.add('in'); reveal.unobserve(en.target); }
  }), { threshold: .12 });
  cards.forEach(c => { io.observe(c); reveal.observe(c); });

  ACTORS.forEach((_, i) => refresh(i));
  cards[0].classList.add('on');
  paint(false);
});
