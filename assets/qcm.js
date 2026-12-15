// Moteur du QCM : filtre par thème, mélange, correction immédiate, revue des erreurs.
(function () {
  const ALL = window.QCM || [];
  const THEMES = [
    ['ALL', 'Tout'], ['S1', 'Session 1'], ['S2', 'Session 2'], ['S3', 'Session 3'], ['S4', 'Session 4'], ['MS', 'Règles']
  ];
  const LABEL = Object.fromEntries(THEMES);
  const $ = id => document.getElementById(id);
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

  let theme = 'ALL', count = 10, deck = [], i = 0, answers = [], locked = false;

  // Filtres
  const segS = $('seg-session');
  segS.innerHTML = THEMES.map(([k, l]) => {
    const n = k === 'ALL' ? ALL.length : ALL.filter(q => q.s === k).length;
    return `<button type="button" data-k="${k}" aria-pressed="${k === theme}">${l}<span class="c">${n}</span></button>`;
  }).join('');
  const press = (group, btn) => group.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b === btn));
  segS.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; theme = b.dataset.k; press(segS, b); });
  const segC = $('seg-count');
  segC.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; count = +b.dataset.n; press(segC, b); });

  function show(id) { ['q-start', 'q-play', 'q-end'].forEach(s => $(s).hidden = s !== id); window.scrollTo({ top: 0 }); }

  function start(list) {
    deck = list.map(q => {
      const order = shuffle(q.o.map((_, k) => k));
      return { ...q, o: order.map(k => q.o[k]), a: order.indexOf(q.a) };
    });
    i = 0; answers = [];
    show('q-play'); render();
  }

  function render() {
    const q = deck[i]; locked = false;
    $('q-pos').textContent = `Question ${i + 1} / ${deck.length}`;
    $('q-tag').textContent = LABEL[q.s];
    $('q-bar').style.width = (100 * i / deck.length) + '%';
    $('q-text').textContent = q.q;
    $('q-explain').innerHTML = '';
    $('btn-next').hidden = true;
    $('q-opts').innerHTML = q.o.map((t, k) =>
      `<button type="button" class="opt" data-k="${k}"><span class="l">${'ABCD'[k]}</span><span>${esc(t)}</span><span class="st"></span></button>`).join('');
    $('q-opts').querySelector('.opt').focus({ preventScroll: true });
  }

  function choose(k) {
    if (locked) return; locked = true;
    const q = deck[i], ok = k === q.a;
    answers.push({ q, k, ok });
    $('q-opts').querySelectorAll('.opt').forEach((b, n) => {
      b.disabled = true;
      if (n === q.a) { b.classList.add('correct'); b.querySelector('.st').textContent = 'Bonne réponse'; }
      else if (n === k) { b.classList.add('wrong'); b.querySelector('.st').textContent = 'Votre réponse'; }
    });
    $('q-explain').innerHTML = `<div class="callout ${ok ? 'ok' : 'warn'}"><span class="label">${ok ? 'Correct' : 'Incorrect'}</span>${esc(q.e)}</div>`;
    const next = $('btn-next');
    next.textContent = i + 1 < deck.length ? 'Question suivante' : 'Voir le résultat';
    next.hidden = false; next.focus({ preventScroll: true });
  }

  function next() { if (!locked) return; i++; if (i < deck.length) render(); else end(); }

  function end() {
    const good = answers.filter(a => a.ok).length, n = answers.length;
    const pct = n ? Math.round(100 * good / n) : 0;
    $('r-score').textContent = `${good} / ${n}`;
    $('r-msg').textContent = !n ? 'Aucune réponse.' : pct >= 80 ? `${pct} % de bonnes réponses. Solide.` : pct >= 50 ? `${pct} % de bonnes réponses. Revoyez les questions ci-dessous.` : `${pct} % de bonnes réponses. Relisez les fiches puis refaites vos erreurs.`;
    const wrong = answers.filter(a => !a.ok);
    $('btn-retry-wrong').hidden = !wrong.length;
    $('r-review').innerHTML = wrong.length
      ? '<h2>À revoir</h2>' + wrong.map(a => `<div class="review-item"><p><strong>${esc(a.q.q)}</strong></p><p class="small ans-ko">Votre réponse : ${esc(a.q.o[a.k])}</p><p class="small ans-ok">Bonne réponse : ${esc(a.q.o[a.q.a])}</p><p class="small">${esc(a.q.e)}</p></div>`).join('')
      : (n ? '<div class="callout ok"><span class="label">Sans faute</span>Aucune erreur sur cette série.</div>' : '');
    show('q-end');
  }

  $('q-opts').addEventListener('click', e => { const b = e.target.closest('.opt'); if (b) choose(+b.dataset.k); });
  $('btn-next').addEventListener('click', next);
  $('btn-quit').addEventListener('click', end);
  $('btn-start').addEventListener('click', () => {
    let pool = theme === 'ALL' ? ALL : ALL.filter(q => q.s === theme);
    pool = shuffle(pool);
    start(count ? pool.slice(0, count) : pool);
  });
  $('btn-again').addEventListener('click', () => show('q-start'));
  $('btn-retry-wrong').addEventListener('click', () => {
    const src = answers.filter(a => !a.ok).map(a => ALL.find(x => x.q === a.q.q));
    start(shuffle(src));
  });

  document.addEventListener('keydown', e => {
    if ($('q-play').hidden || e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key.toLowerCase();
    const idx = 'abcd'.indexOf(k) >= 0 ? 'abcd'.indexOf(k) : '1234'.indexOf(k);
    if (idx >= 0 && !locked && idx < deck[i].o.length) { e.preventDefault(); choose(idx); }
    else if (k === 'enter' && locked && document.activeElement !== $('btn-next')) { e.preventDefault(); next(); }
  });
})();
