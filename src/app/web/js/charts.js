/* Hand-drawn SVG charts in ink on paper: the weekly columns, the field of all agents against their peers,
   an agent's months, the governorate tiles, the method comparison and the link graph. No chart library. */
(function () {
  const AW = window.AW, esc = AW.esc;
  const C = (AW.chart = {});
  const INK = "#15181F", INK2 = "#474C57", INK3 = "#7F8490", RULE = "#D6CEBC", RULE2 = "#E6E0D1", PAPER = "#EAE4D6", SHEET = "#FFFDF8";
  const NAVY = "#1D3A66", RISK = "#C23A1E", AMBER = "#D49A2A", OK = "#1F6B53";
  let uid = 0;
  const hatch = (id, colour, gap = 5, sw = 1.2) => `<pattern id="${id}" width="${gap}" height="${gap}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="${gap}" stroke="${colour}" stroke-width="${sw}"/></pattern>`;

  /* Weekly columns: files with an alert (ink), problems the reviewers found (red line). The last weeks are
     shaded: document checks only fire after 30 working days, so those weeks are not complete yet. */
  C.weekly = (weekly) => {
    const W = 1000, H = 260, L = 34, R = 8, T = 26, B = 34, n = weekly.length, id = "wk" + uid++;
    const max = Math.ceil((Math.max(...weekly.map((w) => w.flagged)) * 1.12) / 10) * 10;
    const bw = (W - L - R) / n, x = (i) => L + i * bw + bw / 2, y = (v) => T + (H - T - B) * (1 - v / max);
    const fresh = 4, fx = L + (n - fresh) * bw;
    let s = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="ملفات عليها تنبيه ومشكلات اكتشفها المراجعون في كل أسبوع" style="direction:ltr"><defs>${hatch(id, "#C9BFA8", 6, 1)}</defs>`;
    s += `<rect x="${fx}" y="${T - 14}" width="${W - R - fx}" height="${H - T - B + 14}" fill="url(#${id})" opacity=".55"/>
      <text x="${W - R - 4}" y="${T - 2}" font-size="11" fill="${INK3}" text-anchor="end">المستندات لم تنضج بعد</text>`;
    [0, 0.5, 1].forEach((f) => {
      const v = Math.round(max * f);
      s += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="${f ? RULE2 : INK2}" ${f ? 'stroke-dasharray="2 4"' : ""}/>
        <text x="${L - 7}" y="${y(v) + 4}" font-size="11" fill="${INK3}" text-anchor="end" class="n">${v}</text>`;
    });
    weekly.forEach((w, i) => {
      s += `<rect class="grow" style="animation-delay:${i * 18}ms" x="${x(i) - bw * 0.3}" y="${y(w.flagged)}" width="${bw * 0.6}" height="${y(0) - y(w.flagged)}" fill="${i >= n - fresh ? "#7D8DA8" : NAVY}">
        <title>الأسبوع ${w.week} (حتى ${AW.date(w.end)}): ${w.flagged} ملفًا عليها تنبيه، و${w.found} مشكلة اكتشفها المراجعون</title></rect>`;
      const m = w.end.slice(5, 7);
      if (i === 0 || weekly[i - 1].end.slice(5, 7) !== m)
        s += `<line x1="${x(i) - bw / 2}" x2="${x(i) - bw / 2}" y1="${y(0)}" y2="${y(0) + 8}" stroke="${INK2}"/><text x="${x(i) - bw / 2 + 4}" y="${H - 10}" font-size="12" fill="${INK2}" text-anchor="start">${AW.shortMonth(w.end)}</text>`;
    });
    const line = weekly.map((w, i) => (i ? "L" : "M") + x(i).toFixed(1) + " " + y(w.found).toFixed(1)).join("");
    s += `<path class="draw" d="${line}" fill="none" stroke="${RISK}" stroke-width="2.2" stroke-linejoin="round"/>`;
    weekly.forEach((w, i) => { s += `<circle class="pop" style="animation-delay:${600 + i * 25}ms" cx="${x(i)}" cy="${y(w.found)}" r="3.4" fill="${SHEET}" stroke="${RISK}" stroke-width="2"/>`; });
    const pk = weekly.reduce((b, w, i) => (w.flagged > weekly[b].flagged ? i : b), 0);
    s += `<text x="${x(pk)}" y="${y(weekly[pk].flagged) - 8}" font-size="12" fill="${INK}" text-anchor="middle" class="n" font-weight="600">${weekly[pk].flagged}</text>`;
    return s + "</svg>";
  };

  /* Every agent as one dot: how many times its alert rate is above similar agents' (log scale).
     Red dots are the agents the platform recommends reviewing. */
  C.field = (agents) => {
    const W = 760, H = 190, L = 16, R = 16, mid = 92, lo = 0.25, hi = 40;
    const lx = (v) => L + ((Math.log(Math.min(Math.max(v, lo), hi)) - Math.log(lo)) / (Math.log(hi) - Math.log(lo))) * (W - L - R);
    const x = (v) => W - lx(v); // right to left, like the page
    let s = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="كل وكيل نقطة: كم ضعفًا نسبة تنبيهاته مقارنة بالوكلاء المماثلين">`;
    s += `<line x1="${L}" x2="${W - R}" y1="${mid}" y2="${mid}" stroke="${RULE}"/>`;
    [[0.5, "نصف"], [1, "مثل المماثلين"], [2, "×2"], [5, "×5"], [10, "×10"], [30, "×30"]].forEach(([v, t]) => {
      const one = v === 1;
      s += `<line x1="${x(v)}" x2="${x(v)}" y1="${one ? 18 : mid - 6}" y2="${one ? H - 28 : mid + 6}" stroke="${one ? INK : RULE}" stroke-width="${one ? 1.5 : 1}" ${one ? "" : ""}/>
        <text x="${x(v)}" y="${H - 8}" font-size="11.5" fill="${one ? INK : INK3}" text-anchor="middle" ${one ? 'font-weight="600"' : ""}>${t}</text>`;
    });
    s += `<text x="${x(1) - 8}" y="28" font-size="11.5" fill="${INK2}" text-anchor="end">← أعلى من المماثلين</text>`;
    const sorted = agents.map((a) => ({ a, r: AW.ratio(a) })).sort((p, q) => p.r - q.r);
    /* a small beeswarm: each dot takes the nearest free height around the axis */
    const placed = [];
    sorted.forEach((d) => {
      const rad = d.a.needsReview ? 6 : 4.6, cx = x(d.r);
      let cy = mid;
      for (let k = 0; k < 60; k++) {
        const y = mid + Math.ceil(k / 2) * (k % 2 ? 1 : -1) * 2.5;
        if (placed.every((p) => Math.hypot(p.x - cx, p.y - y) >= p.r + rad + 1)) { cy = y; break; }
      }
      Object.assign(d, { cx, cy, rad });
      placed.push({ x: cx, y: cy, r: rad });
    });
    sorted.forEach(({ a, cx, cy, rad }, i) => {
      const hot = a.needsReview;
      s += `<a href="#/agent/${a.id}"><circle class="pop" style="animation-delay:${200 + i * 12}ms" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rad}" fill="${hot ? RISK : SHEET}" stroke="${hot ? RISK : INK3}" stroke-width="1.4">
        <title>${a.id} · ${a.group}: ${AW.pct(a.estimate)} مقابل ${AW.pct(a.peerRate)} للمماثلين${hot ? " · يحتاج مراجعة" : ""}</title></circle></a>`;
    });
    sorted.filter((d) => d.a.needsReview).slice(-3).forEach(({ a, cx, cy, rad }, i) => {
      const ly = 24 + i * 15;
      s += `<line x1="${cx}" x2="${cx}" y1="${ly + 4}" y2="${cy - rad - 2}" stroke="${RISK}" stroke-width=".8" opacity=".6"/>
        <text x="${cx}" y="${ly}" font-size="11" fill="${RISK}" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace">${a.id}</text>`;
    });
    return s + "</svg>";
  };

  C.monthly = (monthly) => {
    const W = 560, H = 190, L = 8, R = 8, T = 18, B = 28, id = "mh" + uid++;
    const max = Math.max(...monthly.map((m) => m.files)) * 1.14;
    const bw = (W - L - R) / monthly.length, y = (v) => T + (H - T - B) * (1 - v / max);
    let s = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="ملفات الوكيل شهريًا وما عليه تنبيه منها" style="direction:ltr"><defs>${hatch(id, RISK, 4, 1.6)}</defs>`;
    s += `<line x1="${L}" x2="${W - R}" y1="${y(0)}" y2="${y(0)}" stroke="${INK2}"/>`;
    monthly.forEach((m, i) => {
      const x = L + i * bw, bx = x + bw * 0.2, w = bw * 0.6;
      s += `<rect class="grow" style="animation-delay:${i * 60}ms" x="${bx}" y="${y(m.files)}" width="${w}" height="${y(0) - y(m.files)}" fill="${PAPER}" stroke="#C9BFA8"/>`;
      if (m.flagged) s += `<rect class="grow" style="animation-delay:${200 + i * 60}ms" x="${bx}" y="${y(m.flagged)}" width="${w}" height="${y(0) - y(m.flagged)}" fill="url(#${id})" stroke="${RISK}" stroke-width="1.2"/>`;
      s += `<text x="${x + bw / 2}" y="${y(m.files) - 6}" font-size="12" fill="${INK}" text-anchor="middle" class="n">${m.files}</text>`;
      if (m.flagged && y(0) - y(m.flagged) > 18) s += `<text x="${x + bw / 2}" y="${y(m.flagged) + 14}" font-size="11.5" fill="${RISK}" text-anchor="middle" class="n" font-weight="700">${m.flagged}</text>`;
      s += `<text x="${x + bw / 2}" y="${H - 8}" font-size="12" fill="${INK2}" text-anchor="middle">${AW.shortMonth(m.m)}</text>`;
    });
    return s + "</svg>";
  };

  const SHORT = { "الوادي الجديد": "الوادي", "البحر الأحمر": "الأحمر", "كفر الشيخ": "كفر الشيخ", "شمال سيناء": "ش. سيناء", "جنوب سيناء": "ج. سيناء", "الإسماعيلية": "الإسماعيلية", "الإسكندرية": "الإسكندرية" };
  C.tiles = (govs) => {
    const cells = govs.map((g) => {
      const cls = g.needReview ? "hot" : g.outlets ? "has" : "";
      const tip = `${g.name}: ${g.outlets} منفذ، ${g.agents} وكيل، ${g.needReview} يحتاج مراجعة، ${AW.n(g.files)} ملف`;
      return `<div class="tile ${cls}" style="grid-column:${g.col};grid-row:${g.row}" title="${esc(tip)}"><span>${esc(SHORT[g.name] || g.name.replace(/^ال/, ""))}</span><b>${g.needReview || (g.outlets ? g.outlets : "")}</b></div>`;
    }).join("");
    return `<div class="tiles" role="img" aria-label="خريطة مربعات لمحافظات مصر">${cells}</div>
      <div class="legend"><span><i style="background:var(--risk)"></i>فيها وكيل يحتاج مراجعة (الرقم: عددهم)</span><span><i style="background:var(--navy-soft);border:1px solid #C9D3E3"></i>فيها منافذ (الرقم: المنافذ)</span></div>`;
  };

  C.methods = (methods) => {
    const NAMES = { "random review": "مراجعة عشوائية", "rules only": "القواعد وحدها", "rules + links": "القواعد والروابط", "Agent Watch plan": "خطة رقيب الوكلاء" };
    const max = Math.max(...methods.map((m) => m.found));
    return `<div class="bars">${methods.map((m, i) => {
      const me = m.method === "Agent Watch plan", rnd = m.method === "random review";
      const bg = me ? "var(--risk)" : rnd ? "var(--ink-3)" : "var(--navy-2)";
      return `<div class="bar-row ${me ? "me" : ""}"><span>${me ? `<span class="hl">${NAMES[m.method]}</span>` : NAMES[m.method] || m.method}</span>
        <div class="b" style="height:16px"><span style="width:${Math.max(1, (m.found / max) * 100)}%;background:${bg};animation-delay:${i * 120}ms"></span></div>
        <span class="v nowrap"><b>${m.found}</b> <span class="tiny muted">(${Math.round(m.perReview * 100)}%)</span></span></div>`;
    }).join("")}</div>`;
  };

  /* Link graph: files (circles, one ink per agent), the phones, addresses and IDs they share, and fraud accounts */
  const PALETTE = ["#1D3A66", "#1F6B53", "#B07A12", "#5A4A8C", "#2C7A8C", "#8C3B5E"];
  C.graph = (group, current, { compact = false } = {}) => {
    const nodes = group.nodes.map((n, i) => ({ ...n, i }));
    const idx = Object.fromEntries(nodes.map((n) => [n.id, n]));
    const edges = group.edges.map((e) => [idx[e.from], idx[e.to]]).filter((e) => e[0] && e[1]);
    const W = compact ? 300 : 700, H = compact ? 150 : 400, k = Math.sqrt((W * H) / nodes.length) * 0.55;
    nodes.forEach((n, i) => { const a = (2 * Math.PI * i) / nodes.length; n.x = W / 2 + Math.cos(a) * W * 0.2; n.y = H / 2 + Math.sin(a) * H * 0.28; });
    for (let it = 0; it < 400; it++) {
      const t = 12 * (1 - it / 400) + 0.5;
      nodes.forEach((n) => { n.dx = 0; n.dy = 0; });
      for (let a = 0; a < nodes.length; a++) for (let b = a + 1; b < nodes.length; b++) {
        const p = nodes[a], q = nodes[b]; let dx = p.x - q.x, dy = p.y - q.y; const d = Math.max(Math.hypot(dx, dy), 0.1);
        const f = (k * k) / d; dx /= d; dy /= d; p.dx += dx * f; p.dy += dy * f; q.dx -= dx * f; q.dy -= dy * f;
      }
      edges.forEach(([p, q]) => {
        let dx = p.x - q.x, dy = p.y - q.y; const d = Math.max(Math.hypot(dx, dy), 0.1); const f = (d * d) / k;
        dx /= d; dy /= d; p.dx -= dx * f; p.dy -= dy * f; q.dx += dx * f; q.dy += dy * f;
      });
      nodes.forEach((n) => {
        n.dx += (W / 2 - n.x) * 0.02; n.dy += (H / 2 - n.y) * 0.02;
        const d = Math.max(Math.hypot(n.dx, n.dy), 0.1); n.x += (n.dx / d) * Math.min(d, t); n.y += (n.dy / d) * Math.min(d, t);
      });
    }
    const pad = compact ? 16 : 60, padY = compact ? 14 : 42;
    const xs = nodes.map((n) => n.x), ys = nodes.map((n) => n.y);
    const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    const sc = Math.min((W - 2 * pad) / Math.max(x1 - x0, 1), (H - 2 * padY - (compact ? 0 : 10)) / Math.max(y1 - y0, 1), 1.6);
    nodes.forEach((n) => { n.x = pad + (n.x - x0) * sc + ((W - 2 * pad) - (x1 - x0) * sc) / 2; n.y = padY + (n.y - y0) * sc + ((H - 2 * padY) - (y1 - y0) * sc) / 2; });
    const agents = [...new Set(nodes.filter((n) => n.kind === "file").map((n) => n.agent))];
    const colour = (a) => PALETTE[agents.indexOf(a) % PALETTE.length];
    let s = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="رسم الروابط بين ملفات المجموعة ${esc(group.id)}" style="direction:ltr">`;
    edges.forEach(([p, q]) => {
      const bad = q.kind === "fraud" || p.kind === "fraud";
      s += `<line x1="${p.x.toFixed(1)}" y1="${p.y.toFixed(1)}" x2="${q.x.toFixed(1)}" y2="${q.y.toFixed(1)}" stroke="${bad ? RISK : "#A79E8A"}" stroke-width="${compact ? 1 : 1.5}" ${bad ? 'stroke-dasharray="5 3"' : ""}/>`;
    });
    nodes.forEach((n, i) => {
      const delay = `style="animation-delay:${100 + i * 30}ms"`;
      if (n.kind === "file") {
        const me = n.id === current, r = compact ? 6 : me ? 15 : 12;
        s += `<a href="#/file/${n.id}"><title>${n.id} · ${n.agent} · ${n.score} نقاط${n.fraud ? ` · ثبت احتياله في ${n.fraud}` : ""}</title>
          ${me ? `<circle cx="${n.x}" cy="${n.y}" r="22" fill="${"#F5DA55"}" opacity=".55"/>` : ""}
          <circle class="pop" ${delay} cx="${n.x}" cy="${n.y}" r="${r}" fill="${colour(n.agent)}" stroke="${n.fraud ? RISK : SHEET}" stroke-width="${n.fraud ? (compact ? 2 : 3.5) : 2}"/>
          ${compact ? "" : `<text x="${n.x}" y="${n.y + (me ? 32 : 27)}" font-size="10.5" fill="${n.fraud ? RISK : INK}" text-anchor="middle" font-family="Cascadia Mono, Consolas, monospace">${n.id.slice(2)}</text>`}</a>`;
      } else if (n.kind === "fraud") {
        const r = compact ? 6 : 10;
        s += `<g class="pop" ${delay}><title>${esc(n.label)}، ثبت احتياله في ${n.date}</title><rect x="${n.x - r}" y="${n.y - r}" width="${2 * r}" height="${2 * r}" transform="rotate(45 ${n.x} ${n.y})" fill="${RISK}"/>
          ${compact ? "" : `<text x="${n.x}" y="${n.y - 18}" font-size="10.5" fill="${RISK}" text-anchor="middle" font-weight="600">${esc(n.label)}</text>`}</g>`;
      } else {
        const r = compact ? 4 : 7;
        s += `<g class="pop" ${delay}><title>${esc(n.label)}</title><rect x="${n.x - r}" y="${n.y - r}" width="${2 * r}" height="${2 * r}" fill="${SHEET}" stroke="${INK}" stroke-width="1.5"/>
          ${compact ? "" : `<text x="${n.x}" y="${n.y - 12}" font-size="10" fill="${INK2}" text-anchor="middle">${esc(n.label)}</text>`}</g>`;
      }
    });
    s += "</svg>";
    if (compact) return s;
    const legend = agents.map((a) => `<span><i style="background:${colour(a)};border-radius:50%"></i>ملفات ${a}</span>`).join("") +
      `<span><i style="background:${SHEET};border:1.5px solid ${INK}"></i>هاتف أو عنوان أو رقم قومي مشترك</span>` +
      (nodes.some((n) => n.kind === "fraud") ? `<span><i style="background:${RISK};transform:rotate(45deg) scale(.8)"></i>حساب ثبت احتياله</span>` : "") +
      (nodes.some((n) => n.fraud) ? `<span><i style="background:${SHEET};border:2.5px solid ${RISK};border-radius:50%"></i>ملف ثبت لاحقًا أنه احتيال</span>` : "") +
      (current ? `<span><i style="background:#F5DA55;border-radius:50%"></i>هذا الملف</span>` : "");
    return s + `<div class="legend" style="margin-top:6px">${legend}</div>`;
  };

  /* A stacked bar of parts, for severity, a plan's routes and a batch's levels */
  C.stack = (parts, h = 14) => `<div class="stackbar" style="height:${h}px">${parts.filter((p) => p[1] > 0).map(([label, v, bg], i) =>
    `<span style="flex:${v};background:${bg};animation-delay:${i * 120}ms" title="${esc(label)}: ${AW.n(v)}"></span>`).join("")}</div>`;
})();
