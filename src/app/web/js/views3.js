/* Screen: the checks and their weights (decision 8). A model learns from the auditors' decisions how often each
   check is confirmed and advises; the compliance team proposes a change and its head approves it. The model never
   changes the points or ranks the files by itself. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = AW.views;
  AW._draft = AW._draft || {};
  const ADVICE = {
    "confirmed by the auditors": ["ok", "أكّده المراجعون"],
    "mostly not confirmed: consider fewer points": ["risk", "نادرًا ما يتأكد: قلّل نقاطه"],
    "mixed: keep and watch": ["amber", "نتائج مختلطة: راقبه"],
  };
  const advice = (a) => ADVICE[a] || ["plain", "المراجعات قليلة (أقل من 30)"];

  V.checks = () => {
    const props = AW.store.state.proposals || {};
    const ev = D.meta.evaluation || {};
    const pending = Object.entries(props).filter(([, p]) => p.status === "pending");
    const rows = D.checks.map((c) => {
      const [cls, label] = advice(c.advice);
      const p = props[c.code], draft = AW._draft[c.code];
      const shown = draft ?? (p ? p.to : c.points);
      const bar = c.confirmed == null ? '<span class="muted">—</span>'
        : `<div class="bar-row" style="grid-template-columns:1fr 48px;gap:8px"><div class="b"><span style="width:${c.confirmed * 100}%;background:${c.confirmed >= 0.8 ? "#34D399" : c.confirmed >= 0.5 ? "#FBBF24" : "#F87171"}"></span></div><span class="num small">${Math.round(c.confirmed * 100)}%</span></div>`;
      const state = p && p.status === "pending" ? '<span class="tag amber">بانتظار الاعتماد</span>'
        : p && p.status === "approved" ? '<span class="tag ok">اعتُمد</span>' : "";
      return `<tr>
        <td><div style="font-weight:500">${esc(c.title)}</div><div class="small muted">${c.known === "later" ? "يُعرف بعد مرور 30 يوم عمل" : "يُعرف عند تقديم الملف"}</div></td>
        <td>${AW.clauses(c.clause)}</td>
        <td><span class="pts ${AW.ptsClass(c.points)}">${c.points}</span></td>
        <td class="num">${c.reviewed}</td>
        <td style="min-width:140px">${bar}</td>
        <td class="num muted">${c.weight == null || !c.reviewed ? "—" : c.weight.toFixed(2)}</td>
        <td><span class="tag ${cls}">${label}</span></td>
        <td class="no-print"><div class="row" style="gap:6px;flex-wrap:nowrap">
          <button class="icon-btn" style="width:34px;height:34px" type="button" data-action="pt" data-code="${c.code}" data-step="-1" aria-label="تقليل نقاط ${esc(c.title)}">−</button>
          <span class="pts ${AW.ptsClass(shown)}" style="min-width:34px">${shown}</span>
          <button class="icon-btn" style="width:34px;height:34px" type="button" data-action="pt" data-code="${c.code}" data-step="1" aria-label="زيادة نقاط ${esc(c.title)}">+</button>
          ${draft != null && draft !== c.points ? `<button class="btn" style="min-height:34px;padding:0 12px;font-size:13px" type="button" data-action="propose" data-code="${c.code}">اقترح</button>` : state}
        </div></td></tr>`;
    }).join("");
    const mr = ev.modelRanking || [];
    return `
    <div class="head"><div>
      <div class="kicker">الحوكمة · القرار 8</div>
      <h1>الفحوص وأوزانها</h1>
      <p class="lede">كل فحص مربوط ببند. نقاطه يحددها فريق الالتزام. الموديل يتعلم من قرارات المراجعين وينصح، والإنسان يقرر.</p></div></div>
    <section class="grid-3">
      <div class="card stack" style="gap:6px"><span class="tag ranked" style="align-self:flex-start">1 · المراجعون يقررون</span>
        <p>${AW.count(D.meta.reviews, AW.W.review)} على ${AW.count(D.plans.length, AW.W.week)}: في كل ملف، هل وجد المراجع مشكلة فعلًا؟ <span class="muted small">(قرارات محاكاة)</span></p></div>
      <div class="card stack" style="gap:6px"><span class="tag coverage" style="align-self:flex-start">2 · الموديل يتعلم</span>
        <p>انحدار لوجستي (logistic regression) يقيس: لما يظهر هذا الفحص في ملف، كم مرة يؤكد المراجع المشكلة؟ ولا ينصح في فحص له أقل من 30 مراجعة.</p></div>
      <div class="card stack" style="gap:6px"><span class="tag ok" style="align-self:flex-start">3 · الإنسان يقرر</span>
        <p>فريق الالتزام يقترح تعديل النقاط، ومدير الالتزام يعتمده، ويُطبَّق في التشغيل الأسبوعي التالي. الموديل لا يغيّر شيئًا وحده.</p></div>
    </section>
    ${pending.length ? `<section class="card stack" style="border-color:rgba(251,191,36,.5)"><h3 style="margin:0">اقتراحات بانتظار اعتماد مدير الالتزام</h3>
      ${pending.map(([code, p]) => `<div class="spread" style="padding:8px 0;border-bottom:1px solid var(--rule-2)">
        <span>«${esc(AW.checks[code].title)}»: من <span class="pts">${p.from}</span> إلى <span class="pts">${p.to}</span></span>
        <span class="row"><button class="btn" type="button" data-action="approve-pt" data-code="${code}">اعتماد</button><button class="btn ghost" type="button" data-action="reject-pt" data-code="${code}">رفض</button></span></div>`).join("")}</section>` : ""}
    <div class="card flush scroll-x"><table>
      <thead><tr><th>الفحص</th><th>البند</th><th>النقاط</th><th>ملفات روجعت</th><th>أكّدها المراجعون</th><th>وزن الموديل</th><th>نصيحة الموديل</th><th class="no-print">اقتراح تعديل</th></tr></thead>
      <tbody>${rows}</tbody></table></div>
    <p class="small muted">«وزن الموديل»: كلما كبر، زاد ارتباط الفحص بتأكيد المراجعين، مع حساب الفحوص التي تظهر معًا. على هذه البيانات الاصطناعية يؤكد المراجعون كل فحص له مراجعات كافية، كما هو متوقع؛ على بيانات البنك يظهر هنا الفحص الضعيف.</p>
    ${mr.length ? `<section class="card stack">
      <div class="spread"><h3 style="margin:0">لماذا لا يرتّب الموديل الملفات وحده؟</h3><span class="tag plain">اختبار على سيناريوهات مزروعة</span></div>
      <p class="small muted">جرّبنا أن يرتّب الموديل الملفات بدل النقاط: وجد العدد نفسه تقريبًا من المشكلات (378 مقابل 379)، لكنه أهمل المشكلات النادرة الخطيرة لأنه رآها قليلًا. النسبة: كم من ملفات كل مشكلة وصل إلى المراجعة.</p>
      <div class="legend"><span><i style="background:#4F8CFF"></i>بالنقاط (المنصة)</span><span><i style="background:#F87171"></i>الموديل وحده</span></div>
      <div class="stack" style="gap:8px">${mr.map((r) => `
        <div class="bar-row" style="grid-template-columns:200px 1fr 120px"><span>${esc(r.scenario)}</span>
          <div class="stack" style="gap:3px"><div class="b"><span style="width:${r.points * 100}%;background:#4F8CFF"></span></div><div class="b"><span style="width:${r.model * 100}%;background:#F87171"></span></div></div>
          <span class="num small"><span style="color:#8DB4FF">${Math.round(r.points * 100)}%</span> · <span style="color:#F87171">${Math.round(r.model * 100)}%</span></span></div>`).join("")}</div>
    </section>` : ""}`;
  };
})();
