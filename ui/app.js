const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pct = (x, d = 1) => (100 * x).toFixed(d) + "%";
async function api(name, body = {}) {
  const r = await fetch("/api/" + name, { method: "POST", headers: { "Content-Type": "application/json", "X-App": "1" }, body: JSON.stringify(body) });
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || r.statusText);
  return data;
}
async function busy(out, label, fn) {
  out.innerHTML = `<div class="load"><i></i><span>${esc(label)}</span></div>`;
  try { const html = await fn(); if (html !== undefined) out.innerHTML = html; }
  catch (e) { out.innerHTML = `<p class="err">${esc(e.message)}</p>`; }
}
api("status").then((s) => { const el = $("#model"); if (el) { el.textContent = s.model || "no model running"; el.classList.toggle("off", !s.model); } });


const R = [["Own benchmark, out of 100", 81, 63, ""], ["Looks at the data when it needs to", 95, 42, "%"], ["Real people never seen in training", 88, 45, "%"], ["Declines out-of-scope requests", 65, 82, "%"], ["Grade-school maths (GSM8K)", 38, 91, "%"], ["Follows format instructions (IFEval)", 19, 69, "%"]];
function draw(f) {
  $$("nav button").forEach((b) => b.classList.toggle("on", b.dataset.f === f));
  $("#list").innerHTML = R.filter(([, a, b]) => f === "all" || (f === "up" ? a > b : a < b)).map(([n, a, b, u]) => `<div class="row ${a < b ? "down" : ""}"><h3>${n}<b>${a > b ? "+" : ""}${a - b}${u ? " points" : ""}</b></h3>
    <div class="b"><span>Shukrah-1</span><div><i data-w="${a}"></i></div><span>${a}${u}</span></div><div class="b base"><span>Base</span><div><i data-w="${b}"></i></div><span>${b}${u}</span></div></div>`).join("");
  requestAnimationFrame(() => requestAnimationFrame(() => $$("[data-w]").forEach((i) => (i.style.width = i.dataset.w + "%"))));
}
$$("nav button").forEach((b) => (b.onclick = () => draw(b.dataset.f)));
draw("all");
