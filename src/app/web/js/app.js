/* The shell: the synthetic-data ribbon, the masthead with its folder tabs, the router, the clause drawer,
   search, and the follow-up actions. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = AW.views;
  const NAV = [
    ["#/", "overview", "01", "نظرة عامة"],
    ["#/upload", "upload", "02", "رفع دفعة"],
    ["#/agents", "agents", "03", "الوكلاء", AW.needs.length],
    ["#/plan/" + AW.lastWeek, "plan", "04", "خطة الأسبوع"],
    ["#/cases", "cases", "05", "المتابعة"],
    "gap",
    ["#/checks", "sliders", "06", "الفحوص والأوزان"],
    ["#/report", "report", "07", "تقرير الربع"],
    ["#/audit", "audit", "08", "سجل التدقيق"],
  ];

  function shell() {
    const plan = AW.lastPlan;
    document.getElementById("ribbon").innerHTML = `<div class="in">
      <span class="flag">عرض تجريبي</span><span>بيانات اصطناعية بالكامل، لا بيانات لأي عميل حقيقي. النتائج على سيناريوهات مزروعة، والقرارات محاكاة.</span>
      <span class="end">آخر تشغيل للفحوص <b>${AW.date(plan.end)} · 18:00</b></span></div>`;
    document.getElementById("masthead").innerHTML = `
      <div class="mast">
        <a class="brand" href="#/" aria-label="رقيب الوكلاء، الصفحة الأولى">${AW.mark(48)}
          <span><span class="brand-name">رقيب الوكلاء</span><span class="brand-sub">جودة «اعرف عميلك» لدى الوكلاء المصرفيين<span class="en">AGENT WATCH</span></span></span></a>
        <div class="dateline"><div class="wk">الأسبوع ${plan.week} · ${AW.weekRange(plan.end)}</div><div class="sub">المراجِع: فريق الالتزام · ${AW.count(D.meta.agents, AW.W.agent)} · ${AW.count(D.meta.outlets, AW.W.outlet)}</div></div>
        <form class="search" id="search" role="search">${AW.icon("search", 16)}
          <input id="q" placeholder="رقم ملف أو وكيل أو حالة: F-001706، AG-016" aria-label="بحث" autocomplete="off"><kbd>/</kbd></form>
      </div>
      <nav class="tabs" aria-label="الأقسام">${NAV.map((n) => n === "gap" ? '<span class="gap" aria-hidden="true"></span>'
        : (([href, key, no, label, count]) => `<a href="${href}" data-nav-key="${key}"><span class="no">${no}</span>${label}${count ? `<span class="count">${count}</span>` : ""}</a>`)(n)).join("")}</nav>`;
    document.getElementById("colophon").innerHTML = `<div class="in">
      <div><b>رقيب الوكلاء · Agent Watch</b>منصة لدعم قرار فريق الالتزام: تفحص ملفات الوكلاء، وترتّب ما يستحق المراجعة، وتشرح السبب. لا تمنع عميلًا ولا توقف وكيلًا؛ القرار للمراجِع.</div>
      <div><b>المرجع</b>منشور البنك المركزي المصري بشأن الوكلاء المصرفيين، 3 نوفمبر 2026. اضغط على أي بند في الصفحات لتقرأ نصه.</div>
      <div><b>عن هذا العرض</b>FinYology 2026 · الجامعة المصرية الصينية. بيانات اصطناعية (seed ${D.meta.seed}).
        <button type="button" data-action="reset" class="no-print">إعادة العرض التجريبي إلى بدايته</button></div></div>`;
  }

  function route() { render(false); }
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
    AW.animate(page, quiet);
    if (AW.afterRender) AW.afterRender();
    const key = { undefined: "overview", agent: "agents", file: "agents", group: "overview", case: "cases", checks: "sliders" }[name] || name;
    document.querySelectorAll(".tabs a").forEach((a) => {
      const on = a.dataset.navKey === key;
      a.classList.toggle("on", on);
      on ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current");
    });
    const h1 = page.querySelector("h1, h2");
    document.title = (h1 ? h1.textContent.trim().replace(/\s+/g, " ") + " · " : "") + "رقيب الوكلاء";
    if (!quiet) window.scrollTo(0, 0);
  }
  /* Re-render the current screen in place, without motion, after a decision on the page */
  function refresh() { const y = window.scrollY; render(true); window.scrollTo(0, y); }

  function openClause(no) {
    const c = D.clauses[no];
    const uses = D.checks.filter((k) => k.clause.split(",").map((s) => s.trim()).includes(no));
    document.getElementById("drawer-body").innerHTML = c ? `
      <div class="kicker"><span class="sec">بند</span>منشور البنك المركزي المصري بشأن الوكلاء المصرفيين · 3 نوفمبر 2026</div>
      <h2>البند <span class="ltr">${esc(no)}</span>: ${esc(c.title)}</h2>
      <p class="quote">${esc(c.text)}</p>
      <p class="tiny muted">النص كما ورد في المنشور الرسمي، وقد يكون مقتطعًا من بند أطول. تحقق النظام آليًا من مطابقة كلماته للنص الرسمي.</p>
      ${uses.length ? `<div class="stack" style="gap:0"><h3 style="border-bottom:1px solid var(--ink);padding-bottom:6px;margin-bottom:4px">الفحوص المرتبطة بهذا البند</h3>${uses.map((k) => `<div class="spread small" style="border-bottom:1px dashed var(--rule-2);padding:8px 0"><span>${esc(k.title)}</span>${AW.pts(k.points)}</div>`).join("")}</div>` : ""}`
      : `<h2>البند ${esc(no)}</h2><p class="muted">لا يوجد نص محفوظ لهذا البند في العرض.</p>`;
    const drawer = document.getElementById("drawer");
    drawer.classList.add("open"); drawer.setAttribute("aria-hidden", "false");
    document.getElementById("veil").classList.add("open");
    document.getElementById("drawer-close").focus();
  }
  function closeDrawer() {
    const drawer = document.getElementById("drawer");
    drawer.classList.remove("open"); drawer.setAttribute("aria-hidden", "true");
    document.getElementById("veil").classList.remove("open");
  }

  function search(text) {
    const t = text.trim().toUpperCase().replace(/\s/g, "");
    const pad = (p, n, w) => p + "-" + String(+n).padStart(w, "0");
    let m;
    const go = (hash) => { document.getElementById("q").value = ""; document.activeElement.blur(); location.hash = hash; };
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
    if (/^F-?\d+$/.test(t)) return AW.toast("هذا الملف لا تنبيه عليه ولم يُراجَع، فلا يظهر في العرض.");
    AW.toast("لا نتيجة. جرّب رقم ملف مثل F-001706 أو وكيل مثل AG-016.");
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
    if (a === "print") return window.print();
    if (a === "batch-csv") return AW.batchCsv();
    if (a === "batch-new") { AW.batch = null; sessionStorage.removeItem("agentwatch-last-batch"); route(); return; }
    if (a === "reset") { if (!confirm("إعادة العرض التجريبي إلى بدايته؟ تُمحى القرارات التي اتُّخذت في هذا المتصفح فقط.")) return; AW.store.reset(); sessionStorage.removeItem("agentwatch-last-batch"); location.hash = "#/"; return location.reload(); }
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

  document.addEventListener("click", (e) => {
    const clause = e.target.closest(".clause");
    if (clause) { e.preventDefault(); e.stopPropagation(); return openClause(clause.dataset.clause); }
    const action = e.target.closest("[data-action]");
    if (action) { e.preventDefault(); return act(action); }
    if (e.target.closest("#veil, #drawer-close")) return closeDrawer();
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
  document.addEventListener("submit", (e) => { if (e.target.id === "search") { e.preventDefault(); search(document.getElementById("q").value); } });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeDrawer();
    if (e.key === "/" && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) { e.preventDefault(); document.getElementById("q").focus(); }
  });
  window.addEventListener("hashchange", route);
  shell();
  route();
})();
