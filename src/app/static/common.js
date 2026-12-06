"use strict";

const POLL_MS = 4000;

const $ = (id) => document.getElementById(id);
const money = (value) => `${Math.round(value).toLocaleString("en-US")} جنيه`;
const percent = (value) => `${(value * 100).toFixed(1)}%`;

/** Call the local API. Errors always come back as an Arabic message. */
async function api(path, body) {
  const options = body === undefined ? {} : {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  };
  let response;
  let data;
  try {
    response = await fetch(path, options);
    data = await response.json();
  } catch {
    throw new Error("مش عارفين نوصل للسيرفر. اتأكد إنه شغال وجرّب تاني.");
  }
  if (!response.ok) throw new Error(data.error || "حصلت مشكلة. جرّب تاني.");
  return data;
}

/** Create an element. Text is always added as text, never as HTML, so user input cannot inject code. */
function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(props)) {
    if (key.startsWith("on")) node.addEventListener(key.slice(2), value);
    else if (value === true) node.setAttribute(key, "");
    else if (value !== false && value !== null && value !== undefined) node.setAttribute(key, value);
  }
  node.append(...children.flat().filter((child) => child !== null && child !== undefined && child !== false));
  return node;
}

function showMessage(node, text) {
  node.textContent = text;
  node.hidden = !text;
}

/** Run an action with its button disabled, showing any error in errorNode. */
async function withButton(button, errorNode, action) {
  showMessage(errorNode, "");
  button.disabled = true;
  try {
    await action();
  } catch (error) {
    showMessage(errorNode, error.message);
    errorNode.scrollIntoView({ block: "nearest" });
  } finally {
    button.disabled = false;
  }
}

const termsText = (terms) => `${money(terms.amount)} على ${terms.months} شهر، والقسط ${money(terms.instalment)} في الشهر`;
