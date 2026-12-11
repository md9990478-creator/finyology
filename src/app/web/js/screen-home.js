/* Screen 01: the overview. A hero with the week's finding over an engraved rosette, the week's plan beside it,
   the key figures with their weekly trend, then the evidence: the weeks, the severity, every agent against
   its peers, the map, whether the platform works, and the linked files. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = (AW.views = AW.views || {});

  /* the headline rises word by word (a highlighted phrase moves as one) */
  function splitWords(h) {
    [...h.childNodes].forEach((node) => {
      if (node.nodeType === 3) {
        const frag = document.createDocumentFragment();
        node.textContent.split(/(\s+)/).forEach((part) => {
          if (!part) return;
          if (/^\s+$/.test(part)) frag.appendChild(document.createTextNode(part));
          else { const s = document.createElement("span"); s.className = "w"; s.textContent = part; frag.appendChild(s); }
        });
        node.replaceWith(frag);
      } else node.classList.add("w");
    });
    return h.querySelectorAll(".w");
  }

  V.overview = () => {
    const m = D.meta, plan = AW.lastPlan, needs = AW.needs;
    const ranked = plan.rows.filter((r) => r.route === "ranked");
    const ev = m.evaluation || {};
    const saved = (ev.hoursSaved || []).find((r) => +r["minutes per review (assumption)"] === 20);
    const lv = m.levels, flaggedAll = lv.low + lv.mid + lv.high;
    const openCases = AW.allCases().filter((c) => c.status !== "closed").length;
    const by = (r) => plan.rows.filter((x) => x.route === r).length;
    const found = plan.rows.filter((r) => r.outcome !== "no_problem").length;
    const rnd = (ev.methods || []).find((x) => x.method === "random review");
    const aw = (ev.methods || []).find((x) => x.method === "Agent Watch plan");

    AW.afterRender = () => {
      const page = document.getElementById("page"), h = page.querySelector(".headline");
      if (!h || page.classList.contains("quiet") || !window.gsap || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
      window.gsap.from(splitWords(h), { y: 18, opacity: 0, duration: 0.8, ease: "expo.out", stagger: 0.035, delay: 0.15 });
    };

    const hero = `
    <section class="hero">
      <div class="hero-main">
        <div class="ros">${AW.rosette("hero")}</div>
        <div class="kicker"><span class="sec">01</span>موجز الأسبوع ${plan.week}<span class="dot"></span><span class="mute">${AW.weekRange(plan.end)}</span></div>
        <h1 class="headline"><span class="hl">${AW.count(needs.length, AW.W.agent)}</span> من ${m.agents} تتجاوز تنبيهاتهم أقرانهم بوضوح، و<span class="hl">${AW.count(plan.rows.length, AW.W.file)}</span> في خطة مراجعة هذا الأسبوع</h1>
        <p class="lede">فحصت المنصة ${AW.count(m.files, AW.W.file)} أرسلها الوكلاء منذ يناير، وربطت كل تنبيه ببنده في منشور البنك المركزي المصري. هي ترتّب وتشرح؛ <b>والقرار دائمًا للمراجِع.</b></p>
        <div class="row">
          <a class="btn" href="#/plan/${plan.week}">${AW.icon("plan", 18)} افتح خطة الأسبوع</a>
          <a class="btn ghost" href="#/agents">${AW.icon("agents", 18)} الوكلاء الذين يحتاجون مراجعة</a>
          <a class="btn ghost" href="#/upload">${AW.icon("upload", 18)} ارفع دفعة جديدة</a>
        </div>
        <div class="hero-facts">
          <div><b>${AW.count(D.checks.length, AW.W.check)}</b><span>كل فحص مربوط ببند</span></div>
          <div><b>${AW.count(m.linkGroups, AW.W.group)}</b><span>ملفات مرتبطة ببعضها</span></div>
          <div><b>${AW.count(m.slots, AW.W.slot)}</b><span>للمراجعة كل أسبوع</span></div>
          <div><b>القرار للمراجِع</b><span>لا تمنع عميلًا ولا توقف وكيلًا</span></div>
        </div>
      </div>
      ${AW.panel(`خطة الأسبوع ${plan.week}`, `
        <div class="composition">
          ${AW.chart.stack([["مرتّبة بالأدلة", by("ranked"), "var(--r-ranked)"], ["تغطية منفذ", by("coverage"), "var(--r-coverage)"], ["عشوائية", by("random") + by("spare"), "var(--r-random)"]], 10)}
          <div class="legend"><span><i style="background:var(--r-ranked)"></i>بالأدلة ${by("ranked")}</span><span><i style="background:var(--r-coverage)"></i>تغطية ${by("coverage")}</span><span><i style="background:var(--r-random)"></i>عشوائية ${by("random") + by("spare")}</span></div>
        </div>
        <ol class="index-list">${ranked.slice(0, 6).map((r, i) => `
          <li data-href="#/file/${r.file}" style="cursor:pointer"><span class="i">${String(i + 1).padStart(2, "0")}</span>${AW.fileLink(r.file)}
            <span class="why" title="${esc(r.why)}">${esc(r.why.split(" | ")[0])}</span>${AW.pts(r.points)}</li>`).join("")}</ol>`,
        { aside: `<a class="more" href="#/plan/${plan.week}">الخانات الـ${plan.rows.length} ${AW.icon("arrow", 14)}</a>`, cls: "plan-card gilt",
          foot: `وجد المراجعون (محاكاة) مشكلة في <b>${found}</b> من ${plan.rows.length} هذا الأسبوع.` })}
    </section>`;

    const wk = D.weekly;
    const figures = AW.ledger([
      AW.fig("ملفات استلمها البنك", m.files, "من يناير إلى يونيو 2027", { spark: AW.spark(wk.map((w) => w.files), { label: "ملفات كل أسبوع" }) }),
      AW.fig("ملفات عليها تنبيه", m.flaggedFiles, `${AW.pct(m.flaggedFiles / m.files)} من الملفات · لكل تنبيه سببه وبنده`, { spark: AW.spark(wk.map((w) => w.flagged), { fresh: 4, label: "ملفات عليها تنبيه كل أسبوع" }) }),
      AW.fig("وكلاء يحتاجون مراجعة", needs.length, "مقارنة بوكلاء من النوع والمنطقة نفسيهما", { tone: "risk", extra: `<small>من ${m.agents}</small>` }),
      AW.fig("مشكلات اكتشفها المراجعون", m.problemsFound, `في ${AW.count(m.reviews, AW.W.review)} (قرارات محاكاة)`, { tone: "gold", spark: AW.spark(wk.map((w) => w.found), { fresh: 4, label: "مشكلات اكتشفها المراجعون كل أسبوع" }) }),
      AW.fig("حالات متابعة مفتوحة", openCases, "تنتظر إجراء أو إعادة فحص أو مراجعًا ثانيًا"),
    ]);

    const weekly = AW.panel("كل أسبوع: ما نبّهت عليه المنصة، وما أكّده المراجعون", `
      <div class="legend"><span><i style="background:var(--col)"></i>ملفات عليها تنبيه</span><span><i class="line" style="background:var(--gold)"></i>مشكلات اكتشفها المراجعون (محاكاة)</span></div>
      ${AW.chart.weekly(D.weekly)}`,
      { foot: "تنبيهات المستندات لا تظهر إلا بعد مرور 30 يوم عمل (بند 10-11)، لذلك تبدو الأسابيع الأخيرة أهدأ. مرّر المؤشر على أي أسبوع لترى أرقامه." });

    const severity = AW.panel("خطورة الملفات التي عليها تنبيه", `
      <p class="soft">من كل 100 ملف، <span class="hl">${(flaggedAll / m.files * 100).toFixed(1)}</span> فقط عليها تنبيه، و<b style="color:var(--risk-text)">${AW.n(lv.high)}</b> ملفًا عالية الخطورة.</p>
      ${AW.chart.stack([["منخفضة: نقطة واحدة", lv.low, "var(--sev-1)"], ["متوسطة: 2 إلى 3 نقاط", lv.mid, "var(--sev-2)"], ["عالية: 4 نقاط فأكثر", lv.high, "var(--sev-3)"]], 14)}
      <div class="g3 grid" style="gap:0">${[["منخفضة", "نقطة واحدة", lv.low, "var(--sev-1)"], ["متوسطة", "2 إلى 3 نقاط", lv.mid, "var(--sev-2)"], ["عالية", "4 نقاط فأكثر", lv.high, "var(--sev-3)"]]
        .map(([t, d, val, c], i) => `<div style="padding:4px ${i ? "14px" : "0"};${i ? "border-inline-start:1px solid var(--line)" : ""}"><div style="font-family:var(--f-display);font-size:24px;font-weight:600;color:${i === 2 ? "var(--risk-text)" : "var(--text)"}">${AW.n(val)}</div>
          <div class="small"><i style="display:inline-block;width:9px;height:9px;border-radius:2px;background:${c};margin-inline-end:6px"></i>${t}</div><div class="tiny muted">${d}</div></div>`).join("")}</div>`,
      { n: AW.count(flaggedAll, AW.W.file), foot: `و${AW.n(lv.clean)} ملف سليم بلا أي تنبيه. النقاط أوزان تجريبية يتفق عليها البنك.` });

    const field = AW.panel("أين يقف كل وكيل من أقرانه؟", `
      ${AW.chart.field(D.agents)}
      <div class="legend"><span><i style="background:var(--risk);border-radius:50%"></i>يحتاج مراجعة: أعلى من المماثلين بتأكد 95% فأكثر</span><span><i style="background:var(--s3);border:1.3px solid var(--text-3);border-radius:50%"></i>ضمن المماثلين أو ملفاته قليلة</span></div>`,
      { aside: `<a class="more" href="#/agents">قائمة الوكلاء ${AW.icon("arrow", 14)}</a>`, n: `${D.agents.length} نقطة` });

    const map = AW.panel("التوزيع الجغرافي", AW.chart.tiles(D.governorates), { n: `${m.outlets} منفذًا` });

    const times = rnd && aw && rnd.found ? (aw.found / rnd.found) : 0;
    const proof = ev.methods ? `
    <section class="stack" style="gap:16px">
      <div class="section-head"><h2>هل تنفع المنصة؟</h2><span class="small muted">اختبار على بيانات اصطناعية فيها مشكلات مزروعة، وليس دقة حقيقية</span></div>
      <div class="proof">
        <div class="panel glow"><span class="tag gold" style="align-self:flex-start">بنفس الميزانية: ${m.reviews} مراجعة</span>
          <div class="versus">
            <div class="col"><span class="v dim">${rnd ? rnd.found : "—"}</span><span class="l">مراجعة عشوائية</span></div>
            ${times ? `<span class="x">×${times.toFixed(1)}</span>` : ""}
            <div class="col"><span class="v gold-text" data-count="${aw ? aw.found : 0}">${aw ? aw.found : "—"}</span><span class="l">خطة رقيب الوكلاء</span></div>
          </div>
          <p class="small soft">مشكلات وُجدت بالعدد نفسه من المراجعات، مع أن الخطة تترك 10 خانات كل أسبوع للتغطية والعشوائية.</p></div>
        <div class="panel"><h3>أربع طرق، الميزانية نفسها</h3>${AW.chart.methods(ev.methods)}
          <p class="tiny muted">القواعد والروابط وحدها تجد أكثر، لكنها لا تمر على كل منفذ ولا تعطي تقديرًا منصفًا لما يفوتها.</p></div>
        ${saved ? `<div class="panel gilt"><span class="small soft">ساعات مراجعة موفّرة في ستة أشهر</span>
          <div class="pull">≈<span class="gold-text" data-count="${Math.round(saved["hours saved"] / 100) * 100}">${AW.n(Math.round(saved["hours saved"] / 100) * 100)}</span> <small>${AW.noun(Math.round(saved["hours saved"] / 100) * 100, AW.W.hour)}</small></div>
          <p class="small muted">مقارنة بالمراجعة العشوائية لإيجاد العدد نفسه من المشكلات. <b>تقدير</b> بفرض 20 دقيقة للمراجعة الواحدة.</p></div>` : ""}
      </div>
    </section>` : "";

    const groups = `
    <section class="stack" style="gap:16px">
      <div class="section-head"><h2>ملفات مرتبطة ببعضها</h2><span class="small muted">عملاء لا صلة بينهم يشتركون في هاتف أو عنوان أو رقم قومي · بند 7-7</span></div>
      <div class="grid g4">${D.links.map((g) => {
        const fraud = g.nodes.some((n) => n.kind === "fraud" || n.fraud);
        return `<a class="panel group-card glow" href="#/group/${g.id}">
          <div class="spread"><span class="id" style="font-size:14px">${g.id}</span>${fraud ? '<span class="tag risk">احتيال مؤكد</span>' : g.agents.length > 1 ? '<span class="tag amber">عبر الوكلاء</span>' : '<span class="tag plain">وكيل واحد</span>'}</div>
          <div class="mini">${AW.chart.graph(g, null, { compact: true })}</div>
          <div class="small soft">${AW.count(g.files, AW.W.file)} · ${AW.count(g.families, AW.W.family)} · ${g.agents.length === 1 ? "وكيل واحد" : AW.count(g.agents.length, AW.W.agent)}</div></a>`;
      }).join("")}</div>
    </section>`;

    return `${hero}${figures}
      <div class="split wide-side"><div class="main">${weekly}${field}</div><div class="side">${severity}${map}</div></div>
      ${proof}${groups}`;
  };
})();
