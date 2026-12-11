/* SVG charts drawn for this demo, in the theme's colours (CSS variables, so the light theme needs no redraw):
   the weekly columns, the field of all agents against their peers, an agent's months, the governorate
   tiles, the method comparison and the link graph. Every mark has a hover note (data-tip) and the values
   are also in the page text or a table. Categorical colours were checked with the dataviz palette script. */
(function () {
  const AW = window.AW, esc = AW.esc;
  const C = (AW.chart = {});
  const v = (name) => `var(--${name})`;
  let uid = 0;
  const hatch = (id, colour, gap = 5, sw = 1.2) => `<pattern id="${id}" width="${gap}" height="${gap}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="${gap}" style="stroke:${colour}" stroke-width="${sw}"/></pattern>`;
  /* a column with a 4px rounded top, square at the baseline */
  const col = (x, y, w, h, r = 4) => { r = Math.min(r, w / 2, h); return `M${x} ${y + h}V${y + r}Q${x} ${y} ${x + r} ${y}H${x + w - r}Q${x + w} ${y} ${x + w} ${y + r}V${y + h}Z`; };

  /* Weekly columns: files with an alert (grey), problems the reviewers found (the gold line). The last weeks
     are hatched: document checks only fire after 30 working days, so those weeks are not complete yet. */
  C.weekly = (weekly) => {
    const W = 720, H = 300, L = 34, R = 8, T = 30, B = 34, n = weekly.length, id = "wk" + uid++;
    const max = Math.ceil((Math.max(...weekly.map((w) => w.flagged)) * 1.15) / 10) * 10;
    const bw = (W - L - R) / n, x = (i) => L + i * bw + bw / 2, y = (val) => T + (H - T - B) * (1 - val / max);
    const cw = Math.min(22, bw * 0.56), fresh = 4, fx = L + (n - fresh) * bw;
    let s = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="ملفات عليها تنبيه ومشكلات اكتشفها المراجعون في كل أسبوع" style="direction:ltr"><defs>${hatch(id, v("line-3"), 6, 1)}
      <linearGradient id="${id}g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" style="stop-color:var(--gold);stop-opacity:.22"/><stop offset="1" style="stop-color:var(--gold);stop-opacity:0"/></linearGradient></defs>`;
    s += `<rect x="${fx}" y="${T - 16}" width="${W - R - fx}" height="${H - T - B + 16}" fill="url(#${id})" opacity=".5" rx="6"/>
      <text x="${W - R - 6}" y="${T - 3}" font-size="11.5" text-anchor="end">لم تكتمل بعد</text>`;
    [0, 0.5, 1].forEach((f) => {
      const val = Math.round(max * f);
      s += `<line x1="${L}" x2="${W - R}" y1="${y(val)}" y2="${y(val)}" style="stroke:${f ? v("grid") : v("line-3")}"/>
        <text x="${L - 8}" y="${y(val) + 4}" font-size="11" text-anchor="end" class="n">${val}</text>`;
    });
    weekly.forEach((w, i) => {
      const h = y(0) - y(w.flagged);
      s += `<g class="hov" ${AW.tip(`${w.flagged} ملفًا عليها تنبيه · ${w.found} مشكلة وجدها المراجعون\nالأسبوع ${w.week}، حتى ${AW.date(w.end)}${i >= n - fresh ? " · لم يكتمل بعد" : ""}`)}>
        <rect x="${x(i) - bw / 2}" y="${T - 16}" width="${bw}" height="${H - T - B + 16}" fill="transparent"/>
        <path class="grow mk" style="animation-delay:${i * 22}ms;fill:${i >= n - fresh ? v("col-fresh") : v("col")}" d="${col(x(i) - cw / 2, y(w.flagged), cw, h)}"/></g>`;
      const m = w.end.slice(5, 7);
      if (i === 0 || weekly[i - 1].end.slice(5, 7) !== m)
        s += `<line x1="${x(i) - bw / 2}" x2="${x(i) - bw / 2}" y1="${y(0)}" y2="${y(0) + 7}" style="stroke:${v("line-3")}"/><text x="${x(i) - bw / 2 + 5}" y="${H - 10}" font-size="12" text-anchor="start" style="fill:var(--text-2)">${AW.shortMonth(w.end)}</text>`;
    });
    const line = weekly.map((w, i) => (i ? "L" : "M") + x(i).toFixed(1) + " " + y(w.found).toFixed(1)).join("");
    const area = line + `L${x(n - 1).toFixed(1)} ${y(0)}L${x(0).toFixed(1)} ${y(0)}Z`;
    s += `<path d="${area}" fill="url(#${id}g)" pointer-events="none" class="dash-in"/>`;
    s += `<path class="draw" d="${line}" fill="none" style="stroke:var(--gold)" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round" pointer-events="none"/>`;
    weekly.forEach((w, i) => { s += `<circle class="pop" style="animation-delay:${700 + i * 28}ms;fill:var(--gold);stroke:var(--s1)" cx="${x(i)}" cy="${y(w.found)}" r="4" stroke-width="2" pointer-events="none"/>`; });
    const pk = weekly.reduce((b, w, i) => (w.flagged > weekly[b].flagged ? i : b), 0);
    s += `<text x="${x(pk)}" y="${y(weekly[pk].flagged) - 9}" font-size="12" text-anchor="middle" class="n" font-weight="600" style="fill:var(--text)">${weekly[pk].flagged}</text>`;
    const lastFull = n - fresh - 1;
    s += `<text x="${x(lastFull)}" y="${y(weekly[lastFull].found) - 10}" font-size="12" text-anchor="middle" class="n" font-weight="600" style="fill:var(--gold-text)">${weekly[lastFull].found}</text>`;
    return s + "</svg>";
  };

  /* Every agent as one dot: how many times its alert rate is above similar agents' (log scale).
     Red dots are the agents the platform recommends reviewing. */
  C.field = (agents) => {
    const W = 760, H = 300, L = 16, R = 16, mid = 156, lo = 0.25, hi = 40;
    const lx = (val) => L + ((Math.log(Math.min(Math.max(val, lo), hi)) - Math.log(lo)) / (Math.log(hi) - Math.log(lo))) * (W - L - R);
    const x = (val) => (AW.en ? lx(val) : W - lx(val)); // right to left, like the page
    let s = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="كل وكيل نقطة: كم ضعفًا نسبة تنبيهاته مقارنة بالوكلاء المماثلين">`;
    s += `<rect x="${AW.en ? x(1) : L}" y="${mid - 30}" width="${AW.en ? W - R - x(1) : x(1) - L}" height="60" rx="30" style="fill:var(--risk);opacity:.05"/>`;
    s += `<line x1="${L}" x2="${W - R}" y1="${mid}" y2="${mid}" style="stroke:var(--line-2)"/>`;
    [[0.5, "النصف"], [1, "مثل المماثلين"], [2, "×2"], [5, "×5"], [10, "×10"], [30, "×30"]].forEach(([val, t]) => {
      const one = val === 1;
      s += `<line x1="${x(val)}" x2="${x(val)}" y1="${one ? 20 : mid - 5}" y2="${one ? H - 28 : mid + 5}" style="stroke:${one ? v("text-3") : v("line-3")}" stroke-width="${one ? 1.5 : 1}" ${one ? 'stroke-dasharray="6 4"' : ""}/>
        <text x="${x(val)}" y="${H - 8}" font-size="11.5" text-anchor="middle" style="fill:${one ? v("text-2") : v("text-3")}" ${one ? 'font-weight="600"' : ""}>${t}</text>`;
    });
    s += `<text x="${AW.en ? x(1) + 10 : x(1) - 10}" y="30" font-size="11.5" text-anchor="${AW.en ? "start" : "end"}" style="fill:var(--text-2)">← أعلى من المماثلين</text>`;
    const sorted = agents.map((a) => ({ a, r: AW.ratio(a) })).sort((p, q) => p.r - q.r);
    /* a small beeswarm: each dot takes the nearest free height around the axis */
    const placed = [];
    sorted.forEach((d) => {
      const rad = d.a.needsReview ? 6.2 : 4.8, cx = x(d.r);
      let cy = mid;
      for (let k = 0; k < 60; k++) {
        const yy = mid + Math.ceil(k / 2) * (k % 2 ? 1 : -1) * 2.5;
        if (placed.every((p) => Math.hypot(p.x - cx, p.y - yy) >= p.r + rad + 1.5)) { cy = yy; break; }
      }
      Object.assign(d, { cx, cy, rad });
      placed.push({ x: cx, y: cy, r: rad });
    });
    sorted.forEach(({ a, r, cx, cy, rad }, i) => {
      const hot = a.needsReview;
      s += `<a href="#/agent/${a.id}" class="hov" ${AW.tip(`${r >= 1.5 ? "×" + (r >= 10 ? Math.round(r) : r.toFixed(1)) + " مقارنة بالمماثلين" : "قريب من المماثلين"}\n${a.id} · ${a.group}\n${AW.pct(a.estimate)} مقابل ${AW.pct(a.peerRate)}${hot ? " · يحتاج مراجعة" : ""}`)} aria-label="${a.id}">
        <circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="12" fill="transparent"/>
        <circle class="pop mk" style="animation-delay:${200 + i * 12}ms;fill:${hot ? v("risk") : v("s3")};stroke:${hot ? v("s1") : v("text-3")}" cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rad}" stroke-width="${hot ? 2 : 1.3}"/></a>`;
    });
    sorted.filter((d) => d.a.needsReview).slice(-3).forEach(({ a, cx, cy, rad }, i) => {
      const ly = 28 + i * 16;
      s += `<line x1="${cx}" x2="${cx}" y1="${ly + 4}" y2="${cy - rad - 2}" style="stroke:var(--risk)" stroke-width=".8" opacity=".6"/>
        <text x="${cx}" y="${ly}" font-size="11" text-anchor="middle" class="n" style="fill:var(--text-2)">${a.id}</text>`;
    });
    return s + "</svg>";
  };

  C.monthly = (monthly) => {
    const W = 560, H = 196, L = 8, R = 8, T = 22, B = 28, id = "mh" + uid++;
    const max = Math.max(...monthly.map((m) => m.files)) * 1.14;
    const bw = (W - L - R) / monthly.length, y = (val) => T + (H - T - B) * (1 - val / max), cw = Math.min(24, bw * 0.5);
    let s = `<svg class="chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="ملفات الوكيل شهريًا وما عليه تنبيه منها" style="direction:ltr"><defs>${hatch(id, v("risk"), 4, 1.6)}</defs>`;
    s += `<line x1="${L}" x2="${W - R}" y1="${y(0)}" y2="${y(0)}" style="stroke:var(--line-3)"/>`;
    monthly.forEach((m, i) => {
      const cx = L + i * bw + bw / 2, bx = cx - cw / 2;
      s += `<g class="hov" ${AW.tip(`${m.files} ملفًا · ${m.flagged} عليها تنبيه\n${AW.month(m.m)}`)}><rect x="${L + i * bw}" y="${T}" width="${bw}" height="${H - T - B}" fill="transparent"/>
        <path class="grow mk" style="animation-delay:${i * 60}ms;fill:var(--col)" d="${col(bx, y(m.files), cw, y(0) - y(m.files))}"/>
        ${m.flagged ? `<path class="grow" style="animation-delay:${200 + i * 60}ms;fill:var(--risk)" d="${col(bx, y(m.flagged), cw, y(0) - y(m.flagged))}"/>` : ""}</g>`;
      s += `<text x="${cx}" y="${y(m.files) - 7}" font-size="12" text-anchor="middle" class="n" style="fill:var(--text-2)">${m.files}</text>`;
      s += `<text x="${cx}" y="${H - 8}" font-size="12" text-anchor="middle">${AW.shortMonth(m.m)}</text>`;
    });
    return s + "</svg>";
  };

  const SHORT = { "Kafr El Sheikh": "Kafr Sh.", "North Sinai": "N. Sinai", "South Sinai": "S. Sinai", "New Valley": "N. Valley", "Alexandria": "Alex.", "الوادي الجديد": "الوادي", "البحر الأحمر": "الأحمر", "كفر الشيخ": "كفر الشيخ", "شمال سيناء": "ش. سيناء", "جنوب سيناء": "ج. سيناء", "الإسماعيلية": "الإسماعيلية", "الإسكندرية": "الإسكندرية" };
  C.tiles = (govs) => {
    const cells = govs.map((g) => {
      const cls = g.needReview ? "hot" : g.outlets ? "has" : "";
      const tip = g.outlets ? `${g.needReview ? AW.count(g.needReview, AW.W.agent) + " يحتاج مراجعة" : AW.count(g.outlets, AW.W.outlet)}\n${g.name}: ${AW.count(g.outlets, AW.W.outlet)}، ${AW.count(g.agents, AW.W.agent)}، ${AW.count(g.files, AW.W.file)}` : `لا منافذ\n${g.name}`;
      return `<div class="tile ${cls}" style="grid-column:${g.col};grid-row:${g.row}" ${AW.tip(tip)}><span>${esc(SHORT[g.name] || g.name.replace(/^ال/, ""))}</span><b>${g.needReview || (g.outlets ? g.outlets : "")}</b></div>`;
    }).join("");
    return `<div class="tiles" role="img" aria-label="خريطة مربعات لمحافظات مصر">${cells}</div>
      <div class="legend"><span><i style="background:var(--risk)"></i>فيها وكيل يحتاج مراجعة (الرقم: عددهم)</span><span><i style="background:var(--gold-wash-2);border:1px solid var(--gold-line)"></i>فيها منافذ (الرقم: المنافذ)</span></div>`;
  };

  C.methods = (methods) => {
    const NAMES = { "random review": "مراجعة عشوائية", "rules only": "القواعد وحدها", "rules + links": "القواعد والروابط", "Agent Watch plan": "خطة رقيب الوكلاء" };
    const max = Math.max(...methods.map((m) => m.found));
    return `<div class="bars">${methods.map((m, i) => {
      const me = m.method === "Agent Watch plan";
      const bg = me ? "var(--gold-grad)" : "var(--steel)";
      return `<div class="bar-row ${me ? "me" : ""}" ${AW.tip(`${m.found} مشكلة في ${m.reviews} مراجعة\n${NAMES[m.method] || m.method}: ${Math.round(m.perReview * 100)}% من المراجعات وجدت مشكلة`)}><span>${NAMES[m.method] || m.method}</span>
        <div class="b"><span style="width:${Math.max(1, (m.found / max) * 100)}%;background:${bg};animation-delay:${i * 120}ms"></span></div>
        <span class="v nowrap"><b>${m.found}</b></span></div>`;
    }).join("")}</div>`;
  };

  /* Link graph: files (circles, one colour per agent), the phones, addresses and IDs they share, and fraud accounts */
  const PALETTE = ["c1", "c2", "c3", "c4", "c5"].map(v);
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
      s += `<line x1="${p.x.toFixed(1)}" y1="${p.y.toFixed(1)}" x2="${q.x.toFixed(1)}" y2="${q.y.toFixed(1)}" style="stroke:${bad ? v("risk") : v("line-3")}" stroke-width="${compact ? 1 : 1.5}" ${bad ? 'stroke-dasharray="5 3"' : ""}/>`;
    });
    nodes.forEach((n, i) => {
      const delay = `animation-delay:${100 + i * 30}ms`;
      if (n.kind === "file") {
        const me = n.id === current, r = compact ? 6 : me ? 15 : 12;
        s += `<a href="#/file/${n.id}" class="hov" ${compact ? "" : AW.tip(`${n.score} ${AW.noun(n.score || 3, AW.W.point)}\n${n.id} · ${n.agent}${n.fraud ? ` · ثبت احتياله في ${n.fraud}` : ""}`)} aria-label="${n.id}">
          ${me ? `<circle cx="${n.x}" cy="${n.y}" r="24" style="fill:var(--gold);opacity:.22"/><circle cx="${n.x}" cy="${n.y}" r="20" fill="none" style="stroke:var(--gold)" stroke-width="1.2" stroke-dasharray="3 3"/>` : ""}
          <circle class="pop mk" style="${delay};fill:${colour(n.agent)};stroke:${n.fraud ? v("risk") : v("s1")}" cx="${n.x}" cy="${n.y}" r="${r}" stroke-width="${n.fraud ? (compact ? 2 : 3.5) : 2}"/>
          ${compact ? "" : `<text x="${n.x}" y="${n.y + (me ? 34 : 27)}" font-size="10.5" text-anchor="middle" class="n" style="fill:${n.fraud ? v("risk-text") : v("text-2")}">${n.id.slice(2)}</text>`}</a>`;
      } else if (n.kind === "fraud") {
        const r = compact ? 6 : 10;
        s += `<g class="pop hov" style="${delay}" ${compact ? "" : AW.tip(`حساب ثبت احتياله\n${n.label}، في ${n.date}`)}><rect x="${n.x - r}" y="${n.y - r}" width="${2 * r}" height="${2 * r}" transform="rotate(45 ${n.x} ${n.y})" style="fill:var(--risk);stroke:var(--s1)" stroke-width="2"/>
          ${compact ? "" : `<text x="${n.x}" y="${n.y - 18}" font-size="10.5" text-anchor="middle" font-weight="600" style="fill:var(--risk-text)">${esc(n.label)}</text>`}</g>`;
      } else {
        const r = compact ? 4 : 7;
        s += `<g class="pop hov" style="${delay}" ${compact ? "" : AW.tip(`مشترك بين الملفات\n${n.label}`)}><rect x="${n.x - r}" y="${n.y - r}" width="${2 * r}" height="${2 * r}" rx="2" style="fill:var(--s3);stroke:var(--text-2)" stroke-width="1.5"/>
          ${compact ? "" : `<text x="${n.x}" y="${n.y - 12}" font-size="10" text-anchor="middle">${esc(n.label)}</text>`}</g>`;
      }
    });
    s += "</svg>";
    if (compact) return s;
    const legend = agents.map((a) => `<span><i style="background:${colour(a)};border-radius:50%"></i>ملفات ${a}</span>`).join("") +
      `<span><i style="background:var(--s3);border:1.5px solid var(--text-2)"></i>هاتف أو عنوان أو رقم قومي مشترك</span>` +
      (nodes.some((n) => n.kind === "fraud") ? `<span><i style="background:var(--risk);transform:rotate(45deg) scale(.8)"></i>حساب ثبت احتياله</span>` : "") +
      (nodes.some((n) => n.fraud) ? `<span><i style="background:transparent;border:2.5px solid var(--risk);border-radius:50%"></i>ملف ثبت لاحقًا أنه احتيال</span>` : "") +
      (current ? `<span><i style="background:var(--gold);opacity:.5;border-radius:50%"></i>هذا الملف</span>` : "");
    return s + `<div class="legend" style="margin-top:6px">${legend}</div>`;
  };

  /* A stacked bar of parts, for severity, a plan's routes and a batch's levels */
  C.stack = (parts, h = 14) => {
    const total = parts.reduce((s, p) => s + p[1], 0) || 1;
    return `<div class="stackbar" style="height:${h}px;border-radius:${h}px">${parts.filter((p) => p[1] > 0).map(([label, val, bg], i) =>
      `<span style="flex:${val};background:${bg};animation-delay:${i * 120}ms" ${AW.tip(`${AW.n(val)} · ${Math.round((val / total) * 100)}%\n${label}`)}></span>`).join("")}</div>`;
  };
})();
