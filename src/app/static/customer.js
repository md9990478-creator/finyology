"use strict";

const STEPS = ["الطلب اتبعت", "استعلام I-Score", "مراجعة الموظف", "النتيجة"];
const FINAL_STATUSES = ["usual", "offer_accepted", "offer_declined", "approved", "declined"];
const CODE_KEY = "finyology-demo-code";

const form = $("apply-form");
const fields = form.elements;
const steps = [...form.querySelectorAll(".step")];
let options = null; // choices and limits from the server
let currentStep = 0;
let trackedCode = "";
let lastResult = "";
let pollTimer = 0;
let quoteTimer = 0;
let quoteNumber = 0;

// The code is remembered only to make the demo easier; the page works without storage.
function savedCode() {
  try { return localStorage.getItem(CODE_KEY) || ""; } catch { return ""; }
}
function saveCode(code) {
  try { localStorage.setItem(CODE_KEY, code); } catch { /* storage is blocked: the code stays on screen */ }
}

// ---------------------------------------------------------------- apply

function fillSelect(name, entries) {
  fields[name].replaceChildren(
    el("option", { value: "" }, "اختار"),
    ...entries.map(([value, text]) => el("option", { value }, text)),
  );
}

const checkedValues = (name) => [...form.querySelectorAll(`input[name="${name}"]:checked`)].map((box) => box.value);

function fillChecks(name, entries) {
  const checked = checkedValues(name);
  $(name).replaceChildren(...entries.map(([value, text]) => el("label", { class: "check" },
    el("input", { type: "checkbox", name, value, checked: checked.includes(value) }),
    el("span", {}, text))));
}

async function loadOptions() {
  options = await api("/api/options");
  for (const [name, choices] of Object.entries(options.choices)) fillSelect(name, Object.entries(choices));
  fillSelect("months", options.terms.map((months) => [months, `${months} شهر`]));
  fillChecks("guarantees", Object.entries(options.guarantees));
  fields.amount.min = options.min_loan;
  fields.amount.max = options.max_loan;
  updateFields();
}

/** Hidden fields are also disabled, so they are neither checked nor sent. */
function toggle(id, show) {
  $(id).hidden = !show;
  for (const field of $(id).querySelectorAll("input, select")) field.disabled = !show;
}

/** Show only the questions that fit the customer's answers. */
function updateFields() {
  if (!options) return;
  const job = fields.job.value;
  toggle("rent-field", fields.housing.value === "rented");
  const working = !options.jobs_without_tenure.includes(job);
  toggle("years-field", working);
  toggle("occupation-field", job && working);
  toggle("work-city-field", job && working);
  toggle("sector-field", options.jobs_with_contract.includes(job));
  toggle("contract-field", options.jobs_with_contract.includes(job));
  toggle("size-field", job === "private");
  toggle("gameya-fields", fields.gameya_done.checked);
  toggle("shop-fields", fields.shop_done.checked);
  toggle("bills-fields", fields.consent_bills.checked);
  toggle("wallet-fields", fields.consent_wallet.checked);
  fields.phone_years.max = Math.min(60, Number(fields.age.value) || 60); // the same limit the server uses
  // The same limit the server uses: nobody starts work before 15.
  fields.years_employed.max = Math.min(60, Math.max(0, (Number(fields.age.value) || 75) - 15));
  checkBillAccounts();
}

function updateProofs() {
  const allowed = options?.job_proofs[fields.job.value] || [];
  fillChecks("proofs", allowed.map((proof) => [proof, options.proofs[proof]]));
  $("proofs-field").hidden = !allowed.length;
}

function checkBillAccounts() {
  const accounts = [fields.account_electricity, fields.account_water, fields.account_gas];
  const missing = fields.consent_bills.checked && accounts.every((field) => !field.value.trim());
  accounts[0].setCustomValidity(missing ? "اكتب رقم حساب واحد على الأقل." : "");
}

function updateQuote() {
  clearTimeout(quoteTimer);
  const current = ++quoteNumber;
  const { amount, months } = fields;
  if (!options || !amount.value || !amount.checkValidity() || !months.value) {
    $("quote").textContent = "اكتب المبلغ والمدة عشان تشوف القسط التقريبي.";
    return;
  }
  quoteTimer = setTimeout(async () => {
    let text;
    try {
      const query = new URLSearchParams({ amount: amount.value, months: months.value });
      const quote = await api(`/api/quote?${query}`);
      text = `القسط التقريبي: ${money(quote.instalment)} في الشهر (بفايدة تجريبية ${percent(options.annual_rate)} في السنة).`;
    } catch (error) {
      text = error.message;
    }
    if (current === quoteNumber) $("quote").textContent = text; // ignore an older, slower answer
  }, 250);
}

/** Every visible answer by field name. Numbers are sent as numbers, and an empty number as null. */
function readApplication() {
  const data = { proofs: checkedValues("proofs"), guarantees: checkedValues("guarantees") };
  for (const field of form.querySelectorAll("input[name], select[name]")) {
    if (field.disabled || field.name in data) continue;
    if (field.type === "checkbox") data[field.name] = field.checked;
    else if (field.type === "number" || field.name === "months") {
      data[field.name] = field.value === "" ? null : Number(field.value);
    } else data[field.name] = field.value;
  }
  return data;
}

