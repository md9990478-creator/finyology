"use strict";

const LEVELS = { low: "منخفض", medium: "متوسط", high: "عالي" }; // older requests, assessed with points
// "low" is not called low risk: the limit is for the average of the group, not for one customer.
const MODEL_LEVELS = { low: "ضمن حد الموافقة التجريبي", medium: "محتاج مراجعة", high: "خطر عالي" };
const RECOMMENDATIONS = {
  approve: ["موافقة", "good"],
  review: ["مراجعة", ""],
  decline: ["رفض", "bad"],
};

let selectedId = null;
let shownVersion = "";
let lastList = "";

const officerName = () => $("officer").value.trim();
const when = (iso) => new Date(iso).toLocaleString("ar-EG", { dateStyle: "short", timeStyle: "short" });
const card = (title, ...children) => el("section", { class: "card" }, el("h2", {}, title), ...children);
const fact = (label, value) => el("div", {}, el("dt", {}, label), el("dd", {}, value));

// ---------------------------------------------------------------- list

function renderList(requests) {
  const fresh = requests.filter((item) => item.status === "new").length;
  $("list-title").textContent = fresh ? `الطلبات (${fresh} جديد)` : "الطلبات";
  $("list").replaceChildren(...(requests.length ? requests.map((item) => el("button", {
    type: "button",
    class: "request",
    "aria-current": item.id === selectedId ? "true" : null,
    onclick: () => openRequest(item.id),
  },
  el("strong", {}, item.name),
  el("span", {}, `${money(item.amount)} على ${item.months} شهر`),
  el("span", { class: item.status === "new" ? "tag new" : "tag" }, item.status_text))) : [
    el("p", { class: "muted" }, "لسه مفيش طلبات. افتح صفحة العميل وابعت طلب."),
  ]));
}

async function refresh() {
  try {
    const { requests } = await api("/api/bank/requests");
    const signature = JSON.stringify([requests, selectedId]);
    if (signature !== lastList) {
      lastList = signature;
      renderList(requests);
    }
    // Reload the open request only if someone changed it, so a half-written decision is not lost.
    const open = requests.find((item) => item.id === selectedId);
    if (open && shownVersion && open.updated_at !== shownVersion) await loadDetail(selectedId);
    showMessage($("page-error"), "");
  } catch (error) {
    showMessage($("page-error"), error.message);
  }
}

async function openRequest(id) {
  selectedId = id;
  shownVersion = "";
  try {
    await loadDetail(id);
    if (matchMedia("(max-width: 760px)").matches) $("detail").scrollIntoView();
  } catch (error) {
    showMessage($("page-error"), error.message);
  }
  await refresh();
}

async function loadDetail(id) {
  const request = await api(`/api/bank/requests/${id}`);
  if (id === selectedId) renderDetail(request); // ignore a slow answer for another request
}

// ---------------------------------------------------------------- detail

function renderDetail(request) {
  shownVersion = request.updated_at;
  const decidable = ["ready", "needs_docs"].includes(request.status);
  $("detail").replaceChildren(...[
    applicationCard(request),
    iscoreCard(request),
    request.assessment && billsCard(request.assessment),
    request.assessment && assessmentCard(request.assessment),
    decidable ? decisionCard(request) : resultCard(request),
    historyCard(request.events),
  ].filter(Boolean));
}

function applicationCard(request) {
  return card("1. بيانات العميل",
    el("p", {}, el("span", { class: "tag" }, request.status_text), " رقم الطلب: ", el("bdi", {}, request.code)),
    el("p", { class: "muted" }, "كل اللي هنا كلام العميل، والبنك لازم يتأكد منه."),
    request.old_format && el("p", { class: "notice info" },
      "الطلب ده اتبعت قبل إضافة الأسئلة الجديدة، فإجاباتها مش موجودة."),
    request.sections.flatMap((section) => [
      el("h3", {}, section.title),
      el("dl", {}, section.items.map((item) => fact(item.label, item.value))),
    ]));
}

