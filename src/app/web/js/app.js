/* The shell: the side menu (rail), the top bar with live search and the theme switch, the router, the clause
   drawer, the shared hover note, and the follow-up actions. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = AW.views;
  const NAV = [
    "التشغيل اليومي",
    ["#/", "overview", "01", "نظرة عامة"],
    ["#/upload", "upload", "02", "رفع دفعة"],
    ["#/agents", "agents", "03", "الوكلاء", AW.needs.length],
    ["#/plan/" + AW.lastWeek, "plan", "04", "خطة الأسبوع"],
    ["#/cases", "cases", "05", "المتابعة"],
    "الحوكمة والتقارير",
    ["#/checks", "sliders", "06", "الفحوص والأوزان"],
    ["#/report", "report", "07", "تقرير الربع"],
    ["#/audit", "audit", "08", "سجل التدقيق"],
  ];

  if (AW.en) NAV.forEach((n) => { if (typeof n !== "string") n[3] = AW.t(n[3]); });

  function shell() {
    const plan = AW.lastPlan, m = D.meta;
    const by = (r) => plan.rows.filter((x) => x.route === r).length;
    document.getElementById("rail").innerHTML = `
      <a class="brand" href="#/" aria-label="رقيب الوكلاء، الصفحة الأولى">${AW.mark(46)}
        <span><span class="brand-name">رقيب الوكلاء</span><span class="brand-sub">AGENT WATCH</span></span></a>
      <a class="week-card" href="#/plan/${plan.week}"><div class="ros">${AW.rosette("small")}</div>
        <div class="lbl">دورة المراجعة الحالية</div><div class="wk">الأسبوع ${plan.week}</div><div class="rng">${AW.weekRange(plan.end)}</div>
        <div class="bar"><span style="flex:${by("ranked")};background:var(--r-ranked)"></span><span style="flex:${by("coverage")};background:var(--r-coverage)"></span><span style="flex:${by("random") + by("spare")};background:var(--r-random)"></span></div>
        <div class="meta"><span>${AW.count(m.slots, AW.W.slot)}</span><span>آخر تشغيل 18:00</span></div></a>
      <nav class="nav" aria-label="الأقسام">${NAV.map((n) => typeof n === "string" ? `<div class="nav-label">${n}</div>`
        : (([href, key, no, label, count]) => `<a href="${href}" data-nav-key="${key}">${AW.icon(key, 19)}<span>${label}</span>${count ? `<span class="count" title="يحتاجون مراجعة">${count}</span>` : `<span class="no">${no}</span>`}</a>`)(n)).join("")}</nav>
      <div class="rail-foot">
        <div class="synthetic"><b>عرض تجريبي</b>بيانات اصطناعية بالكامل، لا بيانات لأي عميل حقيقي. النتائج على سيناريوهات مزروعة، والقرارات محاكاة.</div>
        <button type="button" data-action="reset" class="reset no-print">${AW.icon("reset", 14)} إعادة العرض التجريبي إلى بدايته</button>
      </div>`;
    document.getElementById("topbar").innerHTML = `
      <button class="icon-btn menu" type="button" data-ui="menu" aria-label="القائمة">${AW.icon("menu", 20)}</button>
      <div class="where"><span class="t">فريق الالتزام · جودة «اعرف عميلك» لدى الوكلاء المصرفيين</span>
        <span class="s">${AW.count(m.agents, AW.W.agent)} · ${AW.count(m.outlets, AW.W.outlet)} · آخر تشغيل للفحوص ${AW.date(plan.end)}</span></div>
      <div class="grow"></div>
      <form class="search" id="search" role="search" autocomplete="off">${AW.icon("search", 16)}
        <input id="q" placeholder="ابحث عن ملف أو وكيل أو حالة أو صفحة" aria-label="بحث" aria-controls="suggest" aria-autocomplete="list"><kbd>/</kbd>
        <div class="suggest" id="suggest" role="listbox"></div></form>
      <span class="pill" title="كل ما في هذا العرض بيانات اصطناعية"><i></i>عرض تجريبي<span class="long"> · بيانات اصطناعية</span></span>
      <button class="icon-btn lang" type="button" data-ui="lang" lang="${AW.en ? "ar" : "en"}" aria-label="${AW.en ? "العربية" : "English"}">${AW.en ? "ع" : "EN"}</button>
      <button class="icon-btn theme" type="button" data-ui="theme" aria-label="تبديل المظهر بين الداكن والفاتح"><span class="moon">${AW.icon("sun", 18)}</span><span class="sun">${AW.icon("moon", 18)}</span></button>`;
    document.getElementById("colophon").innerHTML = `<div class="in">
      <div><b>رقيب الوكلاء · Agent Watch</b>منصة لدعم قرار فريق الالتزام: تفحص ملفات الوكلاء، وترتّب ما يستحق المراجعة، وتشرح السبب. لا تمنع عميلًا ولا توقف وكيلًا؛ القرار للمراجِع.</div>
      <div><b>المرجع</b>منشور البنك المركزي المصري بشأن الوكلاء المصرفيين، 3 نوفمبر 2026. اضغط على أي بند في الصفحات لتقرأ نصه.</div>
      <div><b>عن هذا العرض</b>FinYology 2026 · الجامعة المصرية الصينية. بيانات اصطناعية بالكامل (seed ${D.meta.seed})، والقرارات محاكاة.</div></div>`;
  }

  function route() { closeMenu(); render(false); }
  function render(quiet) {
    const [path, query] = (location.hash.slice(1) || "/").split("?");
    const q = new URLSearchParams(query || "");
    const [name, arg] = path.split("/").filter(Boolean);
    const table = {
      undefined: () => V.overview(), agents: () => V.agents(q), agent: () => V.agent(arg), file: () => V.file(arg),
      group: () => V.group(arg), plan: () => V.plan(arg), cases: () => V.cases(q), case: () => V.case(arg),
      report: () => V.report(q), audit: () => V.audit(q), checks: () => V.checks(), upload: () => V.upload(),
    };
    const page = document.getElementById("page");
    page.classList.toggle("quiet", quiet);
    AW.afterRender = null;
    page.innerHTML = (table[name] || (() => V.missing("الصفحة")))();
    window.AW_I18N.dom(page);
    AW.paintRosettes(page);
    if (!quiet) window.scrollTo(0, 0);
    AW.animate(page, quiet);
    if (AW.afterRender) AW.afterRender();
    const key = { undefined: "overview", agent: "agents", file: "agents", group: "overview", case: "cases", checks: "sliders" }[name] || name;
    document.querySelectorAll(".nav a").forEach((a) => {
      const on = a.dataset.navKey === key;
      a.classList.toggle("on", on);
      on ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
    });
    const h1 = page.querySelector("h1, h2");
    document.title = (h1 ? h1.textContent.trim().replace(/\s+/g, " ") + " · " : "") + AW.t("رقيب الوكلاء");
  }
  /* Re-render the current screen in place, without motion, after a decision on the page */
  function refresh() { const y = window.scrollY; render(true); window.scrollTo(0, y); }

  /* ---------- the clause drawer and the small-screen menu share the veil ---------- */
  function openClause(no) {
    const c = D.clauses[no];
    const uses = D.checks.filter((k) => k.clause.split(",").map((s) => s.trim()).includes(no));
    document.getElementById("drawer-body").innerHTML = c ? `
      <div class="kicker"><span class="sec">${esc(no)}</span>منشور البنك المركزي المصري بشأن الوكلاء المصرفيين · 3 نوفمبر 2026</div>
      <h2>البند <span class="ltr">${esc(no)}</span>: ${esc(c.title)}</h2>
      <p class="quote">${esc(c.text)}</p>
      ${c.official ? `<details class="official"><summary>Official Arabic text</summary><p class="quote" lang="ar" dir="rtl">${esc(c.official)}</p></details>` : ""}
      <p class="tiny muted">النص كما ورد في المنشور الرسمي، وقد يكون مقتطعًا من بند أطول. تحقق النظام آليًا من مطابقة كلماته للنص الرسمي.</p>
      ${uses.length ? `<div class="uses"><h3>الفحوص المرتبطة بهذا البند</h3>${uses.map((k) => `<div><span>${esc(k.title)}</span>${AW.pts(k.points)}</div>`).join("")}</div>` : ""}`
      : `<h2>البند ${esc(no)}</h2><p class="muted">لا يوجد نص محفوظ لهذا البند في العرض.</p>`;
    const drawer = document.getElementById("drawer");
    drawer.classList.add("open"); drawer.setAttribute("aria-hidden", "false");
    document.getElementById("veil").classList.add("open");
    document.getElementById("drawer-close").focus();
  }
  function closeDrawer() {
    const drawer = document.getElementById("drawer");
    drawer.classList.remove("open"); drawer.setAttribute("aria-hidden", "true");
    if (!document.body.classList.contains("menu-open")) document.getElementById("veil").classList.remove("open");
  }
  function closeMenu() {
    if (!document.body.classList.contains("menu-open")) return;
    document.body.classList.remove("menu-open");
    if (!document.getElementById("drawer").classList.contains("open")) document.getElementById("veil").classList.remove("open");
  }
  function toggleTheme() {
    const html = document.documentElement, next = html.dataset.theme === "light" ? "dark" : "light";
    html.dataset.theme = next;
    try { localStorage.setItem("agentwatch-theme", next); } catch (e) { /* not kept */ }
    document.querySelector('meta[name="theme-color"]').content = next === "light" ? "#ECEBE7" : "#0F1013";
    AW.paintRosettes(document, true);
  }

  /* ---------- search: exact numbers go straight to their page; anything else shows suggestions ---------- */
  function search(text) {
    const t = text.trim().toUpperCase().replace(/\s/g, "");
    const pad = (p, n, w) => p + "-" + String(+n).padStart(w, "0");
    let m;
    const go = (hash) => { document.getElementById("q").value = ""; closeSuggest(); document.activeElement.blur(); location.hash = hash; };
    if (!t) return;
    if (D.files[t]) return go("#/file/" + t);
    if ((m = t.match(/^\d+$/))) {
      if (D.files[pad("F", m[0], 6)]) return go("#/file/" + pad("F", m[0], 6));
      if (AW.agents[pad("AG", m[0], 3)]) return go("#/agent/" + pad("AG", m[0], 3));
    }
    if ((m = t.match(/^F-?(\d+)$/)) && D.files[pad("F", m[1], 6)]) return go("#/file/" + pad("F", m[1], 6));
    if ((m = t.match(/^(?:AG)-?(\d+)$/)) && AW.agents[pad("AG", m[1], 3)]) return go("#/agent/" + pad("AG", m[1], 3));
    if ((m = t.match(/^CASE-?(\d+)$/))) return go("#/case/" + pad("CASE", m[1], 4));
    if ((m = t.match(/^CASE-?S(\d+)$/))) return go("#/case/CASE-S" + String(+m[1]).padStart(3, "0"));
    if ((m = t.match(/^G-?(\d+)$/)) && AW.links[pad("G", m[1], 3)]) return go("#/group/" + pad("G", m[1], 3));
    const first = suggestions(text)[0];
    if (first) return go(first.href);
    if (/^F-?\d+$/.test(t)) return AW.toast("هذا الملف لا تنبيه عليه ولم يُراجَع، فلا يظهر في العرض.");
    AW.toast("لا نتيجة. جرّب رقم ملف مثل F-001706 أو وكيل مثل AG-016.");
  }
  const key = (id) => String(id).toUpperCase().replace(/-0*/g, "");
  function suggestions(text) {
    const raw = text.trim(), t = raw.toUpperCase().replace(/\s/g, ""), digits = /^\d+$/.test(t);
    if (!raw) return [];
    const out = [];
    const score = (id, hay) => {
      const k = key(id);
      if (digits) return k.replace(/\D/g, "").startsWith(t.replace(/^0+/, "")) ? 2 : k.includes(t) ? 1 : 0;
      if (k === key(t) || id === t) return 4;
      if (k.startsWith(key(t))) return 3;
      return hay && hay.toLowerCase().includes(raw.toLowerCase()) ? 1 : 0;
    };
    NAV.filter((n) => typeof n !== "string").forEach(([href, icon, , label]) => { if (label.toLowerCase().includes(raw.toLowerCase())) out.push({ s: 2.5, kind: "صفحة", icon, label, sub: "", href }); });
    D.agents.forEach((a) => { const s = score(a.id, `${a.type} ${a.group} ${a.area}`); if (s) out.push({ s: s + 0.3, kind: "وكيل", icon: "agents", label: a.id, sub: a.group + (a.needsReview ? " · يحتاج مراجعة" : ""), href: "#/agent/" + a.id }); });
    AW.allCases().forEach((c) => { const s = score(c.id); if (s) out.push({ s: s + 0.1, kind: "حالة", icon: "cases", label: c.id, sub: `${AW.ACTIONS[c.action]} · ${AW.STATUS[c.status]}`, href: "#/case/" + c.id }); });
    D.links.forEach((g) => { const s = score(g.id); if (s) out.push({ s, kind: "مجموعة", icon: "group", label: g.id, sub: `${AW.count(g.files, AW.W.file)} مرتبطة`, href: "#/group/" + g.id }); });
    Object.values(D.files).forEach((f) => { const s = score(f.id, f.alerts[0] ? f.alerts[0].title : ""); if (s) out.push({ s: s + 0.2, kind: "ملف", icon: "file", label: f.id, sub: f.alerts[0] ? f.alerts[0].title : f.product, href: "#/file/" + f.id }); });
    return out.sort((a, b) => b.s - a.s || a.label.localeCompare(b.label)).slice(0, 8);
  }
  let active = -1, results = [];
  function showSuggest() {
    const box = document.getElementById("suggest"), text = document.getElementById("q").value;
    results = suggestions(text); active = -1;
    if (!text.trim()) return closeSuggest();
    box.innerHTML = results.length ? `<div class="h">اضغط Enter للذهاب، أو اختر بالأسهم</div>` + results.map((r, i) =>
      `<a href="${r.href}" role="option" data-i="${i}"><span class="ic">${AW.icon(r.icon, 16)}</span><span><span class="${/^[A-Z]/.test(r.label) ? "id" : ""}">${esc(r.label)}</span><span class="sub">${esc(r.sub)}</span></span><span class="k">${r.kind}</span></a>`).join("")
      : '<div class="empty">لا نتيجة. جرّب رقم ملف مثل F-001706 أو وكيل مثل AG-016.</div>';
    box.classList.add("open");
  }
  function closeSuggest() { const box = document.getElementById("suggest"); if (box) box.classList.remove("open"); active = -1; }
  function moveActive(step) {
    const items = [...document.querySelectorAll("#suggest a")];
    if (!items.length) return;
    active = (active + step + items.length) % items.length;
    items.forEach((a, i) => a.classList.toggle("on", i === active));
    items[active].scrollIntoView({ block: "nearest" });
  }

  function caseUpdate(id, patch, eventText) {
    const st = AW.store.state;
    const fresh = st.newCases.find((c) => c.id === id);
    const prev = fresh || st.cases[id] || {};
    const history = (prev.history || []).concat(eventText ? [{ text: eventText, who: patch.by || "مراجِع 1 (أنت)", at: D.meta.dataDate }] : []);
    if (fresh) Object.assign(fresh, patch, { history }); else st.cases[id] = { ...prev, ...patch, history };
    AW.store.event(`${id}: ${eventText}`, patch.by ? { who: patch.by } : {});
    refresh();
    AW.toast(patch.status === "closed" ? "أُغلقت الحالة وسُجّل ذلك في سجل التدقيق." : patch.status === "second_review" ? "أُرسلت الحالة إلى المراجع الثاني." : "حُفظ القرار.");
  }

  function act(el) {
    const a = el.dataset.action;
    if (a === "print") { AW.revealAll(); return window.print(); }
    if (a === "batch-csv") return AW.batchCsv();
    if (a === "batch-new") { AW.batch = null; sessionStorage.removeItem("agentwatch-last-batch"); route(); return; }
    if (a === "reset") { if (!confirm(AW.t("إعادة العرض التجريبي إلى بدايته؟ تُمحى القرارات التي اتُّخذت في هذا المتصفح فقط."))) return; AW.store.reset(); sessionStorage.removeItem("agentwatch-last-batch"); location.hash = "#/"; return location.reload(); }
    if (a === "csv") {
      const p = D.plans.find((x) => x.week === +el.dataset.week);
      const lines = [["week_end", "route", "file_id", "agent_id", "outlet_id", "points", "reason", "simulated_outcome"].join(",")]
        .concat(p.rows.map((r) => [p.end, r.route, r.file, r.agent, r.outlet, r.points, `"${r.why.replace(/"/g, '""')}"`, r.outcome].join(",")));
      const blob = new Blob(["﻿" + lines.join("\n")], { type: "text/csv;charset=utf-8" });
      const link = document.createElement("a");
      link.href = URL.createObjectURL(blob); link.download = `agent-watch-plan-week-${p.week}-synthetic.csv`; link.click();
      AW.store.event(`تنزيل خطة الأسبوع ${p.week} (CSV)`);
      return AW.toast("نُزّلت خطة الأسبوع، وسُجّل التنزيل في سجل التدقيق.");
    }
    if (a === "open-case") {
      const file = el.dataset.file, f = D.files[file];
      const id = "CASE-S" + String(AW.store.state.newCases.length + 1).padStart(3, "0");
      const opened = D.meta.dataDate;
      const recheck = new Date(opened + "T00:00:00"); recheck.setDate(recheck.getDate() + 28);
      AW.store.state.newCases.push({ id, file, agent: f.agent, outlet: f.outlet, opened, outcome: "defect_escalated", action: "coaching",
        status: "open", recheck: recheck.toISOString().slice(0, 10), simulated: false, history: [] });
      AW.store.event(`فتح الحالة ${id} للملف ${file}`, { file });
      location.hash = "#/case/" + id;
      return AW.toast("فُتحت حالة متابعة جديدة.");
    }
    if (a === "pt" || a === "propose" || a === "approve-pt" || a === "reject-pt") {
      const code = el.dataset.code, c = AW.checks[code], st = AW.store.state;
      st.proposals = st.proposals || {};
      if (a === "pt") {
        const now = AW._draft[code] ?? (st.proposals[code] ? st.proposals[code].to : c.points);
        AW._draft[code] = Math.min(6, Math.max(0, now + Number(el.dataset.step)));
        return refresh();
      }
      if (a === "propose") {
        st.proposals[code] = { from: c.points, to: AW._draft[code], status: "pending" };
        delete AW._draft[code];
        AW.store.event(`اقتراح تعديل نقاط «${c.title}» من ${c.points} إلى ${st.proposals[code].to}، بانتظار اعتماد مدير الالتزام`);
        refresh(); return AW.toast("أُرسل الاقتراح لمدير الالتزام.");
      }
      const p = st.proposals[code];
      if (a === "approve-pt") {
        p.status = "approved";
        AW.store.event(`اعتماد تعديل نقاط «${c.title}» من ${p.from} إلى ${p.to}، يُطبَّق في التشغيل الأسبوعي التالي`, { who: "مدير الالتزام" });
        refresh(); return AW.toast("اعتُمد التعديل، ويُطبَّق في التشغيل الأسبوعي التالي.");
      }
      delete st.proposals[code];
      AW.store.event(`رفض اقتراح تعديل نقاط «${c.title}»`, { who: "مدير الالتزام" });
      refresh(); return AW.toast("رُفض الاقتراح.");
    }
    const id = el.dataset.case;
    if (a === "decide") {
      const action = document.getElementById("case-action").value;
      if (action === "escalation") return caseUpdate(id, { action, status: "second_review", firstReviewer: "مراجِع 1" }, "قرار التصعيد، وأُرسلت الحالة إلى المراجع الثاني");
      return caseUpdate(id, { action }, `حُدّد الإجراء: ${AW.ACTIONS[action]}`);
    }
    if (a === "close-case") return caseUpdate(id, { status: "closed" }, "أُغلقت الحالة بعد إعادة الفحص");
    if (a === "escalate") return caseUpdate(id, { action: "escalation", status: "second_review", firstReviewer: "مراجِع 1" }, "تصعيد لأن المخالفة تكررت بعد الإجراء (بند 7-11)");
    if (a === "return") return caseUpdate(id, { status: "open" }, "أعاد المراجع الثاني الحالة إلى المراجع الأول");
    if (a === "approve") {
      const name = (document.getElementById("second-name").value || "").trim();
      const c = AW.allCases().find((x) => x.id === id);
      if (!name) return AW.toast("اكتب اسم المراجع الثاني.");
      if (name === (c.firstReviewer || "مراجِع 1")) return AW.toast("المراجع الثاني يجب أن يكون شخصًا آخر.");
      return caseUpdate(id, { status: "closed", closedBy: name, by: name }, `اعتماد التصعيد من المراجع الثاني: ${name}`);
    }
  }

  /* ---------- the shared hover note, and the gold spotlight on tiles ---------- */
  const tip = document.getElementById("tip");
  let tipFor = null;
  function placeTip(x, y) {
    const w = tip.offsetWidth, h = tip.offsetHeight;
    let left = x - w / 2, top = y - h - 14;
    if (top < 74) top = y + 18;
    left = Math.max(8, Math.min(left, window.innerWidth - w - 8));
    tip.style.left = left + "px"; tip.style.top = top + "px";
  }
  function showTip(el, x, y) {
    if (tipFor !== el) { tip.textContent = el.dataset.tip; tipFor = el; }
    tip.classList.add("show"); tip.setAttribute("aria-hidden", "false");
    placeTip(x, y);
  }
  function hideTip() { if (!tipFor) return; tip.classList.remove("show"); tip.setAttribute("aria-hidden", "true"); tipFor = null; }
  document.addEventListener("pointermove", (e) => {
    const t = e.target.closest && e.target.closest("[data-tip]");
    if (t) showTip(t, e.clientX, e.clientY); else hideTip();
    const g = e.target.closest && e.target.closest(".glow");
    if (g) { const r = g.getBoundingClientRect(); g.style.setProperty("--mx", e.clientX - r.left + "px"); g.style.setProperty("--my", e.clientY - r.top + "px"); }
  }, { passive: true });
  document.addEventListener("focusin", (e) => {
    const t = e.target.closest && e.target.closest("[data-tip]");
    if (t) { const r = t.getBoundingClientRect(); showTip(t, r.left + r.width / 2, r.top); }
  });
  document.addEventListener("focusout", hideTip);
  window.addEventListener("scroll", hideTip, { passive: true });

  /* ---------- events ---------- */
  document.addEventListener("click", (e) => {
    const clause = e.target.closest(".clause");
    if (clause) { e.preventDefault(); e.stopPropagation(); return openClause(clause.dataset.clause); }
    const ui = e.target.closest("[data-ui]");
    if (ui) {
      if (ui.dataset.ui === "theme") return toggleTheme();
      if (ui.dataset.ui === "lang") return window.AW_I18N.setLang(AW.en ? "ar" : "en");
      if (ui.dataset.ui === "menu") { document.body.classList.add("menu-open"); document.getElementById("veil").classList.add("open"); return; }
    }
    const action = e.target.closest("[data-action]");
    if (action) { e.preventDefault(); return act(action); }
    if (e.target.closest("#veil")) { closeMenu(); return closeDrawer(); }
    if (e.target.closest("#drawer-close")) return closeDrawer();
    if (!e.target.closest("#search")) closeSuggest();
    if (e.target.closest("#suggest a")) { document.getElementById("q").value = ""; closeSuggest(); }
    const row = e.target.closest("[data-href]");
    if (row && !e.target.closest("a, button")) location.hash = row.dataset.href;
  });
  document.addEventListener("change", (e) => {
    const nav = e.target.closest("[data-nav]");
    if (nav) {
      const [path, query] = location.hash.slice(1).split("?");
      const q = new URLSearchParams(query || ""); nav.value ? q.set(nav.dataset.nav, nav.value) : q.delete(nav.dataset.nav);
      location.hash = path + "?" + q.toString();
    }
    if (e.target.matches("[data-week]") && e.target.tagName === "SELECT") location.hash = "#/plan/" + e.target.value;
  });
  document.addEventListener("input", (e) => { if (e.target.id === "q") showSuggest(); });
  document.addEventListener("submit", (e) => {
    if (e.target.id !== "search") return;
    e.preventDefault();
    if (active >= 0 && results[active]) { const href = results[active].href; document.getElementById("q").value = ""; closeSuggest(); document.activeElement.blur(); location.hash = href; return; }
    search(document.getElementById("q").value);
  });
  document.addEventListener("keydown", (e) => {
    if (e.target.id === "q") {
      if (e.key === "ArrowDown") { e.preventDefault(); return moveActive(1); }
      if (e.key === "ArrowUp") { e.preventDefault(); return moveActive(-1); }
      if (e.key === "Escape") { closeSuggest(); return e.target.blur(); }
    }
    if (e.key === "Escape") { closeDrawer(); closeMenu(); }
    const typing = /INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName);
    if ((e.key === "/" && !typing) || (e.key.toLowerCase() === "k" && (e.ctrlKey || e.metaKey))) { e.preventDefault(); document.getElementById("q").focus(); }
  });
  window.addEventListener("hashchange", route);
  shell();
  AW.paintRosettes(document.getElementById("rail"));
  route();
  if (document.fonts && window.ScrollTrigger) document.fonts.ready.then(() => window.ScrollTrigger.refresh());
})();
