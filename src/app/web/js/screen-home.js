/* Screen 01: the front page. Laid out like the front page of a briefing: one headline with the week's
   finding, the week's plan beside it, the ledger of key figures, then the evidence. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = (AW.views = AW.views || {});

  V.overview = () => {
    const m = D.meta, plan = AW.lastPlan, needs = AW.needs;
    const ranked = plan.rows.filter((r) => r.route === "ranked");
    const ev = m.evaluation || {};
    const saved = (ev.hoursSaved || []).find((r) => +r["minutes per review (assumption)"] === 20);
    const lv = m.levels, flaggedAll = lv.low + lv.mid + lv.high;
    const openCases = AW.allCases().filter((c) => c.status !== "closed").length;
    const by = (r) => plan.rows.filter((x) => x.route === r).length;
    const found = plan.rows.filter((r) => r.outcome !== "no_problem").length;
    const plainMethod = (ev.methods || []).find((x) => x.method === "random review");
    const awMethod = (ev.methods || []).find((x) => x.method === "Agent Watch plan");

    const lead = `
    <section class="lead">
      <div class="lead-main">
        <div class="kicker"><span class="sec">01</span>موجز الأسبوع ${plan.week}<span class="dot"></span><span class="mute">${AW.weekRange(plan.end)}</span></div>
        <h1 class="headline"><span class="hl">${AW.count(needs.length, AW.W.agent)}</span> من ${m.agents} تتجاوز تنبيهاتهم أقرانهم بوضوح، و<span class="hl">${AW.count(plan.rows.length, AW.W.file)}</span> في خطة مراجعة هذا الأسبوع</h1>
        <p class="lede">فحصت المنصة ${AW.count(m.files, AW.W.file)} أرسلها الوكلاء منذ يناير، وربطت كل تنبيه ببنده في منشور البنك المركزي المصري. هي ترتّب وتشرح؛ <b>والقرار دائمًا للمراجِع.</b></p>
        <div class="row" style="margin-top:4px">
          <a class="btn" href="#/plan/${plan.week}">${AW.icon("plan", 18)} افتح خطة الأسبوع</a>
          <a class="btn ghost" href="#/agents">${AW.icon("agents", 18)} الوكلاء الذين يحتاجون مراجعة</a>
          <a class="btn ghost" href="#/upload">${AW.icon("upload", 18)} ارفع دفعة جديدة</a>
        </div>
      </div>
      ${AW.panel(`خطة الأسبوع ${plan.week} في سطر`, `
        <div class="composition">
          ${AW.chart.stack([["مرتّبة بالأدلة", by("ranked"), "var(--navy-2)"], ["تغطية منفذ", by("coverage"), "var(--violet)"], ["عشوائية", by("random") + by("spare"), "#B3AA96"]], 12)}
          <div class="legend"><span><i style="background:var(--navy-2)"></i>بالأدلة ${by("ranked")}</span><span><i style="background:var(--violet)"></i>تغطية ${by("coverage")}</span><span><i style="background:#B3AA96"></i>عشوائية ${by("random") + by("spare")}</span></div>
        </div>
        <ol class="index-list">${ranked.slice(0, 6).map((r, i) => `
          <li class="row-link" data-href="#/file/${r.file}" style="cursor:pointer"><span class="i">${String(i + 1).padStart(2, "0")}</span>${AW.fileLink(r.file)}
            <span class="why" title="${esc(r.why)}">${esc(r.why.split(" | ")[0])}</span>${AW.pts(r.points)}</li>`).join("")}</ol>`,
        { aside: `<a class="more" href="#/plan/${plan.week}">الخانات الـ${plan.rows.length} ${AW.icon("arrow", 14)}</a>`, cls: "lead-side",
          foot: `وجد المراجعون (محاكاة) مشكلة في ${found} من ${plan.rows.length} هذا الأسبوع.` })}
    </section>`;

    const figures = AW.ledger([
      AW.fig("ملفات استلمها البنك", m.files, "من يناير إلى يونيو 2027"),
      AW.fig("ملفات عليها تنبيه", m.flaggedFiles, `${AW.pct(m.flaggedFiles / m.files)} من الملفات · لكل تنبيه سببه وبنده`),
      AW.fig("وكلاء يحتاجون مراجعة", needs.length, "مقارنة بوكلاء من النوع والمنطقة نفسيهما", { tone: "risk", extra: `<small>من ${m.agents}</small>` }),
      AW.fig("مشكلات اكتشفها المراجعون", m.problemsFound, `في ${AW.count(m.reviews, AW.W.review)} (قرارات محاكاة)`),
      AW.fig("حالات متابعة مفتوحة", openCases, "تنتظر إجراء أو إعادة فحص أو مراجعًا ثانيًا"),
    ]);

    const field = AW.panel("أين يقف كل وكيل من أقرانه؟", `
      ${AW.chart.field(D.agents)}
      <div class="legend"><span><i style="background:var(--risk);border-radius:50%"></i>يحتاج مراجعة: أعلى من المماثلين بتأكد 95% فأكثر</span><span><i style="background:var(--sheet);border:1.4px solid var(--ink-3);border-radius:50%"></i>ضمن المماثلين أو ملفاته قليلة</span></div>`,
      { aside: `<a class="more" href="#/agents">قائمة الوكلاء ${AW.icon("arrow", 14)}</a>`, n: `${D.agents.length} نقطة` });

    const severity = AW.panel("خطورة الملفات التي عليها تنبيه", `
      <p class="soft">من كل 100 ملف، <span class="hl">${(flaggedAll / m.files * 100).toFixed(1)}</span> فقط عليها تنبيه، و<b style="color:var(--risk)">${AW.n(lv.high)}</b> ملفًا عالية الخطورة.</p>
      ${AW.chart.stack([["منخفضة", lv.low, "#9DB0CF"], ["متوسطة", lv.mid, "var(--amber-2)"], ["عالية", lv.high, "var(--risk)"]], 18)}
      <div class="g3 grid" style="gap:0">${[["منخفضة", "نقطة واحدة", lv.low, "#9DB0CF"], ["متوسطة", "2 إلى 3 نقاط", lv.mid, "var(--amber-2)"], ["عالية", "4 نقاط فأكثر", lv.high, "var(--risk)"]]
        .map(([t, d, v, c], i) => `<div style="padding:4px ${i ? "14px" : "0"};${i ? "border-inline-start:1px solid var(--rule-2)" : ""}"><div class="num" style="font-size:24px;font-weight:600;color:${i === 2 ? "var(--risk)" : "var(--ink)"}">${AW.n(v)}</div>
          <div class="small"><i style="display:inline-block;width:9px;height:9px;border-radius:2px;background:${c};margin-inline-end:6px"></i>${t}</div><div class="tiny muted">${d}</div></div>`).join("")}</div>`,
      { n: AW.count(flaggedAll, AW.W.file), foot: `و${AW.n(lv.clean)} ملف سليم بلا أي تنبيه. النقاط أوزان تجريبية يتفق عليها البنك.` });

    const weekly = AW.panel("كل أسبوع: ما نبّهت عليه المنصة، وما أكّده المراجعون", `
      <div class="legend"><span><i style="background:var(--navy-2)"></i>ملفات عليها تنبيه</span><span><i style="background:var(--risk);height:3px"></i>مشكلات اكتشفها المراجعون (محاكاة)</span></div>
      ${AW.chart.weekly(D.weekly)}`,
      { foot: "تنبيهات المستندات لا تظهر إلا بعد مرور 30 يوم عمل (بند 10-11)، لذلك تبدو الأسابيع الأخيرة أهدأ." });

    const map = AW.panel("التوزيع الجغرافي", AW.chart.tiles(D.governorates), { n: `${m.outlets} منفذًا` });

    const proof = ev.methods ? `
    <section class="stack" style="gap:14px">
      <div class="section-head"><h2>هل تنفع المنصة؟</h2><span class="small muted">اختبار على بيانات اصطناعية فيها مشكلات مزروعة، وليس دقة حقيقية</span></div>
      <div class="proof">
        <div><span class="tag navy plain" style="align-self:flex-start">بنفس الميزانية: ${m.reviews} مراجعة</span>
          <p style="font-size:17px;line-height:1.7">المراجعة العشوائية وجدت <b>${plainMethod ? plainMethod.found : "—"}</b> مشكلة فقط. خطة رقيب الوكلاء وجدت <span class="hl">${awMethod ? awMethod.found : "—"}</span>، مع أنها تترك 10 خانات كل أسبوع للتغطية والعشوائية.</p>
          <p class="small muted">القواعد والروابط وحدها تجد أكثر، لكنها لا تمر على كل منفذ ولا تعطي تقديرًا منصفًا لما يفوتها.</p></div>
        <div>${AW.chart.methods(ev.methods)}<p class="tiny muted">بين القوسين: نسبة المراجعات التي وجدت مشكلة.</p></div>
        ${saved ? `<div style="background:var(--paper)"><span class="small soft">ساعات مراجعة موفّرة في ستة أشهر</span>
          <div class="pull">≈<span data-count="${Math.round(saved["hours saved"] / 100) * 100}">${AW.n(Math.round(saved["hours saved"] / 100) * 100)}</span></div>
          <p class="small muted">مقارنة بالمراجعة العشوائية لإيجاد العدد نفسه من المشكلات. <b>تقدير</b> بفرض 20 دقيقة للمراجعة الواحدة.</p></div>` : ""}
      </div>
    </section>` : "";

    const groups = `
    <section class="stack" style="gap:14px">
      <div class="section-head"><h2>ملفات مرتبطة ببعضها</h2><span class="small muted">عملاء لا صلة بينهم يشتركون في هاتف أو عنوان أو رقم قومي · بند 7-7</span></div>
      <div class="grid g4">${D.links.map((g) => {
        const fraud = g.nodes.some((n) => n.kind === "fraud" || n.fraud);
        return `<a class="panel group-card" href="#/group/${g.id}">
          <div class="spread"><span class="id" style="font-size:14px">${g.id}</span>${fraud ? '<span class="tag risk">احتيال مؤكد</span>' : g.agents.length > 1 ? '<span class="tag amber">عبر الوكلاء</span>' : ""}</div>
          <div class="mini">${AW.chart.graph(g, null, { compact: true })}</div>
          <div class="small">${AW.count(g.files, AW.W.file)} · ${AW.count(g.families, AW.W.family)} · ${g.agents.length === 1 ? "وكيل واحد" : AW.count(g.agents.length, AW.W.agent)}</div></a>`;
      }).join("")}</div>
    </section>`;

    return `${lead}${figures}
      <div class="split wide-side"><div class="main">${weekly}${field}</div><div class="side">${severity}${map}</div></div>
      ${proof}${groups}`;
  };
})();
