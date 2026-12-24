const CLASSES = ["Låg", "Medel", "Hög"];
const FACTORS = ["Skuld", "Arbetslöshet", "Försörjning", "Befolkning", "Skattekraft"];
// Same number format as app/formatting.py: narrow no-break space, comma, ASCII minus.
const kr = (v) => String(v).replace(/\B(?=(\d{3})+$)/g, "\u202f");
const dec = (v, d) => Math.abs(v).toFixed(d).replace(".", ",");
const signed = (v, d = 2) => {
  const s = dec(v, d);
  return Number(v.toFixed(d)) === 0 ? s : (v > 0 ? "+" : "-") + s;
};
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
const fold = (s) => s.toLocaleLowerCase("sv");

function card(d, code, year, pinned) {
  const r = d.years[year][code];
  if (!r) return "";
  const [cls, rank, kri, parts, debt, unemp, pop, tax, band, twin, dep, robust] = r;
  const n = Object.keys(d.years[year]).length;
  const x = (p) => ((p - 1) / (n - 1)) * 380;
  const count = [0, 0, 0];
  Object.values(d.years[year]).forEach((v) => count[v[0]]++);
  const w2 = (count[2] / n) * 380, w1 = (count[1] / n) * 380;
  const bandBox = band
    ? `<rect x="${Math.max(1, x(band[0]) - 4)}" y="5" width="${Math.max(8, x(band[1]) - x(band[0]) + 8)}" height="22" class="band"/>`
    : "";
  const largest = Math.max(...parts.map(Math.abs));
  const scale = d.scales.find((s) => largest <= s) ?? largest;
  const bars = parts.map((v, i) => {
    const w = (Math.abs(v) / scale) * 148;
    return `<div class="b"><span>${FACTORS[i]}</span><svg class="bar" viewBox="0 0 300 16" height="16" aria-hidden="true">
      <rect x="${v >= 0 ? 150 : 150 - w}" y="3" width="${Math.max(w, 1.5)}" height="10" class="${v >= 0 ? "up" : "down"}"/>
      <line x1="150" x2="150" y1="0" y2="16" class="zero"/></svg>
      <b class="${v > 0.004 ? "p" : v < -0.004 ? "m" : ""}">${signed(v)}</b></div>`;
  }).join("");
  const t = twin && d.years[year][twin];
  return `<header class="n"><span>Faktakort · kommun ${code}</span>${pinned ? '<button type="button" data-act="close" aria-label="Stäng faktakortet">×</button>' : "<span>Klicka för att låsa</span>"}</header>
  <div class="body">
    <div class="top"><div><h3>${esc(d.names[code])}</h3><div class="lan">${esc(d.counties[code.slice(0, 2)] || "")}</div></div>
      <div class="right"><span class="badge c${cls}">${CLASSES[cls]} risk</span><div class="score">KRI ${kri < 0 ? "-" : ""}${dec(kri, 2)}</div></div></div>
    <div><div class="n lab">Rang ${rank} av ${n}${band ? `, osäkerhet ${band[0]} - ${band[1]}` : ""}</div>
      <svg class="ladder" viewBox="0 0 380 32" role="img" aria-label="Rang ${rank} av ${n}"><rect x="0" y="10" width="${w2}" height="12" class="hi"/><rect x="${w2}" y="10" width="${w1}" height="12" class="mid"/><rect x="${w2 + w1}" y="10" width="${380 - w1 - w2}" height="12" class="lo"/>${bandBox}<circle cx="${Math.min(377, Math.max(3, x(rank)))}" cy="16" r="3.5" class="spot"/></svg>${robust === false ? '<div class="edge">Gränsfall, klassen är känslig för vikterna</div>' : ""}</div>
    <div><div class="n lab split"><span>Vad driver värdet</span><span>Skala ±${dec(scale, 1)}</span></div>${bars}
      <div class="b sum"><span>KRI totalt</span><span></span><b class="${kri > 0 ? "p" : "m"}">${signed(kri)}</b></div></div>
    <div class="facts"><span>Skuld per invånare<strong>${kr(debt)} kr</strong></span><span>Öppet arbetslösa (18-65 år)<strong>${dec(unemp, 1)} %</strong></span>
      <span>Försörjningskvot<strong>${dec(dep, 3)}</strong></span><span>Befolkningstillväxt, 5 år<strong>${signed(pop, 1)} %</strong></span><span>Relativ skattekraft<strong>${dec(tax, 1)} %</strong></span>
      ${t ? `<span class="wide">Nästan samma skuld som ${esc(d.names[twin])}<strong>rang ${t[1]}, ${CLASSES[t[0]].toLocaleLowerCase("sv")} risk</strong></span>` : ""}</div>
    ${pinned ? '<button type="button" class="open" data-act="open">Öppna kommunanalysen</button>' : ""}
  </div>`;
}

