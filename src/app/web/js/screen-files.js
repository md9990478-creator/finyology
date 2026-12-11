/* Screens: one customer file (its reasons read like a charge sheet), a group of linked files, and the
   weekly audit plan (screen 04). */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = AW.views;
  const DOC = { ok: ["وصل في الموعد", "var(--ok)"], late: ["وصل متأخرًا", "var(--risk)"], overdue: ["لم يصل وتجاوز الموعد", "var(--risk)"], waiting: ["لم يصل، والموعد لم يحن", "var(--text-3)"] };
  const reasons = (alerts) => alerts.length ? `<ol class="charges">${alerts.map((x) => `<li>${AW.pts(x.points, "big")}
      <div><div class="t">${esc(x.title)}</div><div class="d">${AW.linkIds(esc(x.detail))}</div></div>${AW.clauses(x.clause)}</li>`).join("")}</ol>`
    : '<p class="muted">لم تجد الفحوص شيئًا. وصل هذا الملف إلى خطة المراجعة عبر التغطية أو الاختيار العشوائي.</p>';
  AW.reasons = reasons;

  V.file = (id) => {
    const f = D.files[id];
    if (!f) return V.missing("الملف");
    const a = AW.agents[f.agent] || { group: "" }, g = f.group ? AW.links[f.group] : null;
    const c = AW.allCases().find((x) => x.file === id);
    const docs = f.docs.map((d) => {
      const max = Math.max(d.days, 30) * 1.2, [label, tone] = DOC[d.status] || ["", "var(--text-3)"];
      return `<div class="doc"><span class="name">${esc(d.type)}</span><span class="small" style="color:${tone === "var(--risk)" ? "var(--risk-text)" : tone};font-weight:600">${label}</span>
        <div class="bar"><span style="width:${(d.days / max) * 100}%;background:${tone}"></span><em style="inset-inline-start:${(30 / max) * 100}%"></em></div>
        <span class="small muted">${d.received ? `وصل ${AW.date(d.received)} بعد ${AW.count(d.days, AW.W.workday)}` : `${AW.count(d.days, AW.W.workday)} حتى ${AW.date(D.meta.dataDate)}`}</span><span class="small muted">الموعد ${AW.date(d.due)}</span></div>`;
    }).join("");
    const hi = f.score >= 4;
    const score = `<div class="scorebox">${hi ? AW.stamp("أولوية", "") : ""}${AW.gauge(f.score, 8, { label: `${AW.noun(f.score || 3, AW.W.point)} أدلة`, tone: hi ? "var(--risk)" : f.score >= 2 ? "var(--warn)" : "var(--gold)" })}</div>`;
    return `
    ${AW.ph({ crumbs: [["الوكلاء", "#/agents"], [f.agent, `#/agent/${f.agent}`], [id]], sec: "F",
      kicker: `ملف عميل · ${esc(f.product)}${f.batch ? `<span class="dot"></span><span class="mute">من الدفعة <span class="ltr">${esc(f.batch)}</span></span>` : ""}`,
      title: f.alerts.length ? esc(f.alerts[0].title) : "لا تنبيهات على هذا الملف",
      lede: `قدّمه الوكيل ${AW.agentLink(f.agent)} (${esc(a.group)}) في المنفذ ${AW.id(f.outlet)}، ${esc(f.gov)}، يوم ${f.day} ${AW.date(f.when)} الساعة <span class="ltr">${f.when.slice(11)}</span>.`,
      aside: score })}
    <div class="split">
      <div class="main">
        ${AW.panel("لماذا هذا الملف", reasons(f.alerts), { n: f.alerts.length ? AW.count(f.alerts.length, AW.W.alert) : "",
          foot: "كل سبب مربوط ببند من المنشور؛ اضغط على البند لتقرأ نصه. النقاط أوزان تجريبية يتفق عليها البنك." })}
        ${AW.panel("المستندات المطلوبة لهذه الخدمة", docs, { aside: AW.clauses("10-11") })}
        ${g ? AW.panel(`روابط هذا الملف · المجموعة ${esc(g.id.replace("B:", ""))}`, `
          <p class="small soft">${AW.count(g.files, AW.W.file)} لـ${AW.count(g.families, AW.W.family)} لدى ${g.agents.length === 1 ? "وكيل واحد" : AW.count(g.agents.length, AW.W.agent)}. اضغط على ملف لفتحه.</p>${AW.chart.graph(g, id)}`,
          { aside: `<a class="more" href="#/group/${g.id}">فتح المجموعة ${AW.icon("arrow", 14)}</a>` }) : ""}
      </div>
      <aside class="side">
        ${AW.panel("المراجعة", `${f.review ? `<div class="spread"><span>الأسبوع ${f.review.week} · ${esc(f.review.route)}</span>${AW.outcomeTag(f.review.code)}</div>
            <p class="tiny muted">قرار مراجِع محاكى من البيانات الاصطناعية.</p>` : '<p class="small muted">لم يُراجَع هذا الملف بعد.</p>'}
          ${c ? `<a class="btn ghost" href="#/case/${c.id}">${AW.icon("cases", 16)} حالة المتابعة ${c.id}</a>` : `<button class="btn" type="button" data-action="open-case" data-file="${id}">${AW.icon("cases", 16)} فتح حالة متابعة</button>`}`,
          { cls: f.review && f.review.code === "fraud_suspected" ? "tint-risk" : "" })}
        ${AW.panel("العميل", `<dl class="facts">
          <dt>رقم العميل</dt><dd class="id">${f.customer}</dd><dt>الرقم القومي</dt><dd>${AW.redact(f.nid)}</dd>
          <dt>النوع والعمر</dt><dd>${f.gender} · ${f.age ? AW.count(f.age, AW.W.year) : "العمر غير معروف"}</dd><dt>الهاتف</dt><dd class="ltr">${f.phone}</dd>
          <dt>من قدّم الملف</dt><dd>${f.proxy ? '<span class="tag risk">وكيل بتوكيل</span>' : "صاحب الحساب"}</dd></dl>`,
          { foot: "بيانات اصطناعية. لا يُعرض الرقم القومي كاملًا أبدًا." })}
        ${AW.panel("التحقق من الهوية", `<dl class="facts"><dt>الطريقة</dt><dd>${esc(f.route)}</dd><dt>النتيجة</dt><dd>${esc(f.result)}</dd></dl>`)}
        ${AW.panel("المنفذ", `<dl class="facts"><dt>المنفذ</dt><dd class="id">${f.outlet}</dd><dt>المكان</dt><dd>${esc(f.gov)} · ${esc(f.area)}${f.mobile ? " · وحدة متنقلة" : ""}</dd>
          <dt>الأيام</dt><dd class="small">${esc(f.hours.split(" · ")[0])}</dd><dt>الساعات</dt><dd><span class="ltr">${esc(f.hours.split(" · ")[1] || "")}</span></dd></dl>`, { aside: AW.clauses("10-16") })}
      </aside>
    </div>`;
  };

  V.group = (id) => {
    const g = AW.links[id];
    if (!g) return V.missing("المجموعة");
    const files = g.nodes.filter((n) => n.kind === "file");
    const fraud = g.nodes.some((n) => n.kind === "fraud" || n.fraud);
    return `
    ${AW.ph({ crumbs: [["نظرة عامة", "#/"], [id.replace("B:", "")]], sec: "G", kicker: "روابط بين الملفات · بند 7-7",
      title: `المجموعة <span class="id gold-text" style="font-size:30px">${esc(id.replace("B:", ""))}</span>`,
      lede: `${AW.count(g.files, AW.W.file)} لـ${AW.count(g.families, AW.W.family)} لا صلة بينها، يجمعها هاتف أو عنوان أو رقم قومي مشترك، لدى ${g.agents.length === 1 ? "وكيل واحد" : AW.count(g.agents.length, AW.W.agent)}. الروابط داخل العائلة الواحدة مستبعدة، وجهاز الوكيل نفسه ليس علامة خطر.`,
      aside: fraud ? AW.stamp("احتيال مؤكد", "", "في المجموعة") : "" })}
    <div class="split">
      <div class="main">
        ${AW.panel("رسم الروابط", AW.chart.graph(g, null))}
        ${AW.panel("ملفات المجموعة", `<div class="scroll-x"><table><thead><tr><th>الملف</th><th>الوكيل</th><th>العائلة</th><th>النقاط</th><th>السبب الأول</th></tr></thead>
          <tbody>${files.map((n) => { const f = D.files[n.id]; return `<tr class="row-link" data-href="#/file/${n.id}"><td>${AW.fileLink(n.id)}${n.fraud ? ' <span class="tag risk">احتيال</span>' : ""}</td><td>${AW.agentLink(n.agent)}</td><td class="id">${esc(n.family)}</td>
            <td>${AW.pts(n.score)}</td><td>${f && f.alerts[0] ? esc(f.alerts[0].title) : "—"}</td></tr>`; }).join("")}</tbody></table></div>`, { flush: true, n: AW.count(files.length, AW.W.file) })}
      </div>
      <div class="side">${groupSide(g, files)}</div>
    </div>`;
  };

  /* The group's side column: what joins the files, and which were later confirmed as fraud */
  function groupSide(g, files) {
    const shared = g.nodes.filter((n) => n.kind !== "file" && n.kind !== "fraud");
    const later = files.filter((n) => n.fraud).sort((a, b) => (a.fraud < b.fraud ? -1 : 1));
    return `${AW.panel("ملخص المجموعة", `<dl class="facts">
        <dt>الملفات</dt><dd class="num">${g.files}</dd><dt>العائلات</dt><dd class="num">${g.families}</dd>
        <dt>${g.agents.length === 1 ? "الوكيل" : "الوكلاء"}</dt><dd>${g.agents.map((a) => AW.agentLink(a)).join("، ")}</dd>
        <dt>ثبت احتيالها لاحقًا</dt><dd class="num" style="${later.length ? "color:var(--risk-text);font-weight:700" : ""}">${later.length} من ${files.length}</dd></dl>`, { aside: AW.clauses("7-7") })}
      ${AW.panel("ما يجمع الملفات", `<div class="stack" style="gap:8px">${shared.map((n) => `<div class="spread"><span class="small">${esc(n.label)}</span>
          <span class="small muted">${AW.count(g.edges.filter((e) => e.from === n.id || e.to === n.id).length, AW.W.file)}</span></div>`).join("")}</div>
        <p class="small muted" style="margin-top:12px">الروابط داخل العائلة الواحدة مستبعدة. جهاز الوكيل نفسه لا يُحسب رابطًا.</p>`)}
      ${later.length ? AW.panel("ثبت احتيالها لاحقًا", `<div class="timeline risk">${later.map((n) => `<div class="tl"><div class="t">${AW.fileLink(n.id)} <span class="small soft">لدى ${esc(n.agent)}</span></div>
          <div class="small muted">${AW.date(n.fraud)}</div></div>`).join("")}</div>`, { cls: "tint-risk" }) : ""}`;
  }

  V.plan = (week) => {
    const w = Math.min(Math.max(+week || AW.lastWeek, 1), AW.lastWeek);
    const plan = D.plans.find((p) => p.week === w);
    const by = (r) => plan.rows.filter((x) => x.route === r);
    const found = plan.rows.filter((r) => r.outcome !== "no_problem").length;
    const nav = `<div class="row no-print" style="gap:8px">
        <a class="icon-btn" href="#/plan/${w - 1}" aria-label="الأسبوع السابق" ${w <= 1 ? 'style="visibility:hidden"' : ""}>${AW.icon("back")}</a>
        <select data-week aria-label="اختر الأسبوع">${D.plans.map((p) => `<option value="${p.week}" ${p.week === w ? "selected" : ""}>الأسبوع ${p.week} · ${AW.dayMonth(p.end)}</option>`).join("")}</select>
        <a class="icon-btn" href="#/plan/${w + 1}" aria-label="الأسبوع التالي" ${w >= AW.lastWeek ? 'style="visibility:hidden"' : ""}>${AW.icon("next")}</a>
        <button class="btn ghost" type="button" data-action="csv" data-week="${w}">${AW.icon("download", 16)} تنزيل CSV</button></div>`;
    const route = (r, title, text, colour, n) => `<div style="padding:20px 22px;display:flex;flex-direction:column;gap:6px;box-shadow:inset 0 3px 0 ${colour}">
        <div class="spread"><span style="font-weight:600;display:inline-flex;align-items:center;gap:8px"><i style="width:9px;height:9px;border-radius:3px;background:${colour}"></i>${title}</span><span style="font-family:var(--f-display);font-size:30px;font-weight:600;line-height:1.2">${n}</span></div><p class="small muted">${text}</p></div>`;
    return `
    ${AW.ph({ sec: "04", kicker: `خطة المراجعة الأسبوعية<span class="dot"></span><span class="mute">${D.meta.slots} خانة كل أسبوع</span>`,
      title: `الأسبوع ${w} · ${AW.weekRange(plan.end)}`,
      lede: `من ${AW.count(plan.files, AW.W.file)} وصلت هذا الأسبوع، اختارت المنصة ${plan.rows.length} للمراجعة. وجد المراجعون (محاكاة) <span class="hl">مشكلة في ${found}</span> منها.`, aside: nav })}
    <section class="panel" style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));overflow:hidden">
      ${route("ranked", "مرتّبة بالأدلة", "الملفات صاحبة أكثر النقاط من آخر ثمانية أسابيع ولم تُراجَع بعد. الأوزان يتفق عليها البنك.", "var(--r-ranked)", by("ranked").length)}
      <div style="border-inline-start:1px solid var(--line)">${route("coverage", "تغطية منفذ", "ملف من كل منفذ لم يراجعه أحد منذ أربعة أسابيع، حتى لا يبقى منفذ بلا نظر.", "var(--r-coverage)", by("coverage").length)}</div>
      <div style="border-inline-start:1px solid var(--line)">${route("random", "عشوائية", `تُسحب من ملفات الأسبوع كلها، فتعطي تقديرًا منصفًا لنسبة المشكلات وتكشف ما يفوته الترتيب.${by("spare").length ? ` منها ${by("spare").length} خانات إضافية لم تكفها الملفات المرتّبة.` : ""}`, "var(--r-random)", by("random").length + by("spare").length)}</div>
    </section>
    ${AW.panel("", `<div class="scroll-x"><table><thead><tr><th>#</th><th>المسار</th><th>الملف</th><th>الوكيل</th><th>السبب</th><th>النقاط</th><th>قرار المراجِع <span class="muted">(محاكاة)</span></th></tr></thead>
      <tbody>${plan.rows.map((r, i) => `
        <tr class="row-link" data-href="#/file/${r.file}">
          <td class="rank">${String(i + 1).padStart(2, "0")}</td><td>${AW.routeTag(r.route)}</td><td>${AW.fileLink(r.file)}</td>
          <td>${AW.agentLink(r.agent)}</td><td class="why">${esc(r.why).replace(/ \| /g, '<span class="muted"> · </span>')}</td>
          <td class="nowrap">${AW.pts(r.points)}</td><td>${AW.outcomeTag(r.outcome)}</td></tr>`).join("")}</tbody></table></div>`,
      { flush: true, foot: "اضغط على صف لتفتح الملف وأسبابه. القرارات في هذا العرض محاكاة." })}`;
  };

  V.missing = (what) => `${AW.ph({ sec: "؟", kicker: "غير موجود", title: `لم نجد ${what}`, lede: `تأكد من الرقم، أو ابدأ من <a href="#/" class="more">النظرة العامة</a>.` })}`;
})();
