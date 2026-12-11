/* Screen 05: follow-up. The cases sit in three folders (open, waiting for a second reviewer, closed);
   a case page shows its path, the recheck after the action, and the reviewer's controls. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = AW.views;
  const statusTag = (s) => `<span class="tag ${s === "closed" ? "plain" : s === "second_review" ? "amber" : "risk"}">${AW.STATUS[s]}</span>`;

  V.cases = (q) => {
    const action = q.get("action") || "";
    const all = AW.allCases();
    const list = all.filter((c) => !action || (action === "recurring" ? (c.recheckResult || {}).status === "recurring" : c.action === action))
      .sort((a, b) => b.opened.localeCompare(a.opened));
    const lane = (s, limit, cls = "") => {
      const items = list.filter((c) => c.status === s);
      return `<div class="lane ${cls}"><div class="lane-tab">${AW.STATUS[s]} <span class="c">${items.length}</span></div>
        ${items.slice(0, limit).map((c) => `<a class="case-card ${c.outcome}" href="#/case/${c.id}">
          <div class="spread"><span class="id">${c.id}</span><span class="row" style="gap:5px">${AW.recheckTag(c)}${AW.outcomeTag(c.outcome)}</span></div>
          <div class="act">${esc(AW.ACTIONS[c.action])}</div>
          <div class="spread tiny muted"><span>${AW.id(c.file)} · ${AW.id(c.agent)}</span><span>${AW.date(c.opened)}</span></div></a>`).join("")
          || '<p class="small muted" style="text-align:center;padding:16px 0">لا حالات هنا.</p>'}
        ${items.length > limit ? `<div class="more-n">و${AW.count(items.length - limit, AW.W.case)} أخرى في هذا الملف</div>` : ""}</div>`;
    };
    const count = (s) => all.filter((c) => c.status === s).length;
    const recurring = all.filter((c) => (c.recheckResult || {}).status === "recurring").length;
    const link = (v) => "#/cases" + (v ? "?action=" + v : "");
    return `
    ${AW.ph({ sec: "05", kicker: "المتابعة · بند 7-11", title: "من المراجعة إلى الإجراء",
      lede: "كل مشكلة يجدها المراجع تفتح حالة متابعة: توجيه أو تصحيح أو تصعيد. بعد الإجراء تعيد المنصة فحص ملفات الوكيل الجديدة. <b>التصعيد لا يُغلق إلا بموافقة مراجع ثانٍ.</b>" })}
    ${AW.ledger([
      AW.fig("حالات مفتوحة", count("open"), "تنتظر إجراء أو إعادة فحص"),
      AW.fig("بانتظار المراجع الثاني", count("second_review"), "تصعيد يحتاج اعتمادًا ثانيًا"),
      AW.fig("حالات مغلقة", count("closed"), "أُغلقت بعد إعادة الفحص", { tone: "ok" }),
      AW.fig("تكررت بعد الإجراء", recurring, "المخالفة رجعت أعلى من المماثلين", { tone: "risk" }),
    ])}
    <div class="spread">
      <div class="seg" role="group" aria-label="نوع الإجراء">${[["", "كل الإجراءات"], ["coaching", "توجيه"], ["correction", "تصحيح"], ["escalation", "تصعيد"], ["recurring", "تكررت بعد الإجراء"]]
        .map(([v, t]) => `<a href="${link(v)}" class="${v === action ? "on" : ""}">${t}</a>`).join("")}</div>
      <span class="small muted">الحالات مبنية على قرارات مراجعين محاكاة. ما تفعله هنا يُحفظ في هذا المتصفح فقط.</span>
    </div>
    <div class="board">${lane("open", 10)}${lane("second_review", 10, "second")}${lane("closed", 8, "done")}</div>`;
  };

  V.case = (id) => {
    const c = AW.allCases().find((x) => x.id === id);
    if (!c) return V.missing("الحالة");
    const f = D.files[c.file], a = AW.agents[c.agent] || { group: "" };
    const h = c.history || [];
    const r = c.recheckResult || {};
    const steps = [
      c.simulated === false
        ? { t: `فُتحت يدويًا من صفحة الملف`, s: `${AW.date(c.opened)} · أنت، في هذه الجلسة` }
        : { t: "فُتحت من مراجعة الأسبوع", s: `${AW.date(c.opened)} · ${AW.outcomeTag(c.outcome)} · مراجِع (محاكاة)` },
      { t: `الإجراء: ${esc(AW.ACTIONS[c.action])}`, s: c.action === "escalation" ? "التصعيد قد ينتهي بإجراء ضد الوكيل، فلا يُعتمد إلا بمراجع ثانٍ" : "إجراء تصحيحي، لا يمس عقد الوكيل" },
      ...h.map((x) => ({ t: esc(x.text), s: `${esc(x.who)} · ${AW.date(x.at)}` })),
      c.status === "closed" ? { t: "أُغلقت الحالة", s: c.closedBy ? `اعتمدها ${esc(c.closedBy)}` : r.status === "stopped" ? "بعد إعادة الفحص: رجعت المخالفة لمستوى المماثلين" : `بعد إعادة الفحص في ${AW.date(c.recheck)}` }
        : c.status === "second_review" ? { wait: true, t: "بانتظار اعتماد المراجع الثاني", s: "لا يُعتمد التصعيد بقرار شخص واحد" }
        : r.status === "recurring" ? { wait: true, t: "إعادة الفحص: المخالفة تكررت بعد الإجراء", s: "يُقترح التصعيد (بند 7-11)" }
        : { wait: true, t: `إعادة الفحص في ${AW.date(c.recheck)}`, s: "تفحص المنصة ملفات الوكيل الجديدة لتتأكد أن المخالفة لم تتكرر" },
    ];
    const controls = c.status === "closed" ? "" : c.status === "second_review" ? AW.panel("اعتماد المراجع الثاني", `
        <label class="field">اسم المراجع الثاني <input id="second-name" class="input" placeholder="مثال: مراجِع 2" autocomplete="off"></label>
        <div class="row"><button class="btn" type="button" data-action="approve" data-case="${c.id}">${AW.icon("check", 16)} اعتماد وإغلاق</button>
          <button class="btn ghost" type="button" data-action="return" data-case="${c.id}">إعادة إلى المراجع الأول</button></div>
        <p class="tiny muted">يجب أن يختلف عن المراجع الأول (${esc(c.firstReviewer || "مراجِع 1")}).</p>`, { cls: "tint-amber" })
      : AW.panel("قرار المراجع الأول", `
        <label class="field">الإجراء <select id="case-action">${Object.entries(AW.ACTIONS).map(([k, v]) => `<option value="${k}" ${k === c.action ? "selected" : ""}>${v}</option>`).join("")}</select></label>
        <div class="row"><button class="btn" type="button" data-action="decide" data-case="${c.id}">حفظ القرار</button>
          <button class="btn ghost" type="button" data-action="close-case" data-case="${c.id}">إغلاق بعد إعادة الفحص</button></div>
        <p class="tiny muted">اختيار «تصعيد» يرسل الحالة إلى مراجع ثانٍ بدل إغلاقها.</p>`);
    const stamp = c.status === "closed" ? AW.stamp("مغلقة", "ok") : c.status === "second_review" ? AW.stamp("بانتظار مراجع ثانٍ", "amber") : r.status === "recurring" ? AW.stamp("تكررت", "") : statusTag(c.status);
    return `
    ${AW.ph({ crumbs: [["الحالات", "#/cases"], [c.id]], sec: "05", kicker: `حالة متابعة<span class="dot"></span><span class="mute">${c.simulated ? "مبنية على قرار محاكاة" : "فُتحت في هذه الجلسة"}</span>`,
      title: esc(AW.ACTIONS[c.action]),
      lede: `الملف ${AW.fileLink(c.file)} لدى الوكيل ${AW.agentLink(c.agent)} (${esc(a.group)}).${f && f.alerts[0] ? ` السبب: ${esc(f.alerts[0].title)}.` : ""}`, aside: stamp })}
    <div class="split">
      <div class="main">
        ${AW.panel("مسار الحالة", `<div class="timeline">${steps.map((s) => `<div class="tl ${s.wait ? "wait" : ""}"><div class="t">${s.t}</div><div class="small muted">${s.s}</div></div>`).join("")}</div>`)}
        ${AW.recheckCard(c)}
        ${f ? AW.panel("أسباب الملف", AW.reasons(f.alerts), { aside: `<a class="more" href="#/file/${c.file}">فتح الملف ${AW.icon("arrow", 14)}</a>` }) : ""}
      </div>
      <aside class="side">${controls}
        ${AW.panel("بيانات الحالة", `<dl class="facts"><dt>رقم الحالة</dt><dd class="id">${c.id}</dd><dt>فُتحت</dt><dd>${AW.date(c.opened)}</dd><dt>إعادة الفحص</dt><dd>${AW.date(c.recheck)}</dd>
          <dt>نتيجة المراجعة</dt><dd>${AW.outcomeTag(c.outcome)}</dd><dt>الحالة</dt><dd>${statusTag(c.status)}</dd><dt>المسؤول</dt><dd>${esc(c.owner || "فريق الالتزام")}</dd></dl>`)}
      </aside>
    </div>`;
  };
})();