function iscoreCard(request) {
  if (!["new", "needs_info"].includes(request.status)) {
    return card("2. استعلام I-Score (محاكاة)",
      el("p", {}, request.status === "usual"
        ? "يوجد سجل. الطلب خرج من FinYology واتحول لإجراءات البنك العادية."
        : "لا يوجد سجل، فالمنصة كمّلت التقييم."));
  }
  const error = el("p", { class: "notice bad", role: "alert", hidden: true });
  const send = (result) => (event) => withButton(event.currentTarget, error, async () => {
    const updated = await api(`/api/bank/requests/${request.id}/iscore`, { result, officer: officerName() });
    if (request.id === selectedId) renderDetail(updated);
    await refresh();
  });
  return card("2. استعلام I-Score (محاكاة)",
    el("p", {}, request.status === "needs_info"
      ? "الاستعلام اللي فات ماكملش. بعد ما تتأكد من البيانات، اختار النتيجة الجديدة:"
      : "مفيش اتصال حقيقي بـ I-Score. اختار النتيجة اللي عايز تجربها:"),
    el("div", { class: "actions" },
      el("button", { type: "button", class: "primary", onclick: send("no_record") }, "لا يوجد سجل"),
      el("button", { type: "button", onclick: send("has_record") }, "يوجد سجل"),
      el("button", { type: "button", onclick: send("error") }, "خطأ في البيانات")),
    error);
}

/** One service: a short summary, then what happened in each month. */
function billHistory(service) {
  const title = el("h3", {}, `${service.name} (رقم آخره ${service.account_end})`);
  if (service.status === "not_matched") {
    return [title, el("p", {}, "الرقم مش مطابق للعميل، فمفيش بيانات. ده مش بيقلل التقييم.")];
  }
  if (!service.months.length) return [title, el("p", {}, "الرقم مطابق، بس مفيش فواتير متسجلة.")];
  const delay = service.longest_delay ? ` أطول تأخير ${service.longest_delay} يوم.` : "";
  const unpaid = service.unpaid ? ` لسه ماتدفعش: ${service.unpaid}.` : "";
  return [
    title,
    el("p", {}, service.status === "prepaid"
      ? `عداد كارت، فمفيش ميعاد دفع نقيسه. متوسط الشحن ${money(service.average)}.`
      : `اتدفع في ميعاده: ${service.on_time} من ${service.due} فاتورة. متوسط الفاتورة ${money(service.average)}.${delay}${unpaid}`),
    el("ol", { class: "months" }, service.months.map((bill) => {
      const [year, month] = bill.month.split("-");
      const [tone, text] = billResult(bill);
      return el("li", { class: tone },
        el("bdi", { dir: "ltr" }, `${month}/${year}`),
        el("strong", {}, money(bill.amount)),
        text && el("span", {}, text));
    })),
  ];
}

/** Style and text for one bill. A prepaid top-up has neither, because it has no due date. */
function billResult(bill) {
  if (bill.not_due) return [null, "لسه ميعادها ماجاش"];
  if (bill.days_late === undefined) return [null, ""];
  if (bill.unpaid) return ["late", `✗ ماتدفعتش، متأخرة ${bill.days_late} يوم`];
  return bill.days_late ? ["late", `✗ متأخر ${bill.days_late} يوم`] : ["on-time", "✓ في ميعاده"];
}

function billsCard({ bills }) {
  const title = "3. سجل الفواتير لآخر 12 شهر (محاكاة)";
  if (!bills) {
    return card(title, el("p", {}, bills === null
      ? "العميل ماوافقش على مشاركة سجل الفواتير. ده مش بيقلل تقييمه."
      : "الطلب ده اتقيّم قبل إضافة سجل الفواتير."));
  }
  return card(title,
    el("p", { class: "notice" }, "دي بيانات وهمية من شيتات Excel للتجربة. مفيش اتصال بالشركات ولا اتفاق معاها."),
    el("dl", {},
      fact("اتدفع في ميعاده", bills.total ? `${bills.on_time} من ${bills.total} فاتورة` : "مفيش فواتير ليها ميعاد"),
      bills.average !== null && fact("متوسط كل الخدمات في الشهر", money(bills.average))),
    bills.services.flatMap(billHistory));
}

function budgetList({ income, costs, instalment, left }) {
  const line = (label, value) => el("li", {}, el("span", {}, label), el("span", {}, value));
  return el("ul", { class: "plain budget" },
    line("صافي الدخل", money(income)),
    costs.map((cost) => line(`ناقص ${cost.label}`, money(cost.amount))),
    line("ناقص القسط المطلوب", money(instalment)),
    el("li", { class: left < 0 ? "bad-text" : null },
      el("strong", {}, left < 0 ? "عجز كل شهر" : "المتبقي كل شهر"),
      el("strong", {}, money(Math.abs(left)))));
}

/** A heading and a list, or nothing when the list is empty. */
const listSection = (title, items) => (items?.length
  ? [el("h3", {}, title), el("ul", { class: "plain" }, items.map((item) => el("li", {}, item)))] : []);

