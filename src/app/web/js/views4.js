/* Screen: upload a batch of agent files. The file goes to the local server, which runs the platform's own checks
   (src/app/analyze.py) with the bank's existing files and fraud list, and answers in seconds. The result stays in
   this browser tab; each file of the batch opens on the usual file page. */
(function () {
  const AW = window.AW, D = AW.D, esc = AW.esc, V = AW.views;
  const SAMPLES = [
    ["01_clean.csv", "1", "ملف سليم بالكامل", "40 ملفًا · لا مخالفة ولا احتيال", "#34D399"],
    ["02_mixed.csv", "2", "سليم ومخالفات", "40 ملفًا · أغلبه سليم، وبعضه فيه احتيال ومخالفات", "#FBBF24"],
    ["03_combined.csv", "3", "ملف مجمّع", "60 ملفًا · سليم، وحالات شبيهة سليمة، ومخالفات، واحتيال", "#7FA8FF"],
    ["04_fraud_only.csv", "4", "احتيال ومخالفات فقط", "20 ملفًا · كل ملفاته فيها مشكلة", "#F87171"],
  ];
  const STEPS = ["قراءة الملف", "التحقق من الأعمدة", "فحص كل ملف", "الروابط وقائمة الاحتيال", "المقارنة بالمماثلين"];
  const LEVEL = { clean: ["سليمة", "#34D399"], low: ["منخفضة", "#7FA8FF"], mid: ["متوسطة", "#FBBF24"], high: ["عالية", "#F87171"] };
  const KEY = "agentwatch-last-batch";
  const inject = (res) => { (res.rows || []).forEach((r) => (D.files[r.id] = r)); (res.groups || []).forEach((g) => (AW.links[g.id] = g)); };
  try { AW.batch = JSON.parse(sessionStorage.getItem(KEY) || "null"); } catch (e) { AW.batch = null; }
  if (AW.batch && AW.batch.ok) inject(AW.batch);

  V.upload = () => {
    AW.afterRender = init;
    return `
    <section class="hero" style="padding:28px 34px">
      ${AW.heroArt()}
      <div class="kicker">تحليل دفعة جديدة</div>
      <h1 style="font-size:32px">رفع ملفات العملاء من الوكلاء</h1>
      <p class="lede">ارفع ملف CSV أو Excel بقالب «دفعة ملفات». المنصة تشغّل الفحوص نفسها، وتقارن بملفات البنك وقائمة الاحتيال المؤكد، وتعرض النتيجة في ثوانٍ.</p>
      <div class="row"><a class="btn ghost" href="data/samples/upload_template.csv" download="agent-watch-batch-template.csv">${AW.icon("download", 18)} تنزيل القالب الفارغ</a>
        <span class="pill">لا يُحفظ الملف على الخادم، والنتيجة تبقى في هذا المتصفح</span></div>
    </section>
    <div class="cols">
      <label class="drop col-main" id="drop" style="flex:3 1 480px">
        <span class="ic">${AW.icon("upload", 30)}</span>
        <span style="font-size:18px;font-weight:600">اسحب الملف هنا، أو اضغط لتختاره من جهازك</span>
        <span class="small muted">CSV أو Excel · حتى 20 ميجابايت</span>
        <input type="file" id="file" accept=".csv,.xlsx,.xls" aria-label="اختر ملف الدفعة">
      </label>
      <div class="col-side stack" style="flex:2 1 340px;gap:10px">
        <span class="small" style="color:var(--ink-2);font-weight:500">أو جرّب ملفات العرض الجاهزة</span>
        ${SAMPLES.map(([file, no, title, note, colour]) => `<button type="button" class="sample" data-sample="${file}">
          <span class="no" style="background:${colour}22;color:${colour}">${no}</span>
          <span class="stack" style="gap:0"><span style="font-weight:600">${title}</span><span class="small muted">${note}</span></span></button>`).join("")}
      </div>
    </div>
    <section class="steps" id="steps" style="display:none">${STEPS.map((s) => `<div class="step"><i></i>${s}</div>`).join("")}</section>
    <div id="result" class="stack" style="gap:20px">${AW.batch ? result(AW.batch) : ""}</div>`;
  };

  function gauge(share) {
    const len = Math.PI * 80;
    return `<svg viewBox="0 0 200 120" width="220" height="132" role="img" aria-label="نسبة الدفعة التي تحتاج مراجعة">
      <defs><linearGradient id="gg" x1="0" x2="1"><stop offset="0" stop-color="#34D399"/><stop offset=".55" stop-color="#FBBF24"/><stop offset="1" stop-color="#F87171"/></linearGradient></defs>
      <path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="#1A2847" stroke-width="16" stroke-linecap="round"/>
      ${share > 0 ? `<path d="M20 100 A80 80 0 0 1 180 100" fill="none" stroke="url(#gg)" stroke-width="16" stroke-linecap="round" stroke-dasharray="${(len * share).toFixed(1)} ${len.toFixed(1)}"/>` : ""}
      <text x="100" y="86" text-anchor="middle" font-family="Alexandria" font-size="30" font-weight="700" fill="#fff">${Math.round(share * 100)}%</text>
      <text x="100" y="106" text-anchor="middle" font-size="11" fill="#8C9BB8">من الدفعة تحتاج مراجعة</text></svg>`;
  }

  function result(res) {
    if (!res.ok) return `<div class="errors"><b>تعذّر تحليل الملف</b><ul style="margin:8px 0 0;padding-right:18px">${res.errors.map((e) => `<li>${esc(e)}</li>`).join("")}</ul>
      <p class="small" style="margin-top:8px">استخدم قالب «دفعة ملفات»: <a class="more" href="data/samples/upload_template.csv" download>تنزيل القالب</a></p></div>`;
    const lv = res.levels, share = res.files ? res.flagged / res.files : 0;
    const flagged = res.rows.filter((r) => r.score > 0);
    const maxN = Math.max(1, ...res.byCheck.map((c) => c.n));
    const headline = res.flagged === 0 ? `الدفعة سليمة: لا مخالفة ولا احتيال في ${AW.count(res.files, AW.W.file)}`
      : `${AW.count(res.files, AW.W.file)} · ${res.flagged} تحتاج مراجعة${lv.high ? `، منها ${lv.high} عالية الخطورة` : ""}`;
    return `
    <section class="verdict">${gauge(share)}
      <div class="stack" style="flex:1 1 380px;gap:12px">
        <span class="small gold">الملف <span class="ltr">${esc(res.name)}</span> · فُحص حتى ${AW.date(res.asOf)}</span>
        <h2 style="font-size:24px">${headline}</h2>
        <div class="levels">${Object.entries(LEVEL).map(([k, [name, c]]) => `<div class="level" style="background:${c}1f"><b style="color:${c}">${lv[k]}</b><span>${name}</span></div>`).join("")}</div>
      </div>
      <div class="stack no-print" style="gap:8px"><button class="btn gold" type="button" data-action="batch-csv">${AW.icon("download", 18)} تنزيل تقرير الدفعة</button>
        <button class="btn ghost" type="button" data-action="batch-new">رفع ملف آخر</button></div>
    </section>
    ${(res.notes || []).length ? `<section class="card"><h3 style="margin:0 0 6px">ملاحظات على قراءة الملف</h3><ul class="small" style="margin:0;padding-right:18px">${res.notes.map((n) => `<li>${esc(n)}</li>`).join("")}</ul></section>` : ""}
    ${flagged.length ? `<div class="cols">
      <section class="card stack" style="flex:1 1 300px;gap:12px"><h3 style="margin:0">ماذا وجدت الفحوص</h3>
        ${res.byCheck.map((c) => `<div class="bar-row" style="grid-template-columns:1fr 90px 30px"><span>${esc(c.title)}</span>
          <div class="b"><span style="width:${(c.n / maxN) * 100}%;background:${c.points >= 4 ? "#F87171" : c.points >= 2 ? "#FBBF24" : "#7FA8FF"}"></span></div><span class="num">${c.n}</span></div>`).join("")}</section>
      <section class="card flush" style="flex:2 1 560px"><div class="spread" style="padding:16px 20px;border-bottom:1px solid var(--rule-2)"><h3 style="margin:0">الملفات المعلَّمة</h3><span class="small muted">اضغط على ملف لتفتح أسبابه</span></div>
        <div class="scroll-x"><table><thead><tr><th>الخطورة</th><th>الملف</th><th>السبب الأول</th><th>البند</th></tr></thead><tbody>
        ${flagged.map((r) => `<tr class="row-link" data-href="#/file/${r.id}"><td><span class="pts ${AW.ptsClass(r.score)}">${r.score}</span></td>
          <td>${AW.fileLink(r.id)}<div class="small muted">${AW.id(r.agent)} · ${esc(r.gov)}</div></td><td>${esc(r.alerts[0].title)}${r.alerts.length > 1 ? ` <span class="small muted">و${r.alerts.length - 1} غيره</span>` : ""}</td>
          <td>${AW.clauses(r.alerts[0].clause)}</td></tr>`).join("")}</tbody></table></div></section></div>` : `
    <section class="card" style="display:flex;align-items:center;gap:18px"><span style="width:56px;height:56px;border-radius:50%;background:var(--teal-soft);color:var(--teal);display:flex;align-items:center;justify-content:center">${AW.icon("check", 28)}</span>
      <div><h3 style="margin:0 0 4px">لم تجد الفحوص أي مخالفة</h3><p class="muted">كل الملفات داخل ساعات العقد، بخدمات مسموح بها، من أصحابها، ببيانات مطابقة، وبلا صلة بحسابات احتيال.</p></div></section>`}
    <div class="cols">
      <section class="card flush" style="flex:1 1 420px"><div style="padding:16px 20px;border-bottom:1px solid var(--rule-2)"><h3 style="margin:0">الوكلاء في هذه الدفعة</h3></div>
        <div class="scroll-x"><table><thead><tr><th>الوكيل</th><th>النوع والمنطقة</th><th>ملفات</th><th>عليها تنبيه</th><th>وضعه عند البنك</th></tr></thead><tbody>
        ${res.agents.map((a) => `<tr class="row-link" data-href="#/agent/${a.id}"><td>${AW.agentLink(a.id)}</td><td class="small">${esc(a.group)}</td><td class="num">${a.files}</td>
          <td class="num" style="${a.flagged ? "color:var(--risk)" : ""}">${a.flagged}</td><td>${a.needsReview ? '<span class="tag risk">يحتاج مراجعة</span>' : '<span class="tag ok">ضمن المماثلين</span>'}</td></tr>`).join("")}</tbody></table></div></section>
      ${res.groups.length ? `<section class="stack" style="flex:1 1 360px"><h3 style="margin:0">روابط مع ملفات البنك</h3>
        ${res.groups.map((g) => `<a class="card stack" href="#/group/${g.id}" style="gap:6px;padding:14px 16px"><div class="spread"><span class="id">${esc(g.id.replace("B:", ""))}</span>
          ${g.nodes.some((n) => n.kind === "fraud" || n.fraud) ? '<span class="tag risk">فيها حسابات ثبت احتيالها</span>' : '<span class="tag amber">هاتف أو رقم مشترك</span>'}</div>
          <span class="small">${AW.count(g.files, AW.W.file)} · ${AW.count(g.families, AW.W.family)} · منها ${g.batchFiles.length} من هذه الدفعة</span></a>`).join("")}</section>` : ""}
    </div>
    <p class="small muted">عرض تجريبي ببيانات اصطناعية. النقاط أوزان يتفق عليها البنك، والقرار للمراجِع.</p>`;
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
    AW.batch = res;
    try { sessionStorage.setItem(KEY, JSON.stringify(res)); } catch (e) { /* too large to keep: shown now only */ }
    if (res.ok) {
      inject(res);
      AW.store.event(`تحليل دفعة «${name}»: ${AW.count(res.files, AW.W.file)}، ${res.flagged} عليها تنبيه`, { who: "أنت (هذه الجلسة)" });
    }
    out.innerHTML = result(res);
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