function showStep(index) {
  currentStep = index;
  steps.forEach((step, position) => { step.hidden = position !== index; });
  $("step-text").textContent = `الخطوة ${index + 1} من ${steps.length}`;
  $("back").hidden = index === 0;
  $("send").textContent = index === steps.length - 1 ? "ابعت الطلب للبنك" : "التالي";
  showMessage($("apply-error"), "");
}

function goToStep(index) {
  showStep(index);
  steps[index].querySelector("legend").focus({ preventScroll: true });
  $("apply-view").scrollIntoView();
}

/** Show the browser's message on the first wrong answer in this step. */
function stepIsValid() {
  const wrong = [...steps[currentStep].querySelectorAll("input, select")].find((field) => !field.checkValidity());
  wrong?.reportValidity();
  return !wrong;
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  if (!options || !stepIsValid()) return; // without options the load error is already on the page
  if (currentStep < steps.length - 1) {
    goToStep(currentStep + 1);
    return;
  }
  withButton($("send"), $("apply-error"), async () => {
    const { code } = await api("/api/requests", readApplication());
    saveCode(code);
    form.reset();
    updateFields();
    updateProofs();
    updateQuote();
    showStep(0);
    showView("track");
    await startTracking(code);
    window.scrollTo(0, 0);
  });
});
form.addEventListener("change", updateFields);
form.addEventListener("input", checkBillAccounts);
fields.job.addEventListener("change", updateProofs);
fields.amount.addEventListener("input", updateQuote);
fields.months.addEventListener("change", updateQuote);
$("back").addEventListener("click", () => goToStep(currentStep - 1));

// ---------------------------------------------------------------- track

function renderResult(result) {
  const box = $("track-result");
  const tone = { approved: "good", offer_accepted: "good", declined: "bad" }[result.status] || "info";
  const offerError = el("p", { class: "notice bad", role: "alert", hidden: true });
  const answer = (accept) => (event) => withButton(event.currentTarget, offerError, async () => {
    showResult(await api("/api/offer-answer", { code: result.code, accept }));
  });

  box.replaceChildren(...[
    el("p", { class: "muted" }, "رقم طلبك. احتفظ بيه عشان تتابع:"),
    el("p", { class: "code" }, result.code),
    el("ol", { class: "steps" }, STEPS.map((text, index) => el("li", {
      class: index < result.step ? "done" : null,
      "aria-current": index === result.step - 1 ? "step" : null,
    }, text))),
    el("p", { class: `notice ${tone}` }, result.status_text),
    result.bank_message && el("p", {}, el("strong", {}, "رسالة البنك: "), result.bank_message),
    el("p", {}, el("strong", {}, "طلبك: "), `${money(result.requested.amount)} على ${result.requested.months} شهر`),
    result.terms && el("p", {},
      el("strong", {}, result.status.startsWith("offer") ? "العرض البديل: " : "تفاصيل الموافقة المبدئية: "),
      `${termsText(result.terms)}. إجمالي السداد ${money(result.terms.total)}.`),
    result.status === "offer" && el("div", { class: "actions" },
      el("button", { class: "primary", type: "button", onclick: answer(true) }, "أقبل العرض"),
      el("button", { type: "button", onclick: answer(false) }, "أرفض العرض")),
    result.status === "offer" && offerError,
  ].filter(Boolean)); // parts that do not apply are false or empty
}

function showResult(result) {
  const text = JSON.stringify(result);
  if (text !== lastResult) {
    lastResult = text;
    renderResult(result);
  }
  $("track-result").hidden = false;
  if (FINAL_STATUSES.includes(result.status)) stopTracking();
}

function stopTracking() {
  clearInterval(pollTimer);
  pollTimer = 0;
}

async function refreshTracking(code) {
  const result = await api("/api/track", { code });
  if (code === trackedCode) showResult(result); // ignore answers for a code we left
}

async function startTracking(code) {
  stopTracking();
  trackedCode = code;
  lastResult = "";
  $("track-result").hidden = true;
  $("track-form").elements.code.value = code;
  pollTimer = setInterval(async () => {
    try {
      await refreshTracking(code);
      showMessage($("track-error"), "");
    } catch (error) {
      showMessage($("track-error"), error.message);
    }
  }, POLL_MS);
  try {
    await refreshTracking(code);
  } catch (error) {
    stopTracking();
    throw error;
  }
}

$("track-form").addEventListener("submit", (event) => {
  event.preventDefault();
  withButton($("track-button"), $("track-error"), async () => {
    const code = $("track-form").elements.code.value.trim().toUpperCase();
    await startTracking(code);
    saveCode(code);
  });
});

// ---------------------------------------------------------------- views

function showView(name) {
  for (const view of ["apply", "track"]) {
    $(`${view}-view`).hidden = view !== name;
    $(`show-${view}`).setAttribute("aria-pressed", String(view === name));
  }
}

$("show-apply").addEventListener("click", () => showView("apply"));
$("show-track").addEventListener("click", () => {
  showView("track");
  if (!trackedCode) $("track-form").elements.code.value = savedCode();
});

showStep(0);
loadOptions().catch((error) => showMessage($("apply-error"), error.message));
