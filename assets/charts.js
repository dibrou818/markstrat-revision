// Small, dependency-free SVG charts for the revision site.
// Usage: <figure class="chart" data-chart="key"></figure> or <div class="stats" data-stats="key"></div>
(function () {
  'use strict';

  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const fmt = (v, d = 0) => Number(v).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
  const f1 = v => v.toFixed(1);

  function niceTicks(min, max, n) {
    const span = max - min || 1;
    const raw = span / (n || 4);
    const mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const r = raw / mag;
    const step = (r <= 1 ? 1 : r <= 2 ? 2 : r <= 2.5 ? 2.5 : r <= 5 ? 5 : 10) * mag;
    const lo = Math.floor(min / step) * step, hi = Math.ceil(max / step) * step;
    const out = [];
    for (let v = lo; v <= hi + step / 2; v += step) out.push(+v.toFixed(10));
    return out;
  }

  const arrow = dir => `<svg class="ar" viewBox="0 0 10 10" aria-hidden="true"><path d="${dir === 'down' ? 'M1 2h8L5 9z' : 'M5 1l4 7H1z'}" fill="currentColor"/></svg>`;

  // ---------- Data (from the course slides, the handbook and the MOZAIK reports) ----------
  const P = ['P0', 'P1', 'P2', 'P3', 'P4'];
  const MOZ = {
    spi: [600, 988, 1269, 1101, 914],
    ebt: [16.2, 43.7, 65.1, 55.0, 38.6],
    share: [22.6, 30.0, 30.9, 24.7, 17.2],
    eco: [200, 208, 206, 186, 198]
  };

  const CHARTS = {
    'mozaik-spi': {
      type: 'line',
      title: 'Your firm MOZAIK · Share Price Index',
      big: '914',
      delta: { dir: 'up', tone: 'up', text: '+314 (+52.3%)', muted: 'since P0' },
      x: P,
      series: [{ name: 'SPI', values: MOZ.spi, color: 'var(--s1)' }],
      fmt: v => fmt(v),
      labels: [{ i: 2, text: 'Peak 1,269' }],
      height: 220,
      note: 'SPI = (FPI + eco-score) / 2. The fall after P2 is the “think long term” lesson: MOVE was never modified while the ideal points moved.',
      aria: 'Line chart of the MOZAIK SPI from P0 to P4: 600, 988, 1,269, 1,101, 914.',
      table: { head: ['Period', 'SPI'], rows: P.map((p, i) => [p, fmt(MOZ.spi[i])]) }
    },

    'eval': {
      type: 'seg',
      title: 'How the course is graded',
      items: [
        { name: 'Exam', v: 30, color: 'var(--s1)' },
        { name: 'Markstrat firm performance', v: 25, color: 'var(--s2)' },
        { name: 'Final presentation', v: 25, color: 'var(--s3)' },
        { name: 'Participation', v: 10, color: 'var(--s4)' },
        { name: 'MCQ (MCQ1 + MCQ2)', v: 10, color: 'var(--s5)' }
      ],
      unit: '%',
      aria: 'Grading: exam 30%, Markstrat firm performance 25%, final presentation 25%, participation 10%, MCQ 10%.',
      table: { head: ['Component', 'Weight'], rows: [['Exam', '30%'], ['Markstrat firm performance', '25%'], ['Final presentation (15 min)', '25%'], ['Participation', '10%'], ['MCQ (MCQ1 in session 3, MCQ2 in session 4)', '10%']] }
    },

    'bcg': {
      type: 'bubble',
      title: 'BCG matrix · growth-share',
      sets: [
        {
          key: 'm7', label: 'Exercise · team M, P7', cut: 6.5,
          brands: [
            { name: 'MOVE', seg: 'Millennials', rms: 4.92, g: 7.1, c: 45234, color: 'var(--s1)' },
            { name: 'MOST', seg: 'Gen-Z', rms: 0.42, g: 12.2, c: 11634, color: 'var(--s2)' },
            { name: 'MOOD', seg: 'Professionals', rms: 0.56, g: -8.2, c: 10455, color: 'var(--s3)' }
          ],
          note: 'Growth cut-off = total market growth P8 (+6.5%). MOVE carries ≈ 67% of the contribution: an unbalanced portfolio.'
        },
        {
          key: 'mz2', label: 'Your game · MOZAIK, P2', cut: 16.3,
          brands: [
            { name: 'MOVE', seg: 'Gen-X', rms: 3.16, g: 18.4, c: 57514, color: 'var(--s1)' },
            { name: 'MOST', seg: 'Gen-Z', rms: 0.78, g: 18.4, c: 8648, color: 'var(--s2)' }
          ],
          note: 'Growth cut-off = total market growth P2→P3 (+16.3%). MOVE is a star, MOST a question mark: no cash cow yet.'
        }
      ],
      aria: 'Bubble chart of the BCG matrix: relative market share on a reversed log axis, segment growth on the vertical axis, bubble size = contribution.'
    },

    'contrib': {
      type: 'hbar',
      title: 'Unit contribution by channel',
      sub: 'Recommended retail price $400 · transfer cost $123',
      items: [
        { name: 'Specialty stores', v: 117 },
        { name: 'Mass merchandisers', v: 129 },
        { name: 'Pure online', v: 143 },
        { name: 'eStore', v: 197, hl: true }
      ],
      highlight: true,
      fmt: v => '$' + fmt(v),
      aria: 'Unit contribution by channel: specialty $117, mass merchandisers $129, pure online $143, eStore $197.',
      table: { head: ['Channel', 'Unit contribution'], rows: [['Specialty stores', '$117'], ['Mass merchandisers', '$129'], ['Pure online', '$143'], ['eStore', '$197']] }
    },

    'funnel': {
      type: 'hbar',
      title: 'Purchase funnel · SOFT example',
      sub: 'Share of the segment at each stage',
      items: [
        { name: 'Awareness', v: 55 }, { name: 'Consideration', v: 31 }, { name: 'Preference', v: 23 },
        { name: 'Purchase intention', v: 18 }, { name: 'Market share', v: 17 }, { name: 'Loyalty', v: 4 }, { name: 'Advocacy', v: 1 }
      ],
      max: 100, track: true,
      fmt: v => v + '%',
      aria: 'Purchase funnel for SOFT: awareness 55%, consideration 31%, preference 23%, purchase intention 18%, market share 17%, loyalty 4%, advocacy 1%.',
      table: { head: ['Stage', 'Share'], rows: [['Awareness', '55%'], ['Consideration', '31%'], ['Preference', '23%'], ['Purchase intention', '18%'], ['Market share', '17%'], ['Loyalty', '4%'], ['Advocacy', '1%']] }
    },

    'experience': {
      type: 'line',
      title: 'Experience curve · transfer cost',
      big: '$92',
      delta: { dir: 'down', tone: 'up', text: '−$58 (−39%)', muted: 'from 100K to 800K units' },
      x: ['100K', '200K', '400K', '600K', '800K'],
      xNum: [100, 200, 400, 600, 800],
      series: [{ name: 'Transfer cost', values: [150, 127, 108, 100, 92], color: 'var(--s1)' }],
      fmt: v => '$' + fmt(v),
      yMin: 80,
      labels: [{ i: 1, text: '−15%', pos: 'ne' }, { i: 2, text: '−15%', pos: 'ne' }, { i: 4, text: '−15%', pos: 'ne' }],
      height: 220,
      note: 'Each doubling of cumulative production cuts the cost by about 15%. A cost-reduction R&D project starts a new, lower curve.',
      aria: 'Line chart of transfer cost against cumulative production: $150 at 100K, $127 at 200K, $108 at 400K, $100 at 600K, $92 at 800K.',
      table: { head: ['Cumulative production', 'Transfer cost'], rows: [['100,000', '$150'], ['200,000', '≈ $127'], ['400,000', '≈ $108'], ['600,000', '≈ $100'], ['800,000', '≈ $92']] }
    },

    'perceptual': {
      type: 'pmap',
      title: 'Perceptual objective on the MDS map',
      xName: 'Economy', yName: 'Performance',
      from: { x: 5, y: 5, name: 'Perceived today' },
      to: { x: 12, y: 11, name: 'Objective (Professionals)' },
      aria: 'MDS map from −20 to +20 on Economy and Performance: the brand is perceived at (5, 5) and the perceptual objective is (12, 11).',
      note: 'Advertising moves the perception (small steps, immediate). If the product itself must change, use R&D.'
    },

    'eco-bonus': {
      type: 'line',
      title: 'Eco-bonus and eco-malus (default scale)',
      sub: 'Not announced in advance · $M per period',
      xTicks: [0, 100, 200, 300, 400, 500, 600, 700],
      xDomain: [0, 700],
      yMin: -10, yMax: 10, yTicks: 4, areaBase: 0,
      series: [
        { name: 'Malus', xs: [0, 200], values: [-10, 0], color: 'var(--down)', area: true },
        { name: 'No effect', xs: [200, 400], values: [0, 0], color: 'var(--fg-3)' },
        { name: 'Bonus', xs: [400, 600, 700], values: [0, 10, 10], color: 'var(--up)', area: true }
      ],
      fmt: v => (v > 0 ? '+$' : v < 0 ? '−$' : '$') + fmt(Math.abs(v), Number.isInteger(v) ? 0 : 1) + 'M',
      marks: [
        { x: 186, y: -0.7, text: 'MOZAIK P3 · 186', tip: '<b>MOZAIK P3</b><br>Eco-score 186 → small malus' },
        { x: 500, y: 5, text: '500 → +$5M', tip: '<b>Eco-score 500</b><br>Bonus ≈ $5M' }
      ],
      height: 220,
      legend: true,
      aria: 'Eco-bonus and malus by firm eco-score: malus from $10M at 0 down to nothing at 200, no effect from 200 to 399, bonus from 400 rising to $10M at 600.',
      table: { head: ['Firm eco-score', 'Effect'], rows: [['0', '−$10M malus'], ['100', '−$5M malus'], ['200–399', 'none'], ['500', '+$5M bonus'], ['600+', '+$10M bonus']] }
    }
  };

  const STATS = {
    'mozaik': [
      { title: 'SPI', big: '914', delta: { dir: 'down', tone: 'down', text: '−187', muted: 'vs P3' }, values: MOZ.spi, fmt: v => fmt(v) },
      { title: 'EBT', big: '$38.6M', delta: { dir: 'down', tone: 'down', text: '−$16.4M', muted: 'vs P3' }, values: MOZ.ebt, fmt: v => '$' + fmt(v, 1) + 'M' },
      { title: 'Unit market share', big: '17.2%', delta: { dir: 'down', tone: 'down', text: '−7.5 pts', muted: 'vs P3' }, values: MOZ.share, fmt: v => fmt(v, 1) + '%' },
      { title: 'Eco-score', big: '198', delta: { dir: 'up', tone: 'up', text: '+12', muted: 'still < 200' }, values: MOZ.eco, fmt: v => fmt(v) }
    ]
  };

  // ---------- Frame ----------
  function head(cfg, extra) {
    let h = '<div class="c-head"><div class="c-hl">';
    if (cfg.title) h += `<p class="c-title">${esc(cfg.title)}</p>`;
    if (cfg.big != null) h += `<div class="c-big">${esc(cfg.big)}</div>`;
    if (cfg.delta) {
      const d = cfg.delta;
      h += `<div class="c-delta ${d.tone || d.dir}">${arrow(d.dir)}<span>${esc(d.text)}</span>${d.muted ? `<span class="muted">${esc(d.muted)}</span>` : ''}</div>`;
    }
    if (cfg.sub) h += `<p class="c-sub">${esc(cfg.sub)}</p>`;
    h += '</div>' + (extra || '') + '</div>';
    return h;
  }

  function dataTable(t) {
    if (!t) return '';
    return `<details class="c-data"><summary>Show the data</summary><div class="table-wrap"><table><thead><tr>${t.head.map((c, i) => `<th${i ? ' class="r"' : ''}>${esc(c)}</th>`).join('')}</tr></thead><tbody>${t.rows.map(r => `<tr>${r.map((c, i) => `<td${i ? ' class="r"' : ''}>${esc(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div></details>`;
  }

  function legend(items) {
    return `<div class="legend">${items.map(it => `<span><i style="background:${it.color}"></i>${esc(it.name)}${it.value != null ? ` <b>${esc(it.value)}</b>` : ''}</span>`).join('')}</div>`;
  }

  function makeTip(fig) {
    const tip = document.createElement('div');
    tip.className = 'tip'; tip.setAttribute('aria-hidden', 'true');
    fig.appendChild(tip);
    return {
      show(plot, x, y, html) {
        tip.innerHTML = html;
        const fr = fig.getBoundingClientRect(), pr = plot.getBoundingClientRect();
        let left = pr.left - fr.left + x;
        const tw = tip.offsetWidth;
        left = Math.max(tw / 2 + 6, Math.min(fr.width - tw / 2 - 6, left));
        tip.style.left = left + 'px';
        tip.style.top = (pr.top - fr.top + y) + 'px';
        tip.classList.add('on');
      },
      hide() { tip.classList.remove('on'); }
    };
  }

  // ---------- Line ----------
  function line(plot, cfg, w, tip) {
    const sm = !!cfg.spark;
    const H = cfg.height || (sm ? 48 : 220);
    const pad = sm ? { l: 4, r: 6, t: 6, b: 6 } : { l: cfg.padL || 46, r: 16, t: 18, b: 30 };
    const shared = !cfg.series.some(s => s.xs);
    const xsOf = s => s.xs || cfg.xNum || s.values.map((_, i) => i);
    const allY = cfg.series.flatMap(s => s.values);
    let ymin = cfg.yMin != null ? cfg.yMin : Math.min(...allY);
    let ymax = cfg.yMax != null ? cfg.yMax : Math.max(...allY);
    let ticks = null;
    if (!sm) {
      ticks = niceTicks(ymin, ymax, cfg.yTicks || 4);
      ymin = Math.min(ymin, ticks[0]); ymax = Math.max(ymax, ticks[ticks.length - 1]);
    } else {
      const p = (ymax - ymin) * 0.15 || 1; ymin -= p; ymax += p;
    }
    const allX = cfg.series.flatMap(xsOf);
    const x0 = cfg.xDomain ? cfg.xDomain[0] : Math.min(...allX);
    const x1 = cfg.xDomain ? cfg.xDomain[1] : Math.max(...allX);
    const X = v => pad.l + (x1 === x0 ? 0.5 : (v - x0) / (x1 - x0)) * (w - pad.l - pad.r);
    const Y = v => pad.t + (1 - (v - ymin) / (ymax - ymin)) * (H - pad.t - pad.b);
    const yf = cfg.fmt || (v => fmt(v));

    let s = `<svg viewBox="0 0 ${w} ${H}" width="${w}" height="${H}" role="img" aria-label="${esc(cfg.aria || cfg.title || '')}">`;
    if (ticks) {
      ticks.forEach(t => {
        const strong = cfg.areaBase === t && t !== ticks[0];
        s += `<line x1="${pad.l}" x2="${w - pad.r}" y1="${f1(Y(t))}" y2="${f1(Y(t))}" style="stroke:${strong ? 'var(--fg-3)' : 'var(--grid)'}" stroke-width="1"/>`;
        s += `<text x="${pad.l - 10}" y="${f1(Y(t) + 4)}" text-anchor="end">${esc(yf(t))}</text>`;
      });
    }
    if (!sm) {
      if (cfg.xTicks) {
        cfg.xTicks.forEach(t => { s += `<text x="${f1(X(t))}" y="${H - 8}" text-anchor="middle">${esc(cfg.xFmt ? cfg.xFmt(t) : t)}</text>`; });
      } else if (cfg.x) {
        const xs = cfg.xNum || cfg.x.map((_, i) => i);
        let lastRight = -Infinity;
        const n = cfg.x.length;
        const lastLeft = X(xs[n - 1]) - cfg.x[n - 1].length * 3.6;
        cfg.x.forEach((lab, i) => {
          const half = lab.length * 3.6, x = X(xs[i]);
          if (i < n - 1 && (x - half < lastRight + 8 || x + half > lastLeft - 8)) return;
          lastRight = x + half;
          s += `<text x="${f1(x)}" y="${H - 8}" text-anchor="middle">${esc(lab)}</text>`;
        });
      }
    }
    // areas
    cfg.series.forEach(se => {
      if (!(se.area || (cfg.series.length === 1 && cfg.area !== false))) return;
      const xs = xsOf(se);
      const pts = se.values.map((v, i) => [X(xs[i]), Y(v)]);
      const base = Y(Math.max(ymin, Math.min(ymax, cfg.areaBase != null ? cfg.areaBase : ymin)));
      s += `<path d="M${pts.map(p => f1(p[0]) + ' ' + f1(p[1])).join('L')}L${f1(pts[pts.length - 1][0])} ${f1(base)}L${f1(pts[0][0])} ${f1(base)}Z" style="fill:${se.color};opacity:${sm ? 0.12 : 0.1}"/>`;
    });
    // lines + markers
    cfg.series.forEach(se => {
      const xs = xsOf(se);
      const pts = se.values.map((v, i) => [X(xs[i]), Y(v)]);
      s += `<path d="M${pts.map(p => f1(p[0]) + ' ' + f1(p[1])).join('L')}" fill="none" style="stroke:${se.color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
      if (!sm && shared) pts.forEach(p => { s += `<circle cx="${f1(p[0])}" cy="${f1(p[1])}" r="4" style="fill:${se.color};stroke:var(--card)" stroke-width="2"/>`; });
      if (sm) { const p = pts[pts.length - 1]; s += `<circle cx="${f1(p[0])}" cy="${f1(p[1])}" r="3.5" style="fill:${se.color};stroke:var(--card)" stroke-width="2"/>`; }
    });
    // selective direct labels
    (cfg.labels || []).forEach(l => {
      const se = cfg.series[0], xs = xsOf(se);
      const x = X(xs[l.i]), y = Y(se.values[l.i]);
      if (l.pos === 'ne') {
        const end = x > w - 50;
        s += `<text class="strong" x="${f1(end ? x - 4 : x + 8)}" y="${f1(y - 12)}" text-anchor="${end ? 'end' : 'start'}">${esc(l.text)}</text>`;
      } else {
        const anchor = x > w - 50 ? 'end' : x < pad.l + 30 ? 'start' : 'middle';
        s += `<text class="strong" x="${f1(x)}" y="${f1(y - 12)}" text-anchor="${anchor}">${esc(l.text)}</text>`;
      }
    });
    // annotated marks
    (cfg.marks || []).forEach((m, k) => {
      const x = X(m.x), y = Y(m.y);
      s += `<circle cx="${f1(x)}" cy="${f1(y)}" r="5" style="fill:var(--fg);stroke:var(--card)" stroke-width="2"/>`;
      const below = m.y <= 0;
      const anchor = x > w - 90 ? 'end' : x < pad.l + 60 ? 'start' : 'middle';
      s += `<text class="strong" x="${f1(x)}" y="${f1(below ? y + 20 : y - 12)}" text-anchor="${anchor}">${esc(m.text)}</text>`;
      s += `<circle class="hit" data-k="${k}" cx="${f1(x)}" cy="${f1(y)}" r="16" fill="transparent"/>`;
    });
    // hover layer
    if (shared) {
      s += `<g class="hov" style="display:none"><line y1="${pad.t}" y2="${H - pad.b}" style="stroke:var(--fg-3)" stroke-width="1"/>${cfg.series.map(se => `<circle r="${sm ? 4 : 5.5}" style="fill:${se.color};stroke:var(--card)" stroke-width="2"/>`).join('')}</g>`;
      s += `<rect class="ov" x="${pad.l}" y="0" width="${Math.max(0, w - pad.l - pad.r)}" height="${H}" fill="transparent"/>`;
    }
    s += '</svg>';
    plot.innerHTML = s;

    const svg = plot.querySelector('svg');
    if (shared) {
      const g = svg.querySelector('.hov'), ln = g.querySelector('line'), dots = g.querySelectorAll('circle');
      const xs = cfg.xNum || cfg.series[0].values.map((_, i) => i);
      const labels = cfg.x || P;
      const move = e => {
        const r = svg.getBoundingClientRect();
        const px = (e.clientX - r.left) * (w / r.width);
        let best = 0;
        xs.forEach((v, i) => { if (Math.abs(X(v) - px) < Math.abs(X(xs[best]) - px)) best = i; });
        const cx = X(xs[best]);
        g.style.display = '';
        ln.setAttribute('x1', cx); ln.setAttribute('x2', cx);
        cfg.series.forEach((se, j) => { dots[j].setAttribute('cx', cx); dots[j].setAttribute('cy', Y(se.values[best])); });
        const topY = Math.min(...cfg.series.map(se => Y(se.values[best])));
        const k = r.width / w;
        tip.show(plot, cx * k, topY * k, `<b>${esc(labels[best])}</b>${cfg.series.map(se => `<br>${esc(se.name)}: ${esc(yf(se.values[best]))}`).join('')}`);
      };
      const ov = svg.querySelector('.ov');
      ov.addEventListener('pointermove', move);
      ov.addEventListener('pointerdown', move);
      ov.addEventListener('pointerleave', () => { g.style.display = 'none'; tip.hide(); });
    }
    svg.querySelectorAll('.hit').forEach(c => {
      const m = cfg.marks[+c.dataset.k];
      const on = () => { const r = svg.getBoundingClientRect(), k = r.width / w; tip.show(plot, X(m.x) * k, (Y(m.y) - 6) * k, m.tip); };
      c.addEventListener('pointerenter', on); c.addEventListener('pointerdown', on);
      c.addEventListener('pointerleave', () => tip.hide());
    });
  }

  // ---------- Horizontal bars ----------
  function barPath(x, y, len, h, r) {
    r = Math.min(r, len, h / 2);
    return `M${f1(x)} ${f1(y)}h${f1(len - r)}a${r} ${r} 0 0 1 ${r} ${r}v${f1(h - 2 * r)}a${r} ${r} 0 0 1 ${-r} ${r}h${f1(-(len - r))}Z`;
  }
  function hbar(plot, cfg, w, tip) {
    const rowH = 38, bh = 20;
    const lab = Math.min(150, Math.round(w * 0.38)), valW = 56;
    const H = cfg.items.length * rowH;
    const max = cfg.max || Math.max(...cfg.items.map(i => i.v));
    const bw = Math.max(20, w - lab - valW);
    const vf = cfg.fmt || (v => fmt(v));
    let s = `<svg viewBox="0 0 ${w} ${H}" width="${w}" height="${H}" role="img" aria-label="${esc(cfg.aria || cfg.title)}">`;
    cfg.items.forEach((it, i) => {
      const y = i * rowH + (rowH - bh) / 2;
      const len = Math.max(3, it.v / max * bw);
      const color = cfg.highlight ? (it.hl ? 'var(--s1)' : 'var(--fg-3)') : 'var(--s1)';
      const op = cfg.highlight && !it.hl ? 0.4 : 1;
      s += `<text x="0" y="${f1(y + bh / 2 + 4)}"${it.hl ? ' class="strong"' : ''}>${esc(it.name)}</text>`;
      if (cfg.track) s += `<path d="${barPath(lab, y, bw, bh, 4)}" style="fill:var(--card-2)"/>`;
      s += `<path d="${barPath(lab, y, len, bh, 4)}" style="fill:${color};opacity:${op}"/>`;
      s += `<text class="strong" x="${f1(lab + len + 8)}" y="${f1(y + bh / 2 + 4)}">${esc(vf(it.v))}</text>`;
      s += `<rect class="hit" data-i="${i}" x="0" y="${i * rowH}" width="${w}" height="${rowH}" fill="transparent"/>`;
    });
    s += '</svg>';
    plot.innerHTML = s;
    const svg = plot.querySelector('svg');
    svg.querySelectorAll('.hit').forEach(r => {
      const it = cfg.items[+r.dataset.i], i = +r.dataset.i;
      const on = () => {
        const b = svg.getBoundingClientRect(), k = b.width / w;
        const len = Math.max(3, it.v / max * bw);
        tip.show(plot, (lab + len / 2) * k, (i * rowH + (rowH - bh) / 2) * k, `<b>${esc(it.name)}</b><br>${esc(vf(it.v))}`);
      };
      r.addEventListener('pointerenter', on); r.addEventListener('pointerdown', on);
      r.addEventListener('pointerleave', () => tip.hide());
    });
  }

  // ---------- Segmented bar ----------
  function seg(plot, cfg, w, tip) {
    const tot = cfg.items.reduce((a, b) => a + b.v, 0);
    plot.innerHTML = `<div class="segbar" role="img" aria-label="${esc(cfg.aria)}">${cfg.items.map((it, i) => `<span data-i="${i}" style="flex:${it.v};background:${it.color}"></span>`).join('')}</div>`;
    plot.querySelectorAll('.segbar span').forEach(sp => {
      const it = cfg.items[+sp.dataset.i];
      const on = () => {
        const pr = plot.getBoundingClientRect(), r = sp.getBoundingClientRect();
        tip.show(plot, r.left - pr.left + r.width / 2, r.top - pr.top, `<b>${esc(it.name)}</b><br>${it.v}${cfg.unit || ''} of ${tot}${cfg.unit || ''}`);
      };
      sp.addEventListener('pointerenter', on); sp.addEventListener('pointerdown', on);
      sp.addEventListener('pointerleave', () => tip.hide());
    });
  }

  // ---------- BCG bubble ----------
  function bubble(plot, cfg, w, tip, set) {
    const H = Math.round(Math.min(360, Math.max(280, w * 0.62)));
    const pad = { l: 46, r: 16, t: 16, b: 46 };
    const xMax = 10, xMin = 0.1;
    const L = Math.log10;
    const X = v => pad.l + (L(xMax) - L(v)) / (L(xMax) - L(xMin)) * (w - pad.l - pad.r);
    const gs = set.brands.map(b => b.g).concat(set.cut);
    const ticks = niceTicks(Math.min(...gs) - 6, Math.max(...gs) + 6, 4);
    const ymin = ticks[0], ymax = ticks[ticks.length - 1];
    const Y = v => pad.t + (1 - (v - ymin) / (ymax - ymin)) * (H - pad.t - pad.b);
    const maxC = 60000, rMax = Math.max(18, Math.min(40, w / 13));
    const R = c => Math.max(7, Math.sqrt(c / maxC) * rMax);

    let s = `<svg viewBox="0 0 ${w} ${H}" width="${w}" height="${H}" role="img" aria-label="${esc(cfg.aria)}">`;
    ticks.forEach(t => {
      s += `<line x1="${pad.l}" x2="${w - pad.r}" y1="${f1(Y(t))}" y2="${f1(Y(t))}" style="stroke:var(--grid)" stroke-width="1"/>`;
      s += `<text x="${pad.l - 10}" y="${f1(Y(t) + 4)}" text-anchor="end">${t > 0 ? '+' : t < 0 ? '−' : ''}${Math.abs(t)}%</text>`;
    });
    const xt = w < 420 ? [10, 3, 1, 0.3, 0.1] : [10, 5, 2, 1, 0.5, 0.2, 0.1];
    xt.forEach(t => { s += `<text x="${f1(X(t))}" y="${H - 26}" text-anchor="middle">${t}</text>`; });
    s += `<text x="${f1((pad.l + w - pad.r) / 2)}" y="${H - 6}" text-anchor="middle">Relative market share (log scale, high on the left)</text>`;
    // cut-offs
    const cx = X(1), cy = Y(set.cut);
    s += `<line x1="${f1(cx)}" x2="${f1(cx)}" y1="${pad.t}" y2="${H - pad.b}" style="stroke:var(--fg-3)" stroke-width="1"/>`;
    s += `<line x1="${pad.l}" x2="${w - pad.r}" y1="${f1(cy)}" y2="${f1(cy)}" style="stroke:var(--fg-3)" stroke-width="1"/>`;
    s += `<text x="${w - pad.r - 4}" y="${f1(cy - 6)}" text-anchor="end">Cut-off +${set.cut}%</text>`;
    // quadrant names
    s += `<text class="q" x="${pad.l + 8}" y="${pad.t + 16}">Star</text>`;
    s += `<text class="q" x="${w - pad.r - 8}" y="${pad.t + 16}" text-anchor="end">Question mark</text>`;
    s += `<text class="q" x="${pad.l + 8}" y="${H - pad.b - 10}">Cash cow</text>`;
    s += `<text class="q" x="${w - pad.r - 8}" y="${H - pad.b - 10}" text-anchor="end">Dog</text>`;
    // bubbles (largest first)
    const order = set.brands.map((b, i) => i).sort((a, b) => set.brands[b].c - set.brands[a].c);
    order.forEach(i => {
      const b = set.brands[i];
      s += `<circle cx="${f1(X(b.rms))}" cy="${f1(Y(b.g))}" r="${f1(R(b.c))}" style="fill:${b.color};stroke:var(--card)" stroke-width="2" fill-opacity="0.9"/>`;
    });
    order.forEach(i => {
      const b = set.brands[i], x = X(b.rms), r = R(b.c);
      const right = x + r + 60 < w - pad.r;
      s += `<text class="strong" x="${f1(right ? x + r + 6 : x - r - 6)}" y="${f1(Y(b.g) + 4)}" text-anchor="${right ? 'start' : 'end'}">${esc(b.name)}</text>`;
    });
    order.forEach(i => {
      const b = set.brands[i];
      s += `<circle class="hit" data-i="${i}" cx="${f1(X(b.rms))}" cy="${f1(Y(b.g))}" r="${f1(Math.max(16, R(b.c)))}" fill="transparent"/>`;
    });
    s += '</svg>';
    plot.innerHTML = s;
    const svg = plot.querySelector('svg');
    svg.querySelectorAll('.hit').forEach(c => {
      const b = set.brands[+c.dataset.i];
      const on = () => {
        const r = svg.getBoundingClientRect(), k = r.width / w;
        tip.show(plot, X(b.rms) * k, (Y(b.g) - R(b.c)) * k, `<b>${esc(b.name)}</b> · ${esc(b.seg)}<br>RMS ${b.rms} · growth ${b.g > 0 ? '+' : '−'}${Math.abs(b.g)}%<br>Contribution $${fmt(b.c)}K`);
      };
      c.addEventListener('pointerenter', on); c.addEventListener('pointerdown', on);
      c.addEventListener('pointerleave', () => tip.hide());
    });
  }

  // ---------- Perceptual map ----------
  function pmap(plot, cfg, w, tip) {
    const H = Math.round(Math.min(340, Math.max(260, w * 0.6)));
    const pad = { l: 34, r: 16, t: 14, b: 34 };
    const X = v => pad.l + (v + 20) / 40 * (w - pad.l - pad.r);
    const Y = v => pad.t + (1 - (v + 20) / 40) * (H - pad.t - pad.b);
    let s = `<svg viewBox="0 0 ${w} ${H}" width="${w}" height="${H}" role="img" aria-label="${esc(cfg.aria)}">`;
    s += `<defs><marker id="pm-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" style="fill:var(--s1)"/></marker></defs>`;
    [-20, -10, 0, 10, 20].forEach(t => {
      const axis = t === 0;
      s += `<line x1="${f1(X(-20))}" x2="${f1(X(20))}" y1="${f1(Y(t))}" y2="${f1(Y(t))}" style="stroke:${axis ? 'var(--fg-3)' : 'var(--grid)'}" stroke-width="1"/>`;
      s += `<line y1="${f1(Y(-20))}" y2="${f1(Y(20))}" x1="${f1(X(t))}" x2="${f1(X(t))}" style="stroke:${axis ? 'var(--fg-3)' : 'var(--grid)'}" stroke-width="1"/>`;
      s += `<text x="${f1(X(t))}" y="${H - 16}" text-anchor="middle">${t}</text>`;
      s += `<text x="${pad.l - 8}" y="${f1(Y(t) + 4)}" text-anchor="end">${t}</text>`;
    });
    s += `<text class="strong" x="${f1(X(20))}" y="${f1(Y(0) + 18)}" text-anchor="end">${esc(cfg.xName)} →</text>`;
    s += `<text class="strong" x="${f1(X(0) + 8)}" y="${f1(Y(20) + 12)}">↑ ${esc(cfg.yName)}</text>`;
    const a = cfg.from, b = cfg.to;
    const ax = X(a.x), ay = Y(a.y), bx = X(b.x), by = Y(b.y);
    const dx = bx - ax, dy = by - ay, d = Math.hypot(dx, dy);
    s += `<line x1="${f1(ax + dx / d * 9)}" y1="${f1(ay + dy / d * 9)}" x2="${f1(bx - dx / d * 10)}" y2="${f1(by - dy / d * 10)}" style="stroke:var(--s1)" stroke-width="2" stroke-dasharray="5 4" marker-end="url(#pm-arrow)"/>`;
    s += `<circle cx="${f1(ax)}" cy="${f1(ay)}" r="6" style="fill:var(--card);stroke:var(--fg-2)" stroke-width="2"/>`;
    s += `<circle cx="${f1(bx)}" cy="${f1(by)}" r="7" style="fill:var(--s1);stroke:var(--card)" stroke-width="2"/>`;
    s += `<text x="${f1(ax - 12)}" y="${f1(ay + 4)}" text-anchor="end">(${a.x}, ${a.y})</text>`;
    s += `<text class="strong" x="${f1(bx + 12)}" y="${f1(by + 4)}">(${b.x}, ${b.y})</text>`;
    [a, b].forEach((p, i) => { s += `<circle class="hit" data-i="${i}" cx="${f1(X(p.x))}" cy="${f1(Y(p.y))}" r="16" fill="transparent"/>`; });
    s += '</svg>';
    plot.innerHTML = s;
    const svg = plot.querySelector('svg');
    svg.querySelectorAll('.hit').forEach(c => {
      const p = +c.dataset.i ? b : a;
      const on = () => { const r = svg.getBoundingClientRect(), k = r.width / w; tip.show(plot, X(p.x) * k, (Y(p.y) - 8) * k, `<b>${esc(p.name)}</b><br>${esc(cfg.xName)} ${p.x} · ${esc(cfg.yName)} ${p.y}`); };
      c.addEventListener('pointerenter', on); c.addEventListener('pointerdown', on);
      c.addEventListener('pointerleave', () => tip.hide());
    });
  }

  const RENDER = { line, hbar, seg, bubble, pmap };

  // ---------- Mount ----------
  function mount(fig, cfg) {
    let setIdx = 0;
    const controls = cfg.sets ? `<div class="seg c-seg" role="group" aria-label="Data set">${cfg.sets.map((st, i) => `<button type="button" data-i="${i}" aria-pressed="${i === 0}">${esc(st.label)}</button>`).join('')}</div>` : '';
    fig.innerHTML = head(cfg, controls) + '<div class="c-plot"></div><div class="c-legend"></div><p class="c-note"></p>' + dataTable(cfg.table);
    const plot = fig.querySelector('.c-plot');
    const leg = fig.querySelector('.c-legend');
    const note = fig.querySelector('.c-note');
    const tip = makeTip(fig);

    const fillMeta = () => {
      let items = null;
      if (cfg.type === 'seg') items = cfg.items.map(it => ({ name: it.name, color: it.color, value: it.v + (cfg.unit || '') }));
      else if (cfg.type === 'bubble') items = cfg.sets[setIdx].brands.map(b => ({ name: `${b.name} · ${b.seg}`, color: b.color }));
      else if (cfg.type === 'pmap') items = [{ name: cfg.from.name, color: 'var(--fg-2)' }, { name: cfg.to.name, color: 'var(--s1)' }];
      else if (cfg.legend || (cfg.series && cfg.series.length > 1)) items = cfg.series.map(se => ({ name: se.name, color: se.color }));
      leg.innerHTML = items ? legend(items) : '';
      const n = cfg.sets ? cfg.sets[setIdx].note : cfg.note;
      note.textContent = n || '';
      note.hidden = !n;
    };

    let lastW = 0;
    const draw = force => {
      const w = Math.floor(plot.clientWidth);
      if (!w || (!force && Math.abs(w - lastW) < 2)) return;
      lastW = w;
      tip.hide();
      RENDER[cfg.type](plot, cfg, w, tip, cfg.sets ? cfg.sets[setIdx] : null);
    };
    fillMeta();
    draw(true);
    if ('ResizeObserver' in window) new ResizeObserver(() => draw(false)).observe(plot);
    else window.addEventListener('resize', () => draw(false));

    fig.querySelectorAll('.c-seg button').forEach(btn => {
      btn.addEventListener('click', () => {
        setIdx = +btn.dataset.i;
        fig.querySelectorAll('.c-seg button').forEach(b => b.setAttribute('aria-pressed', String(b === btn)));
        fillMeta(); draw(true);
      });
    });
  }

  document.querySelectorAll('[data-chart]').forEach(fig => {
    const cfg = CHARTS[fig.dataset.chart];
    if (cfg) mount(fig, cfg);
  });

  document.querySelectorAll('[data-stats]').forEach(box => {
    const list = STATS[box.dataset.stats];
    if (!list) return;
    box.innerHTML = '';
    list.forEach(st => {
      const fig = document.createElement('figure');
      fig.className = 'chart stat';
      box.appendChild(fig);
      mount(fig, {
        type: 'line', spark: true, title: st.title, big: st.big, delta: st.delta,
        x: P, series: [{ name: st.title, values: st.values, color: 'var(--s1)' }], fmt: st.fmt, height: 48,
        aria: `${st.title} from P0 to P4: ${st.values.map(st.fmt).join(', ')}.`
      });
    });
  });
})();