export default function (component) {
  const { data: d, parentElement: root, setTriggerValue } = component;
  const $ = (s) => root.querySelector(s);
  const svg = $(".map"), aside = $(".card"), input = $(".search input"), list = $(".search ul"), range = $("#atlas-year");
  const years = Object.keys(d.years);
  const s = (root.__atlas ??= {});
  s.year = String(d.year);
  if (s.sent !== d.pinned || s.pinned === undefined) s.pinned = d.pinned || null;
  s.sent = d.pinned;

  if (!svg.childElementCount) {
    svg.setAttribute("viewBox", d.map.viewBox);
    svg.innerHTML = Object.entries(d.map.paths).map(([c, p]) => `<path data-c="${c}" d="${p}"/>`).join("");
  }
  const paths = Object.fromEntries([...svg.children].map((p) => [p.dataset.c, p]));

  const show = (code) => {
    svg.querySelectorAll(".on").forEach((p) => p.classList.remove("on"));
    if (code && paths[code]) {
      paths[code].classList.add("on");
      svg.appendChild(paths[code]);
    }
    aside.hidden = !code;
    aside.innerHTML = code ? card(d, code, s.year, code === s.pinned) : "";
  };
  const paint = () => {
    const rows = d.years[s.year], count = [0, 0, 0];
    for (const [c, p] of Object.entries(paths)) {
      const r = rows[c];
      p.classList.remove("c0", "c1", "c2");
      if (r) { p.classList.add("c" + r[0]); count[r[0]]++; }
    }
    $(".eyebrow").textContent = "Kommunal finansiell riskindikator · " + s.year;
    $(".legend").innerHTML = `<div class="n">Riskklass, ${count[0] + count[1] + count[2]} kommuner</div><div class="row">${CLASSES.map((c, i) => `<span><i style="background:var(--${["low", "medium", "high"][i]})"></i>${c} ${count[i]}</span>`).join("")}</div><small>Välj en kommun på kartan eller sök efter den för att öppna dess faktakort.</small>`;
    $(".ticks").innerHTML = years.map((y) => `<span class="${y === s.year ? "on" : ""}">${y.slice(2)}</span>`).join("");
    show(s.pinned);
  };
  const pin = (code) => {
    s.pinned = code;
    show(code);
    // On phones the card sits below the map; on wider screens it is already in view.
    if (code) aside.scrollIntoView({ block: "nearest" });
    setTriggerValue("kommun", code || "");
  };

  svg.onpointerover = (e) => { const c = e.target.dataset?.c; if (c && e.pointerType === "mouse" && !s.pinned) show(c); };
  svg.onpointerleave = () => { if (!s.pinned) show(null); };
  svg.onclick = (e) => { const c = e.target.dataset?.c; if (c) pin(c === s.pinned ? null : c); };
  aside.onclick = (e) => {
    const act = e.target.dataset?.act;
    if (act === "close") pin(null);
    if (act === "open") setTriggerValue("oppna", s.pinned);
  };

  range.min = years[0]; range.max = years[years.length - 1]; range.value = s.year;
  range.oninput = () => { s.year = range.value; range.setAttribute("aria-valuetext", s.year); paint(); };
  range.onchange = () => setTriggerValue("ar", Number(range.value));

  const names = Object.entries(d.names).sort((a, b) => a[1].localeCompare(b[1], "sv"));
  let hits = [], at = 0;
  const draw = () => {
    const q = fold(input.value.trim());
    hits = q ? [...names.filter((x) => fold(x[1]).startsWith(q)), ...names.filter((x) => !fold(x[1]).startsWith(q) && fold(x[1]).includes(q))].slice(0, 7) : [];
    at = 0;
    list.hidden = !hits.length;
    input.setAttribute("aria-expanded", String(!!hits.length));
    mark();
  };
  const mark = () => {
    list.innerHTML = hits.map(([c, n], i) => `<li role="option" id="hit-${c}" data-c="${c}" aria-selected="${i === at}"><span>${esc(n)}</span><span>${CLASSES[d.years[s.year][c]?.[0]] ?? ""}</span></li>`).join("");
    if (hits.length) input.setAttribute("aria-activedescendant", "hit-" + hits[at][0]);
    else input.removeAttribute("aria-activedescendant");
  };
  const choose = (code) => { input.value = d.names[code]; hits = []; list.hidden = true; input.setAttribute("aria-expanded", "false"); pin(code); };
  input.oninput = draw;
  input.onkeydown = (e) => {
    if (e.key === "ArrowDown" && hits.length) { at = (at + 1) % hits.length; mark(); e.preventDefault(); }
    else if (e.key === "ArrowUp" && hits.length) { at = (at + hits.length - 1) % hits.length; mark(); e.preventDefault(); }
    else if (e.key === "Enter" && hits.length) choose(hits[at][0]);
    else if (e.key === "Escape") { hits = []; list.hidden = true; }
  };
  list.onpointerdown = (e) => { const li = e.target.closest("li"); if (li) { e.preventDefault(); choose(li.dataset.c); } };

  const onKey = (e) => { if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); input.focus(); input.select(); } };
  document.addEventListener("keydown", onKey);
  paint();
  return () => document.removeEventListener("keydown", onKey);
}
