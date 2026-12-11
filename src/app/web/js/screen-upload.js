/* Screen 02: upload a batch of agent files. The file goes to the local server, which runs the platform's own
   checks (src/app/analyze.py) with the bank's existing files and fraud list, and answers in seconds. The result
   stays in this browser tab; each file of the batch opens on the usual file page. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = AW.views;
  const SAMPLES = [
    ["01_clean.csv", "1", "دفعة سليمة بالكامل", "40 ملفًا · لا مخالفة ولا احتيال", "var(--ok)"],
    ["02_mixed.csv", "2", "سليم ومخالفات", "40 ملفًا · أغلبه سليم، وبعضه فيه احتيال ومخالفات", "var(--warn)"],
    ["03_combined.csv", "3", "دفعة مجمّعة", "60 ملفًا · سليم، وحالات شبيهة سليمة، ومخالفات، واحتيال", "var(--c2)"],
    ["04_fraud_only.csv", "4", "احتيال ومخالفات فقط", "20 ملفًا · كل ملفاته فيها مشكلة", "var(--risk)"],
  ];
  const STEPS = ["قراءة الملف", "التحقق من الأعمدة", "فحص كل ملف", "الروابط وقائمة الاحتيال", "المقارنة بالمماثلين"];
  const LEVEL = { clean: ["سليمة", "var(--ok)"], low: ["منخفضة", "var(--sev-1)"], mid: ["متوسطة", "var(--sev-2)"], high: ["عالية", "var(--sev-3)"] };
  const KEY = "agentwatch-last-batch";
  const inject = (res) => { (res.rows || []).forEach((r) => (D.files[r.id] = r)); (res.groups || []).forEach((g) => (AW.links[g.id] = g)); };
  try { AW.batch = window.AW_I18N.data(JSON.parse(sessionStorage.getItem(KEY) || "null")); } catch (e) { AW.batch = null; }
  if (AW.batch && AW.batch.ok) inject(AW.batch);

  const tray = `<svg class="tray" viewBox="0 0 92 70" aria-hidden="true">
    <path d="M22 8h34l10 10v36H22z" style="fill:var(--s3);stroke:var(--line-3)" stroke-width="1.5" transform="rotate(-6 44 30)"/>
    <path d="M28 4h34l10 10v36H28z" style="fill:var(--s2);stroke:var(--gold)" stroke-width="1.6"/><path d="M62 4v10h10" fill="none" style="stroke:var(--gold)" stroke-width="1.6"/>
    <path d="M35 22h26M35 29h26M35 36h18" style="stroke:var(--line-3)" stroke-width="2.4" stroke-linecap="round"/>
    <path d="M4 44h22l5 9h30l5-9h22v20a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3z" style="fill:var(--gold)" opacity=".9"/></svg>`;

  V.upload = () => {
    AW.afterRender = init;
    return `
    ${AW.ph({ sec: "02", kicker: "تحليل دفعة جديدة", title: "رفع ملفات العملاء من الوكلاء",
      lede: "ارفع ملف CSV أو Excel بقالب «دفعة ملفات». تشغّل المنصة الفحوص نفسها، وتقارن بملفات البنك وقائمة الاحتيال المؤكد، وتعرض النتيجة في ثوانٍ.",
      aside: `<a class="btn ghost" href="data/samples/upload_template.csv" download="agent-watch-batch-template.csv">${AW.icon("download", 17)} تنزيل القالب الفارغ</a>` })}
    <section class="intake">
      <label class="drop" id="drop">
        <div class="ros">${AW.rosette("small")}</div>${tray}
        <span class="t">اسحب الملف هنا، أو اضغط لتختاره من جهازك</span>
        <span class="formats"><span>.csv</span><span>.xlsx</span><span>حتى 20 MB</span></span>
        <span class="tiny muted" style="margin-top:6px">لا يُحفظ الملف على الخادم، والنتيجة تبقى في هذا المتصفح.</span>
        <input type="file" id="file" accept=".csv,.xlsx,.xls" aria-label="اختر ملف الدفعة">
      </label>
      <div class="samples">
        <div class="small" style="font-weight:600;color:var(--text-2)">أو جرّب دفعة من دفعات العرض الجاهزة</div>
        ${SAMPLES.map(([file, no, title, note, colour]) => `<button type="button" class="sample" data-sample="${file}" style="--c:${colour}">
          <span class="no">${no}</span><span class="stack" style="gap:0"><span class="ti">${title}</span><span class="small muted">${note}</span></span><span class="go">${AW.icon("arrow", 16)}</span></button>`).join("")}
      </div>
    </section>
    <section class="steps" id="steps" style="display:none">${STEPS.map((s) => `<div class="step"><i></i>${s}</div>`).join("")}</section>
    <div id="result" class="stack" style="gap:24px">${AW.batch ? result(AW.batch) : ""}</div>`;
  };

  function result(res) {
    if (!res.ok) return `<div class="errors"><b>تعذّر تحليل الملف</b><ul style="margin:8px 0 0;padding-inline-start:18px;list-style:disc">${res.errors.map((e) => `<li>${esc(e)}</li>`).join("")}</ul>
      <p class="small" style="margin-top:8px">استخدم قالب «دفعة ملفات»: <a class="more" href="data/samples/upload_template.csv" download>تنزيل القالب</a></p></div>`;
    const lv = res.levels, share = res.files ? res.flagged / res.files : 0;
    const flagged = res.rows.filter((r) => r.score > 0);
    const maxN = Math.max(1, ...res.byCheck.map((c) => c.n));
    const headline = res.flagged === 0 ? `الدفعة سليمة: لا مخالفة ولا احتيال في ${AW.count(res.files, AW.W.file)}`
      : `${AW.count(res.files, AW.W.file)}، منها <span class="hl">${res.flagged} تحتاج مراجعة</span>${lv.high ? `، و${lv.high} عالية الخطورة` : ""}`;
    return `
    <section class="verdict">
      <div class="share">${AW.gauge(Math.round(share * 100), 100, { text: Math.round(share * 100) + "%", label: "تحتاج مراجعة", tone: share > 0.3 ? "var(--risk)" : share > 0 ? "var(--warn)" : "var(--ok)" })}</div>
      <div class="stack" style="gap:10px">
        <span class="small soft">الملف <span class="ltr id">${esc(res.name)}</span> · فُحص حتى ${AW.date(res.asOf)}</span>
        <h2 style="font-size:25px;line-height:1.45">${headline}</h2>
        <div class="meter">${Object.entries(LEVEL).filter(([k]) => lv[k]).map(([k, [, c]], i) => `<span style="flex:${lv[k]};background:${c};animation-delay:${i * 120}ms"></span>`).join("")}</div>
        <div class="levels">${Object.entries(LEVEL).map(([k, [name, c]]) => `<div><b style="color:${k === "high" && lv[k] ? "var(--risk-text)" : "var(--text)"}">${lv[k]}</b><span><i style="background:${c}"></i>${name}</span></div>`).join("")}</div>
      </div>
      <div class="stack no-print" style="gap:8px">${res.flagged ? AW.stamp("للمراجعة", "") : AW.stamp("سليمة", "ok")}
        <button class="btn" type="button" data-action="batch-csv" style="margin-top:14px">${AW.icon("download", 17)} تنزيل تقرير الدفعة</button>
        <button class="btn ghost" type="button" data-action="batch-new">رفع ملف آخر</button></div>
    </section>
    ${(res.notes || []).length ? AW.panel("ملاحظات على قراءة الملف", `<ul class="small soft" style="margin:0;padding-inline-start:18px;display:flex;flex-direction:column;gap:4px">${res.notes.map((n) => `<li>${esc(n)}</li>`).join("")}</ul>`, { cls: "tint-amber" }) : ""}
    ${flagged.length ? `<div class="split wide-side" style="grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)">
      <div class="main">${AW.panel("الملفات المعلَّمة", `<div class="scroll-x"><table><thead><tr><th>النقاط</th><th>الملف</th><th>السبب الأول</th><th>البند</th></tr></thead><tbody>
        ${flagged.map((r) => `<tr class="row-link" data-href="#/file/${r.id}"><td>${AW.pts(r.score)}</td>
          <td>${AW.fileLink(r.id)}<div class="tiny muted">${AW.id(r.agent)} · ${esc(r.gov)}</div></td><td>${esc(r.alerts[0].title)}${r.alerts.length > 1 ? ` <span class="tiny muted">و${r.alerts.length - 1} غيره</span>` : ""}</td>
          <td>${AW.clauses(r.alerts[0].clause)}</td></tr>`).join("")}</tbody></table></div>`, { flush: true, n: AW.count(flagged.length, AW.W.file), aside: '<span class="tiny muted">اضغط على ملف لتفتح أسبابه</span>' })}</div>
      <div class="side">${AW.panel("ماذا وجدت الفحوص", res.byCheck.map((c) => `<div class="bar-row" style="grid-template-columns:1fr 80px 26px"><span>${esc(c.title)}</span>
          <div class="b"><span style="width:${(c.n / maxN) * 100}%;background:${c.points >= 4 ? "var(--sev-3)" : c.points >= 2 ? "var(--sev-2)" : "var(--sev-1)"}"></span></div><span class="v">${c.n}</span></div>`).join(""))}
        ${res.groups.length ? AW.panel("روابط مع ملفات البنك", res.groups.map((g) => `<a href="#/group/${g.id}" class="stack" style="gap:2px;padding:8px 0;border-bottom:1px solid var(--line)"><div class="spread"><span class="id">${esc(g.id.replace("B:", ""))}</span>
          ${g.nodes.some((n) => n.kind === "fraud" || n.fraud) ? '<span class="tag risk">احتيال مؤكد</span>' : '<span class="tag amber">هاتف أو رقم مشترك</span>'}</div>
          <span class="small soft">${AW.count(g.files, AW.W.file)} · ${AW.count(g.families, AW.W.family)} · منها ${g.batchFiles.length} من هذه الدفعة</span></a>`).join("")) : ""}</div>
    </div>` : AW.panel("", `<div class="row" style="gap:18px"><span style="width:54px;height:54px;border-radius:50%;background:var(--ok-wash);color:var(--ok-text);display:flex;align-items:center;justify-content:center">${AW.icon("check", 28, 2.2)}</span>
      <div><h3 style="margin-bottom:4px">لم تجد الفحوص أي مخالفة</h3><p class="soft">كل الملفات داخل ساعات العقد، بخدمات مسموح بها، من أصحابها، ببيانات مطابقة، وبلا صلة بحسابات احتيال.</p></div></div>`, { cls: "tint-ok" })}
    ${AW.panel("الوكلاء في هذه الدفعة", `<div class="scroll-x"><table><thead><tr><th>الوكيل</th><th>النوع والمنطقة</th><th>ملفات</th><th>عليها تنبيه</th><th>وضعه عند البنك</th></tr></thead><tbody>
      ${[...res.agents].sort((x, y) => y.flagged - x.flagged || y.needsReview - x.needsReview).filter((a, i, all) => a.flagged || a.needsReview || all.filter((z) => z.flagged || z.needsReview).length === 0 && i < 10).map((a) => `<tr class="row-link" data-href="#/agent/${a.id}"><td>${AW.agentLink(a.id)}</td><td class="small soft">${esc(a.group)}</td><td class="num">${a.files}</td>
        <td class="num" style="${a.flagged ? "color:var(--risk-text);font-weight:600" : ""}">${a.flagged}</td><td>${a.needsReview ? '<span class="tag risk">يحتاج مراجعة</span>' : '<span class="tag ok">ضمن المماثلين</span>'}</td></tr>`).join("")}</tbody></table></div>`,
      { flush: true, n: AW.count(res.agents.length, AW.W.agent), foot: `${(() => { const rest = res.agents.filter((a) => !a.flagged && !a.needsReview).length; return rest && res.flagged ? `ويظهر هنا من عليه تنبيه أو يحتاج مراجعة؛ ${AW.count(rest, AW.W.agent)} آخرون بلا تنبيه في هذه الدفعة. ` : ""; })()}عرض تجريبي ببيانات اصطناعية. النقاط أوزان يتفق عليها البنك، والقرار للمراجِع.` })}`;
  }

  async function run(name, getBytes) {
    const steps = document.getElementById("steps"), out = document.getElementById("result");
    steps.style.display = "";
    const items = [...steps.children];
    items.forEach((s) => (s.className = "step"));
    out.innerHTML = "";
    let k = 0;
    items[0].className = "step run";
    const timer = setInterval(() => { if (k < items.length - 1) { items[k].className = "step done"; items[++k].className = "step run"; } }, 380);
    let res;
    try {
      const bytes = await getBytes();
      const [r] = await Promise.all([fetch("api/analyze", { method: "POST", body: bytes, headers: { "X-Filename": encodeURIComponent(name) } }), new Promise((ok) => setTimeout(ok, 1900))]);
      res = await r.json();
    } catch (e) {
      res = { ok: false, errors: ["لا يمكن الوصول إلى محرك التحليل. شغّل الموقع بالأمر: python -m src.app.serve"] };
    }
    clearInterval(timer);
    items.forEach((s) => (s.className = res.ok ? "step done" : "step"));
    try { sessionStorage.setItem(KEY, JSON.stringify(res)); } catch (e) { /* too large to keep: shown now only */ }
    AW.batch = res = window.AW_I18N.data(res);
    if (res.ok) {
      inject(res);
      AW.store.event(`تحليل دفعة «${name}»: ${AW.count(res.files, AW.W.file)}، ${res.flagged} عليها تنبيه`, { who: "أنت (هذه الجلسة)" });
    }
    out.innerHTML = result(res);
    AW.paintRosettes(out);
    AW.animate(out);
    out.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function init() {
    const drop = document.getElementById("drop"), input = document.getElementById("file");
    input.addEventListener("change", () => { const f = input.files[0]; if (f) run(f.name, () => f.arrayBuffer()); input.value = ""; });
    ["dragenter", "dragover"].forEach((ev) => drop.addEventListener(ev, (e) => { e.preventDefault(); drop.classList.add("over"); }));
    ["dragleave", "drop"].forEach((ev) => drop.addEventListener(ev, () => drop.classList.remove("over")));
    drop.addEventListener("drop", (e) => { e.preventDefault(); const f = e.dataTransfer.files[0]; if (f) run(f.name, () => f.arrayBuffer()); });
    document.querySelectorAll("[data-sample]").forEach((b) => b.addEventListener("click", () =>
      run(b.dataset.sample, () => fetch("data/samples/" + b.dataset.sample).then((r) => { if (!r.ok) throw new Error(); return r.arrayBuffer(); }))));
  }

  /* Actions from the result: a CSV report, and a fresh start */
  AW.batchCsv = () => {
    const res = AW.batch;
    if (!res || !res.ok) return;
    const lines = [["file_id", "agent_id", "level", "points", "reasons", "clauses"].join(",")].concat(res.rows.map((r) =>
      [r.id, r.agent, r.level, r.score, `"${r.alerts.map((a) => a.title).join(" | ").replace(/"/g, '""')}"`, `"${r.alerts.map((a) => a.clause).join(" | ")}"`].join(",")));
    const blob = new Blob(["﻿" + lines.join("\n")], { type: "text/csv;charset=utf-8" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob); a.download = `agent-watch-batch-report-synthetic.csv`; a.click();
    AW.store.event(`تنزيل تقرير الدفعة «${res.name}»`);
  };
})();
