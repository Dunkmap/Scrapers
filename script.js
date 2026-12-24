// Marks the page as JS-enabled before it paints, so .reveal elements start hidden.
document.documentElement.classList.add('js');

// Colour theme: the visitor's saved choice, else their system setting. Set before
// paint so a dark page never flashes light. The nav gets a round toggle button.
(function () {
  const root = document.documentElement;
  let saved = null;
  try { saved = localStorage.getItem('theme'); } catch (e) {}
  const sys = window.matchMedia && matchMedia('(prefers-color-scheme: dark)');
  root.dataset.theme = saved || (sys && sys.matches ? 'dark' : 'light');
  if (sys && sys.addEventListener) sys.addEventListener('change', e => {
    let s = null; try { s = localStorage.getItem('theme'); } catch (_) {}
    if (!s) { root.dataset.theme = e.matches ? 'dark' : 'light'; label(); }
  });
  let btn;
  function label() {
    if (!btn) return;
    const dark = root.dataset.theme === 'dark';
    btn.setAttribute('aria-label', dark ? 'Switch to light theme' : 'Switch to dark theme');
    btn.setAttribute('aria-pressed', dark);
  }
  document.addEventListener('DOMContentLoaded', () => {
    const wrap = document.querySelector('nav .wrap');
    if (!wrap) return;
    btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'theme-toggle';
    btn.innerHTML = '<svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/></svg>' +
      '<svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';
    btn.addEventListener('click', () => {
      root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
      label();
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push({ event: 'theme_toggle', theme: root.dataset.theme });
    });
    wrap.appendChild(btn);
    label();
  });
})();

document.addEventListener('DOMContentLoaded', () => {
  const io = new IntersectionObserver(entries => entries.forEach(e => {
    if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
  }), { threshold: .12 });
  document.querySelectorAll('.reveal').forEach(el => io.observe(el));

  document.querySelectorAll('.card').forEach(card => card.addEventListener('pointermove', e => {
    const r = card.getBoundingClientRect();
    card.style.setProperty('--mx', (e.clientX - r.left) + 'px');
    card.style.setProperty('--my', (e.clientY - r.top) + 'px');
  }));

  // Sends each link click to Google Tag Manager as a "link_click" event, with the
  // card's product name, so GA4 can show which scrapers and extensions get clicked.
  // The same event also goes straight to GA4 through gtag.
  window.dataLayer = window.dataLayer || [];
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href]');
    if (!a) return;
    const card = a.closest('.card, .sc-card');
    const href = a.getAttribute('href');
    const params = {
      link_type: href.includes('apify.com') ? 'apify' : href.includes('chromewebstore') ? 'chrome_store'
        : href.startsWith('mailto:') ? 'email' : href.startsWith('#') ? 'in_page' : 'other',
      item_name: (card?.querySelector('h4, h3') || a).textContent.trim(),
      section: a.closest('section, header, footer, nav')?.id || a.closest('footer, nav')?.tagName.toLowerCase() || '',
      link_url: a.href
    };
    window.dataLayer.push({ event: 'link_click', ...params });
    if (typeof gtag === 'function') gtag('event', 'link_click', params);
  });
});

// Click-to-load YouTube Shorts.
// The page ships only a local poster image; the first press swaps in the
// privacy-enhanced (youtube-nocookie) player, already playing. Nothing
// reaches YouTube before that press.
document.addEventListener('click', e => {
  const btn = e.target.closest('.shortvid-play');
  if (!btn) return;
  const id = btn.dataset.yt;
  if (!id) return;
  const frame = document.createElement('iframe');
  frame.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(id) +
    '?autoplay=1&rel=0&playsinline=1';
  frame.title = btn.getAttribute('aria-label') || 'Video';
  frame.loading = 'lazy';
  frame.allow = 'accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; web-share';
  frame.referrerPolicy = 'strict-origin-when-cross-origin';
  frame.allowFullscreen = true;
  btn.replaceWith(frame);
});

// Article / How-to tabs. Swaps the body panel and the matching 'On this page'
// list, and opens the guide when the URL points at one of its sections.
document.addEventListener('DOMContentLoaded', function () {
  (function () {
      var tabs = [].slice.call(document.querySelectorAll('.tabbar [role="tab"]'));
      if (!tabs.length) return;
      var tocLists = {
        'panel-article': document.querySelector('[data-toc="article"]'),
        'panel-howto': document.querySelector('[data-toc="howto"]')
      };

      function select(tab, opts) {
        opts = opts || {};
        tabs.forEach(function (t) {
          var on = t === tab;
          var panel = document.getElementById(t.getAttribute('aria-controls'));
          t.setAttribute('aria-selected', on ? 'true' : 'false');
          t.tabIndex = on ? 0 : -1;
          if (panel) panel.hidden = !on;
          var list = tocLists[t.getAttribute('aria-controls')];
          if (list) list.hidden = !on;
        });
        if (opts.focus) tab.focus();
        if (opts.scroll) {
          var bar = document.querySelector('.tabbar');
          if (bar) bar.scrollIntoView({ block: 'start', behavior: 'smooth' });
        }
        document.dispatchEvent(new CustomEvent('tabchange'));
      }

      tabs.forEach(function (tab, i) {
        tab.addEventListener('click', function () {
          if (tab.getAttribute('aria-selected') === 'true') return;
          select(tab, { scroll: true });
          var slug = tab.id === 'tb-howto' ? '#how-to-use-it' : '#article';
          if (history.replaceState) history.replaceState(null, '', slug);
        });
        tab.addEventListener('keydown', function (e) {
          var next = null;
          if (e.key === 'ArrowRight') next = tabs[(i + 1) % tabs.length];
          else if (e.key === 'ArrowLeft') next = tabs[(i - 1 + tabs.length) % tabs.length];
          if (!next) return;
          e.preventDefault();
          select(next, { focus: true });
        });
      });

      // A link or a shared URL pointing into the guide opens the guide tab.
      function fromHash() {
        var h = location.hash;
        if (!h || h === '#article') return;
        var inHowto = h === '#how-to-use-it' ||
          (tocLists['panel-howto'] &&
           tocLists['panel-howto'].querySelector('a[href="' + h + '"]'));
        if (!inHowto) return;
        select(document.getElementById('tb-howto'));
        var target = h === '#how-to-use-it' ? null : document.querySelector(h);
        if (target) target.scrollIntoView({ block: 'start' });
      }
      window.addEventListener('hashchange', fromHash);
      fromHash();
    })();
});