const reasonList = (reasons) => el("ul", { class: "plain" }, reasons.map((reason) => el("li", {
  class: reason.effect === "good" ? "good-text" : "bad-text",
}, `${reason.effect === "good" ? "▼ بيقلل الخطر: " : "▲ بيزود الخطر: "}${reason.text}`)));

/** The model's result, or why there is none. */
function riskSection({ risk, terms }) {
  const loanFacts = [
    fact("قسط القرض المطلوب", money(terms.instalment)),
    fact("كل الأقساط من الدخل", percent(terms.ratio)),
  ];
  if (risk.pd === null) {
    return [el("p", { class: "notice info" }, `الموديل ماقدرش يقيّم الطلب. ${risk.note}`), el("dl", {}, loanFacts)];
  }
  return [
    el("dl", {},
      fact("احتمال التعثر (تجريبي)", percent(risk.pd)),
      fact("نتيجة الموديل", MODEL_LEVELS[risk.level]),
      loanFacts),
    risk.level === "high" && el("p", { class: "notice info" },
      "الخطر العالي محتاج مراجعة الموظف. الموديل لوحده مش بيوصي بالرفض."),
    el("p", { class: "muted" },
      `حد الموافقة التجريبي ${percent(risk.low_up_to)}. في بيانات التحقق، متوسط التعثر لكل اللي تحت الحد كان `
      + `${percent(risk.benchmark)} أو أقل، بس ده متوسط المجموعة كلها، مش نسبة كل عميل لوحده. `
      + `الخطر العالي من ${percent(risk.high_from)}. `
      + `وفي بيانات الاختبار، التعثر الحقيقي لكل اللي مالهمش سجل كان ${percent(risk.average)}.`),
    el("p", { class: "notice" },
      "الموديل اتعلم من بيانات Home Credit، ودي مش بيانات مصرية. النسبة دي للتجربة، مش احتمال حقيقي لعميل مصري."),
    risk.reasons.length > 0 && el("h3", {}, "أهم العوامل في حساب الموديل"),
    risk.reasons.length > 0 && reasonList(risk.reasons),
    risk.reasons.length > 0 && el("p", { class: "muted" }, "دي علاقات لقاها الموديل في البيانات، ومش معناها إنها سبب التعثر."),
  ];
}

/** Requests assessed before the model replaced the made-up points. Their saved result is not changed. */
function oldPointsSection({ level, points, terms, reasons }) {
  return [
    el("p", { class: "notice info" }, "الطلب ده اتقيّم بالنقاط التجريبية القديمة، قبل ما نستخدم الموديل."),
    el("dl", {},
      fact("مستوى الخطر التجريبي", LEVELS[level]),
      fact("النقاط القديمة (الأعلى أأمن)", `${points} من 100`),
      fact("قسط القرض المطلوب", money(terms.instalment)),
      fact("كل الأقساط من الدخل", percent(terms.ratio))),
    el("h3", {}, "أسباب مستوى الخطر"),
    reasonList(reasons),
  ];
}

// Older saved assessments may have no budget, insights, bills or model result, so those parts are optional.
function assessmentCard(assessment) {
  const [label, tone] = RECOMMENDATIONS[assessment.recommendation];
  const { budget, insights } = assessment;
  return card("4. تقييم المنصة (تجريبي)",
    el("p", { class: `notice ${tone}` }, "التوصية: ", el("strong", {}, label)),
    assessment.risk ? riskSection(assessment) : oldPointsSection(assessment),
    budget ? [el("h3", {}, "ميزانية الشهر مع القرض المطلوب (بأرقام العميل)"), budgetList(budget)] : [],
    el("h3", {}, "قواعد البنك (إعدادات تجريبية)"),
    el("ul", { class: "plain" }, assessment.checks.map((check) => el("li", {
      class: check.ok ? "good-text" : "bad-text",
    }, `${check.ok ? "✓ تمام" : "✗ محتاج انتباه"} - ${check.name}: ${check.detail}`))),
    listSection("عروض بديلة", assessment.offers.map((offer) => {
      const left = typeof offer.remaining === "number" ? `، وهيتبقى ${money(offer.remaining)} في الشهر` : "";
      return `${offer.label}: ${termsText(offer)} (كل الأقساط ${percent(offer.ratio)} من الدخل${left})`;
    })),
    listSection("نقط محتاجة مراجعة", insights?.check),
    listSection("نقط بتدعم الطلب (محتاجة تأكيد)", insights?.support),
    insights && (insights.check.length > 0 || insights.support.length > 0) && el("p", { class: "muted" },
      "النقط دي بتساعد الموظف، ومش بتغيّر نتيجة الموديل ولا التوصية."));
}

