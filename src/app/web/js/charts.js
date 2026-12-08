/* Hand-drawn SVG charts: weekly columns, an agent's months, the governorate tiles, method bars and the link graph. */
(function () {
  const AW = window.AW;
  const C = (AW.chart = {});
  const INK = "#E8EEF9", RISK = "#F87171", RULE = "#1E2C4A", SOFT = "#34507F", MUTED = "#8C9BB8", CARD = "#0D182E";

  C.weekly = (weekly) => {
    const W = 1000, H = 230, L = 40, R = 12, T = 16, B = 32, n = weekly.length;
    const max = Math.max(...weekly.map((w) => w.flagged)) * 1.18;
    const x = (i) => L + (i / (n - 1)) * (W - L - R), y = (v) => T + (H - T - B) * (1 - v / max);
    const line = (key) => weekly.map((w, i) => (i ? "L" : "M") + x(i).toFixed(1) + " " + y(w[key]).toFixed(1)).join("");
    let s = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="ملفات عليها تنبيه ومشكلات اكتشفها المراجعون في كل أسبوع" style="direction:ltr">
      <defs><linearGradient id="wk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4F8CFF" stop-opacity=".42"/><stop offset="1" stop-color="#4F8CFF" stop-opacity="0"/></linearGradient></defs>`;
    [0, 0.5, 1].forEach((f) => {
      const v = Math.round((max / 1.18) * f);
      s += `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="${RULE}" stroke-dasharray="3 5"/><text x="${L - 8}" y="${y(v) + 4}" font-size="11" fill="${MUTED}" text-anchor="end" class="chart-num">${v}</text>`;
    });
    s += `<path d="${line("flagged")}L${x(n - 1)} ${y(0)}L${x(0)} ${y(0)}Z" fill="url(#wk)"/><path d="${line("flagged")}" fill="none" stroke="#4F8CFF" stroke-width="2.5" stroke-linejoin="round"/>`;
    s += `<path d="${line("found")}" fill="none" stroke="#E2C277" stroke-width="2" stroke-dasharray="6 5"/>`;
    weekly.forEach((w, i) => {
      s += `<circle cx="${x(i)}" cy="${y(w.flagged)}" r="3.2" fill="#0D182E" stroke="#4F8CFF" stroke-width="2"><title>الأسبوع ${w.week}: ${w.flagged} ملفًا عليها تنبيه، و${w.found} مشكلة اكتشفها المراجعون</title></circle>`;
      const m = w.end.slice(5, 7);
      if (i === 0 || weekly[i - 1].end.slice(5, 7) !== m) s += `<text x="${x(i)}" y="${H - 8}" font-size="12" fill="${MUTED}" text-anchor="middle">${AW.shortMonth(w.end)}</text>`;
    });
    return s + "</svg>";
  };

  C.monthly = (monthly) => {
    const W = 520, H = 180, L = 30, R = 6, T = 12, B = 28;
    const max = Math.max(...monthly.map((m) => m.files)) * 1.12;
    const bw = (W - L - R) / monthly.length;
    const y = (v) => T + (H - T - B) * (1 - v / max);
    let s = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="ملفات الوكيل شهريًا وما عليه تنبيه منها" style="direction:ltr">`;
    s += `<line x1="${L}" x2="${W - R}" y1="${y(0)}" y2="${y(0)}" stroke="${RULE}"/>`;
    monthly.forEach((m, i) => {
      const x = L + i * bw;
      s += `<rect x="${x + bw * 0.18}" y="${y(m.files)}" width="${bw * 0.64}" height="${y(0) - y(m.files)}" fill="#1F3866"/>`;
      s += `<rect x="${x + bw * 0.18}" y="${y(m.flagged)}" width="${bw * 0.64}" height="${y(0) - y(m.flagged)}" fill="${RISK}"/>`;
      s += `<text x="${x + bw / 2}" y="${y(m.files) - 5}" font-size="11" fill="${INK}" text-anchor="middle" class="chart-num">${m.files}</text>`;
      if (m.flagged) s += `<text x="${x + bw / 2}" y="${y(m.flagged) - 4}" font-size="10" fill="#fff" text-anchor="middle" class="chart-num" ${y(0) - y(m.flagged) < 16 ? 'style="display:none"' : ""}>${m.flagged}</text>`;
      s += `<text x="${x + bw / 2}" y="${H - 8}" font-size="11" fill="${MUTED}" text-anchor="middle">${AW.shortMonth(m.m)}</text>`;
    });
    return s + "</svg>";
  };

  const SHORT = { "الوادي الجديد": "الوادي", "البحر الأحمر": "الأحمر", "كفر الشيخ": "كفر الشيخ", "شمال سيناء": "ش. سيناء", "جنوب سيناء": "ج. سيناء", "الإسماعيلية": "الإسماعيلية", "الإسكندرية": "الإسكندرية" };
  C.tiles = (govs) => {
    const cells = govs.map((g) => {
      const cls = g.needReview ? "hot" : g.outlets ? "has" : "";
      const tip = `${g.name}: ${g.outlets} منفذ، ${g.agents} وكيل، ${g.needReview} يحتاج مراجعة، ${AW.n(g.files)} ملف`;
      return `<div class="tile ${cls}" style="grid-column:${g.col};grid-row:${g.row}" title="${AW.esc(tip)}"><span>${AW.esc(SHORT[g.name] || g.name.replace(/^ال/, ""))}</span><b>${g.needReview || (g.outlets ? g.outlets : "")}</b></div>`;
    }).join("");
    return `<div class="tiles" role="img" aria-label="خريطة مربعات لمحافظات مصر">${cells}</div>
      <div class="legend" style="justify-content:center"><span><i style="background:#E5484D"></i>فيها وكيل يحتاج مراجعة (الرقم: عدد الوكلاء)</span><span><i style="background:#1F3866"></i>فيها منافذ (الرقم: المنافذ)</span><span><i style="background:#111C33;border:1px solid #24324F"></i>بلا منافذ</span></div>`;
  };

  C.methods = (methods) => {
    const NAMES = { "random review": "مراجعة عشوائية", "rules only": "القواعد وحدها", "rules + links": "القواعد والروابط", "Agent Watch plan": "خطة رقيب الوكلاء" };
    const max = Math.max(...methods.map((m) => m.found));
    return `<div class="bars">${methods.map((m) => `
      <div class="bar-row" style="grid-template-columns:120px 1fr 92px"><span>${NAMES[m.method] || m.method}</span>
        <div class="b"><span style="width:${(m.found / max) * 100}%;background:${m.method === "Agent Watch plan" ? "#E2C277" : m.method === "random review" ? "#5B6B8C" : "#4F8CFF"}"></span></div>
        <span class="num nowrap">${m.found} <span class="muted small">(${Math.round(m.perReview * 100)}%)</span></span></div>`).join("")}</div>`;
  };

  /* Link graph: files (circles, one colour per agent), the phones, addresses and IDs they share, and fraud accounts */
  const PALETTE = ["#4F8CFF", "#34D399", "#FBBF24", "#A78BFA", "#22D3EE", "#F472B6"];
  C.graph = (group, current) => {
    const nodes = group.nodes.map((n, i) => ({ ...n, i }));
    const idx = Object.fromEntries(nodes.map((n) => [n.id, n]));
    const edges = group.edges.map((e) => [idx[e.from], idx[e.to]]).filter((e) => e[0] && e[1]);
    const W = 680, H = 380, k = Math.sqrt((W * H) / nodes.length) * 0.55;
    nodes.forEach((n, i) => { const a = (2 * Math.PI * i) / nodes.length; n.x = W / 2 + Math.cos(a) * 140; n.y = H / 2 + Math.sin(a) * 110; });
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
    const xs = nodes.map((n) => n.x), ys = nodes.map((n) => n.y);
    const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    const sc = Math.min((W - 120) / Math.max(x1 - x0, 1), (H - 90) / Math.max(y1 - y0, 1), 1.6);
    nodes.forEach((n) => { n.x = 60 + (n.x - x0) * sc + ((W - 120) - (x1 - x0) * sc) / 2; n.y = 40 + (n.y - y0) * sc + ((H - 90) - (y1 - y0) * sc) / 2; });
    const agents = [...new Set(nodes.filter((n) => n.kind === "file").map((n) => n.agent))];
    const colour = (a) => PALETTE[agents.indexOf(a) % PALETTE.length];
    let s = `<svg viewBox="0 0 ${W} ${H}" width="100%" role="img" aria-label="رسم الروابط بين ملفات المجموعة ${group.id}" style="direction:ltr">`;
    edges.forEach(([p, q]) => { s += `<line x1="${p.x}" y1="${p.y}" x2="${q.x}" y2="${q.y}" stroke="${q.kind === "fraud" || p.kind === "fraud" ? RISK : "#3A4E78"}" stroke-width="1.6"/>`; });
    nodes.forEach((n) => {
      if (n.kind === "file") {
        const me = n.id === current;
        s += `<a href="#/file/${n.id}"><title>${n.id} · ${n.agent} · ${n.score} نقاط${n.fraud ? ` · ثبت احتياله في ${n.fraud}` : ""}</title>
          ${me ? `<circle cx="${n.x}" cy="${n.y}" r="21" fill="none" stroke="${INK}" stroke-width="1.2" stroke-dasharray="3 3"/>` : ""}
          <circle cx="${n.x}" cy="${n.y}" r="${me ? 15 : 12}" fill="${colour(n.agent)}" stroke="${n.fraud ? RISK : CARD}" stroke-width="${n.fraud ? 3.5 : 2}"/>
          <text x="${n.x}" y="${n.y + (me ? 33 : 27)}" font-size="10.5" fill="${n.fraud ? RISK : INK}" text-anchor="middle" font-family="Consolas, monospace">${n.id.slice(2)}</text></a>`;
      } else if (n.kind === "fraud") {
        s += `<g><title>${AW.esc(n.label)}، ثبت احتياله في ${n.date}</title><rect x="${n.x - 9}" y="${n.y - 9}" width="18" height="18" transform="rotate(45 ${n.x} ${n.y})" fill="${RISK}"/>
          <text x="${n.x}" y="${n.y - 16}" font-size="10.5" fill="${RISK}" text-anchor="middle">${AW.esc(n.label)}</text></g>`;
      } else {
        s += `<g><title>${AW.esc(n.label)}</title><rect x="${n.x - 7}" y="${n.y - 7}" width="14" height="14" rx="3" fill="${CARD}" stroke="${INK}" stroke-width="1.5"/>
          <text x="${n.x}" y="${n.y - 12}" font-size="10" fill="${MUTED}" text-anchor="middle">${AW.esc(n.label)}</text></g>`;
      }
    });
    s += "</svg>";
    const legend = agents.map((a) => `<span><i style="background:${colour(a)};border-radius:50%"></i>${a}</span>`).join("") +
      `<span><i style="background:${CARD};border:1.5px solid ${INK}"></i>هاتف أو عنوان أو رقم قومي مشترك</span>` +
      (nodes.some((n) => n.kind === "fraud") ? `<span><i style="background:${RISK};transform:rotate(45deg)"></i>حساب ثبت احتياله</span>` : "") +
      (nodes.some((n) => n.fraud) ? `<span><i style="background:${CARD};border:2.5px solid ${RISK};border-radius:50%"></i>ملف ثبت لاحقًا أنه حساب احتيال</span>` : "") +
      (current ? `<span><i style="border:1.2px dashed ${INK};border-radius:50%;background:transparent"></i>هذا الملف</span>` : "");
    return s + `<div class="legend">${legend}</div>`;
  };
})();
