// Active nav link, scroll-tracked table of contents, saved checklist.
(function () {
  // Active link in the menu
  const here = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav a').forEach(a => {
    if (a.getAttribute('href') === here) a.setAttribute('aria-current', 'page');
  });
  const cur = document.querySelector('.nav a[aria-current="page"]');
  if (cur) cur.scrollIntoView({ block: 'nearest', inline: 'center' });

  // Table of contents: highlight the visible section
  const links = [...document.querySelectorAll('.toc a[href^="#"]')];
  if (links.length && 'IntersectionObserver' in window) {
    const map = new Map(links.map(a => [a.getAttribute('href').slice(1), a]));
    const io = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          links.forEach(l => l.classList.remove('active'));
          const a = map.get(e.target.id); if (a) a.classList.add('active');
        }
      });
    }, { rootMargin: '-20% 0px -70% 0px' });
    map.forEach((_, id) => { const el = document.getElementById(id); if (el) io.observe(el); });
  }

  // Checklist (Revision page)
  const boxes = [...document.querySelectorAll('.check input[type=checkbox]')];
  if (boxes.length) {
    const KEY = 'ms-revision-checklist';
    let saved = {};
    try { saved = JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) {}
    const bar = document.querySelector('#check-progress > i');
    const meta = document.querySelector('#check-meta');
    const update = () => {
      const done = boxes.filter(b => b.checked).length;
      if (bar) bar.style.width = (100 * done / boxes.length) + '%';
      if (meta) meta.textContent = done + ' / ' + boxes.length + ' concepts mastered';
    };
    boxes.forEach((b, i) => {
      const id = b.id || ('c' + i);
      b.checked = !!saved[id];
      b.addEventListener('change', () => {
        saved[id] = b.checked;
        try { localStorage.setItem(KEY, JSON.stringify(saved)); } catch (e) {}
        update();
      });
    });
    const reset = document.querySelector('#check-reset');
    if (reset) {
      let armed = false;
      reset.addEventListener('click', () => {
        if (!armed) { armed = true; reset.textContent = 'Confirm reset'; return; }
        boxes.forEach(b => b.checked = false); saved = {};
        try { localStorage.removeItem(KEY); } catch (e) {}
        armed = false; reset.textContent = 'Untick all'; update();
      });
      document.addEventListener('click', e => { if (e.target !== reset && armed) { armed = false; reset.textContent = 'Untick all'; } });
    }
    update();
  }
})();

// Videos: only one plays at a time
(function () {
  const vids = [...document.querySelectorAll('video')];
  vids.forEach(v => v.addEventListener('play', () => vids.forEach(o => { if (o !== v) o.pause(); })));
})();