/** A starting message the officer should edit before sending. */
function suggestedMessage(decision, assessment) {
  if (decision === "documents") return `محتاجين منك: ${(assessment.documents || ["إثبات دخل"]).join("، ")}.`;
  if (decision === "offer") return "القسط المطلوب كبير بالنسبة لدخلك والتزاماتك، فجهزنالك عرض أنسب.";
  if (decision === "decline") {
    // Model factors (such as age or family status) are not reasons to decline, so only bank rules are
    // suggested. If every rule passes, the officer must write the reason. Older assessments keep their points.
    const reasons = assessment.checks.filter((check) => !check.ok).map((check) => check.name);
    if (!assessment.risk) {
      reasons.push(...assessment.reasons.filter((reason) => reason.effect === "bad").map((reason) => reason.text));
    }
    return reasons.length ? `ماقدرناش نوافق دلوقتي. الأسباب: ${reasons.join("، ")}.` : "";
  }
  return "";
}

function decisionCard(request) {
  const assessment = request.assessment;
  const choice = el("select", { required: true },
    el("option", { value: "" }, "اختار"),
    assessment.terms.affordable && el("option", { value: "approve" }, "موافقة مبدئية على نفس الطلب"),
    assessment.offers.length > 0 && el("option", { value: "offer" }, "إرسال عرض بديل للعميل"),
    el("option", { value: "documents" }, "طلب مستندات"),
    el("option", { value: "decline" }, "رفض"));
  const offer = el("select", {}, assessment.offers.map((item, index) =>
    el("option", { value: index }, `${item.label}: ${termsText(item)}`)));
  const offerField = el("label", { class: "full", hidden: true }, "العرض", offer);
  const message = el("textarea", { maxlength: 500 });
  const note = el("textarea", { maxlength: 500 });
  const error = el("p", { class: "notice bad", role: "alert", hidden: true });
  const button = el("button", { class: "primary", type: "submit" }, "سجّل القرار وابعته للعميل");
  let suggestion = "";

  choice.addEventListener("change", () => {
    offerField.hidden = choice.value !== "offer";
    message.required = ["documents", "decline"].includes(choice.value);
    // Replace the message only if the officer has not written their own.
    if (message.value === suggestion) message.value = suggestedMessage(choice.value, assessment);
    suggestion = suggestedMessage(choice.value, assessment);
  });

  const formNode = el("form", {
    onsubmit: (event) => {
      event.preventDefault();
      withButton(button, error, async () => {
        const updated = await api(`/api/bank/requests/${request.id}/decision`, {
          officer: officerName(),
          decision: choice.value,
          offer_index: choice.value === "offer" ? Number(offer.value) : null,
          message: message.value,
          note: note.value,
        });
        if (request.id === selectedId) renderDetail(updated);
        await refresh();
      });
    },
  },
  el("div", { class: "grid" }, el("label", {}, "القرار", choice), offerField),
  el("label", {}, "رسالة للعميل (راجعها قبل الإرسال)", message),
  el("label", {}, "ملاحظة داخلية (مطلوبة لو قرارك مختلف عن التوصية، أو لو كمّلت بعد المراجعة)", note),
  error,
  el("div", { class: "actions" }, button));

  return card("5. قرار الموظف",
    el("p", { class: "muted" }, "المنصة بتقترح، والموظف هو اللي بيقرر."),
    request.status === "needs_docs" && el("p", { class: "notice info" },
      "البنك طلب مستندات. بعد ما تراجعها برا التجربة، سجّل القرار."),
    formNode);
}

function resultCard(request) {
  if (["new", "needs_info", "usual"].includes(request.status)) return null;
  return card("5. النتيجة",
    el("p", {}, el("strong", {}, request.status_text)),
    request.final_terms && el("p", {}, termsText(request.final_terms)),
    request.customer_message && el("p", {}, `الرسالة اللي وصلت للعميل: ${request.customer_message}`));
}

function historyCard(events) {
  return card("سجل الطلب", el("ul", { class: "plain" }, events.map((item) => el("li", {},
    el("strong", {}, `${item.actor}: ${item.action}`),
    el("div", { class: "muted" }, when(item.at)),
    item.detail && el("div", {}, item.detail)))));
}

refresh();
setInterval(refresh, POLL_MS);
