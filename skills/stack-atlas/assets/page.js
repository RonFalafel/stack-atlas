"use strict";
/* Shows an atlas. Every view (the map in three styles, a flow, a proposal) is a drawing made by atlas.py:
 * places and lines in pixels. This script draws it, lights parts of it, and shows the facts behind them. */
const D = JSON.parse(document.getElementById("data").textContent);
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const STATUS = { live: "in production", partial: "only in some setups", dev: "development only", off: "switched off or not used", planned: "not built yet", unknown: "not confirmed" };
const ICONS = {
  search: '<path d="m21 21-4.34-4.34"/><circle cx="11" cy="11" r="8"/>', sliders: '<path d="M10 5H3M12 19H3M14 3v4M16 17v4M21 12h-9M21 19h-5M21 5h-7M8 10v4M8 12H3"/>',
  plus: '<path d="M5 12h14M12 5v14"/>', minus: '<path d="M5 12h14"/>', maximize: '<path d="M8 3H5a2 2 0 0 0-2 2v3M21 8V5a2 2 0 0 0-2-2h-3M3 16v3a2 2 0 0 0 2 2h3M16 21h3a2 2 0 0 0 2-2v-3"/>',
  play: '<path d="M5 5a2 2 0 0 1 3.008-1.728l11.997 6.998a2 2 0 0 1 .003 3.458l-12 7A2 2 0 0 1 5 19z"/>', pause: '<rect x="14" y="3" width="5" height="18" rx="1"/><rect x="5" y="3" width="5" height="18" rx="1"/>',
  left: '<path d="m15 18-6-6 6-6"/>', right: '<path d="m9 18 6-6-6-6"/>', down: '<path d="m6 9 6 6 6-6"/>', x: '<path d="M18 6 6 18M6 6l12 12"/>',
  gear: '<path d="M9.671 4.136a2.34 2.34 0 0 1 4.659 0 2.34 2.34 0 0 0 3.319 1.915 2.34 2.34 0 0 1 2.33 4.033 2.34 2.34 0 0 0 0 3.831 2.34 2.34 0 0 1-2.33 4.033 2.34 2.34 0 0 0-3.319 1.915 2.34 2.34 0 0 1-4.659 0 2.34 2.34 0 0 0-3.32-1.915 2.34 2.34 0 0 1-2.33-4.033 2.34 2.34 0 0 0 0-3.831A2.34 2.34 0 0 1 6.35 6.051a2.34 2.34 0 0 0 3.319-1.915"/><circle cx="12" cy="12" r="3"/>',
  info: '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/>',
  link: '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/><path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>' };
const icon = (name) => `<svg class="i" viewBox="0 0 24 24" aria-hidden="true">${ICONS[name]}</svg>`;
document.querySelectorAll("[data-icon]").forEach((e) => { e.innerHTML = icon(e.dataset.icon); });
const LOGO = 25, LINE = 14, GROUP_OF = {}, AREA = {}, GROUP = {};
const world = $("world"), svg = $("drawing"), stage = $("stage");
const calm = matchMedia("(prefers-reduced-motion: reduce)"), small = matchMedia("(max-width: 760px)");
let view = "map", sel = null, flow = null, box = { x: 0, y: 0, k: 1 }, els = {}, tagged = [];

for (const a of D.areas) { AREA[a.id] = a; for (const g of a.groups) GROUP[g.id] = { ...g, area: a.id }; }
for (const s of Object.values(D.services)) {
  const g = s.group || "~" + s.area;
  GROUP[g] ||= { id: g, name: AREA[s.area].name, area: s.area };
  (GROUP_OF[g] ||= []).push(s.id);
}
const flowById = Object.fromEntries([...D.flows.map((f, n) => [f.id, { ...f, n, kind: "flow" }]), ...D.proposals.map((p) => [p.id, { ...p, kind: "proposal" }])]);
const proposalOf = (v) => (v.startsWith("proposal:") || v.startsWith("flow:") ? flowById[v.slice(v.indexOf(":") + 1)] : null);
const apisIn = (v) => { const p = proposalOf(v); return p?.apis ? [...D.apis, ...p.apis] : D.apis; };
const service = (id) => D.services[id] || (proposalOf(view)?.services || []).find((s) => s.id === id);
const V = () => D.views[view];
/* where something stands in this view: the middle of its top, its size */
const namesOf = (id) => V().names?.[id] || D.names[id];
const spot = (id) => { const n = V().nodes[id], r = V().rows?.[id]; return view === "board" ? r && { x: r.x + r.w / 2, y: r.y, w: r.w, h: r.h, row: r } : n; };

/* ------------------------------------------------------------ settings */
const MEMORY = "stack-atlas-look";
const settings = { style: "main", theme: "auto", level: "calm", shows: {}, flows: "map", wheel: "zoom" };
/* How much the page shows. Each thing is on (1) or off (0) in the four levels, in this order. The reader can change that
 * table, and only the rows that differ are kept. What is off is never lost: pointing at something or opening it shows it. */
const LEVELS = { clean: ["Clean", "The services and the main path."], calm: ["Calm", "Adds the lines of flows, what travels on them, and a legend."],
  detailed: ["Detailed", "Adds the other lines, and what is not in production."], full: ["Full", "Shows everything there is, with every card unfolded."] };
const lone = !D.flows.length;                            /* without flows there is only one kind of line */
/* the third value: does this atlas have any? If not, the row is not in the table, but what the reader chose for it is kept */
const THINGS = {
  "On the map": { groups: ["Boxes around groups", "0111"], flows: [lone ? "Lines" : "Lines that a flow uses", "0111"], others: ["Other lines", "0011", !lone], broken: ["Lines not in production", "0011"],
    quiet: ["Lines of the most used services", "0001", D.quiet.length > 0], words: ["Labels: what travels", "0111"], roles: ["What a service does (Board)", "0111"], legend: ["Legend", "0111"], zoom: ["Zoom buttons", "0111"] },
  "In cards": { inflows: ["Its flows, unfolded", "0111"], facts: ["Repo, owner and so on, unfolded", "0011"], examples: ["Examples, unfolded", "0011"], apis: ["Every API, unfolded", "0001"], about: ["About this map, at the start", "0001"] },
  "In flows and proposals": { titles: ["Titles of all steps", "0111"], dot: ["The moving dot", "0111"], ends: ["Services and API of a step", "0011"], news: ["How much a proposal adds", "0111"] } };
const USUAL = Object.fromEntries(Object.values(THINGS).flatMap((rows) => Object.entries(rows).map(([key, [, row]]) => [key, row])));
const rowOf = (key) => settings.shows[key] || USUAL[key];
const shows = (key) => rowOf(key)[Object.keys(LEVELS).indexOf(settings.level)] === "1";
try { const old = JSON.parse(localStorage.getItem(MEMORY)); for (const k in settings) if (old?.[k]) settings[k] = old[k]; } catch { /* nothing kept, or not allowed to look */ }
if (!LEVELS[settings.level]) settings.level = "calm";
/* A link may ask for a level: ?level=full. It holds for this visit, and does not replace what the reader chose before */
let ownLevel = settings.level;
const asked = new URLSearchParams(location.search).get("level");
if (Object.hasOwn(LEVELS, asked)) settings.level = asked;
settings.shows = Object.fromEntries(Object.entries(settings.shows).filter(([key, row]) => USUAL[key] && /^[01]{4}$/.test(row)));
const night = matchMedia("(prefers-color-scheme: dark)"), host = document.documentElement;
let given = host.dataset.theme;        /* a site that shows this page may set its own theme on the root */
new MutationObserver(() => { if (host.dataset.theme !== host.dataset.mine) { given = host.dataset.theme; applySettings(); } }).observe(host, { attributes: true, attributeFilter: ["data-theme"] });
function applySettings() {
  document.body.dataset.off = Object.keys(USUAL).filter((key) => !shows(key)).join(" ");
  host.dataset.theme = host.dataset.mine = settings.theme === "auto" ? given || (night.matches ? "dark" : "light") : settings.theme;
}
function change(what, to) {
  settings[what] = to; applySettings();
  if (what === "level") {
    ownLevel = to;
    try { if (asked) history.replaceState(null, "", location.pathname + location.hash); } catch { /* a page opened from the disk keeps its address */ }
  }
  try { localStorage.setItem(MEMORY, JSON.stringify({ ...settings, level: ownLevel })); } catch { /* it holds until the page is closed */ }
}
night.addEventListener("change", applySettings);
/* the style on the screen: the chosen one, or the one that a link asked for. "main" is the drawing "map" */
let style = settings.style;
function base() { return style in D.views ? style : "map"; }

/* ------------------------------------------------------------ drawing */
const gap = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1]);
const toward = (p, q, by) => { const part = by / (gap(p, q) || 1); return p.map((v, k) => +(v + (q[k] - v) * part).toFixed(1)); };
/* a path through these points, with corners of at most r */
const round = (pts, r = 6) => pts.map((p, i) => {
  const before = pts[i - 1], after = pts[i + 1];
  if (!before || !after) return (before ? "L" : "M") + p;
  const corner = Math.min(r, gap(p, before) / 2, gap(p, after) / 2);
  return `L${toward(p, before, corner)}Q${p} ${toward(p, after, corner)}`;
}).join("");
function head(tip, from, n) {
  const l = Math.hypot(tip[0] - from[0], tip[1] - from[1]) || 1, ux = (tip[0] - from[0]) / l, uy = (tip[1] - from[1]) / l;
  const bx = tip[0] - ux * n, by = tip[1] - uy * n, w = n * 0.42;
  return `M${tip}L${bx - uy * w} ${by + ux * w}L${bx + uy * w} ${by - ux * w}Z`;
}
/* the same line, but ending inside its arrowhead */
function cut(pts, both, n) {
  const out = pts.map((p) => [...p]);
  const pull = (p, q) => { const l = Math.hypot(p[0] - q[0], p[1] - q[1]) || 1, m = Math.min(n * 0.7, l / 2); p[0] -= (p[0] - q[0]) / l * m; p[1] -= (p[1] - q[1]) / l * m; };
  pull(out[out.length - 1], out[out.length - 2]);
  if (both) pull(out[0], out[1]);
  return out;
}
const colorOf = (g) => `--c:var(--${g.color || AREA[g.area].color})`;
const image = (id, x, y, n) => { const s = service(id); return `<image href="${D.icons[s._icon]}" x="${x - n / 2}" y="${y - n / 2}" width="${n}" height="${n}"/>`; };
function drawNode(id, b) {
  const s = service(id), p = proposalOf(view), fresh = p?.services?.some((x) => x.id === id), job = p?.changes?.some((c) => c.service === id);
  const stop = view === "metro", main = !stop && !view.startsWith("flow:") && D.mainPath.includes(id), names = namesOf(id), r = stop ? 17 : 9, x = b.x - b.w / 2, word = fresh ? "new" : "new job";
  const rect = (cls, more, rx) => `<rect class="${cls}" x="${x - more}" y="${b.y - more}" width="${b.w + more * 2}" height="${b.h + more * 2}" rx="${rx + more}"/>`;
  return `<g class="node${main ? " main" : ""}${stop ? " stop" : ""}${fresh ? " new" : ""}" data-svc="${esc(id)}" tabindex="0" role="button" aria-label="${esc(s.name)}">` +
    `<rect class="pad" x="${x - 6}" y="${b.y}" width="${b.w + 12}" height="${b.h + 8 + names.length * LINE}"/>${rect("halo", 3, r)}${rect("tile" + (s.tile === "dark" ? " dark" : ""), 0, r)}` +
    image(id, b.x, b.y + b.h / 2, s.tile === "bare" && !stop ? b.w - 2 : stop ? 21 : LOGO) +
    `<text${b.say ? ` class="${b.say}"` : ""}>${names.map((n, k) => { const [x, y] = nameAt(b, names.length); return `<tspan x="${x}" y="${y + k * LINE}">${esc(n)}</tspan>`; }).join("")}</text>` +
    (fresh || job ? `<g class="badge"><rect x="${b.x + b.w / 2 - 8}" y="${b.y - 11}" width="${word.length * 6.6 + 11}" height="17" rx="5.5"/><text x="${b.x + b.w / 2 - 2.5}" y="${b.y + 1.5}">${word}</text></g>` : "") + "</g>";
}
/* where the first line of a name stands: under its tile, and in the Metro also over it or beside it */
const nameAt = (b, n) => (b.say === "over" ? [b.x, b.y - 8 - (n - 1) * LINE] : b.say === "right" ? [b.x + b.w / 2 + 8, b.y + b.h / 2 + 4 - (n - 1) * LINE / 2 + (n > 1 ? 0 : 14)] : [b.x, b.y + b.h + 15]);
function drawCard(id, b) {
  const g = GROUP[id], x = b.x - b.w / 2, many = id.startsWith("~") && AREA[g.area].many;
  const sheet = (m) => `<rect class="tile${m ? " behind" : ""}" x="${x + m}" y="${b.y + m}" width="${b.w}" height="${b.h}" rx="10"/>`;
  return `<g class="node box tint${g.color || id.startsWith("~") ? " own" : " none"}" style="${colorOf(g)}" data-group="${esc(id)}" tabindex="0" role="button" aria-label="${esc(g.name)}">` +
    `${many ? sheet(7) + sheet(3.5) : ""}${sheet(0)}<text x="${x + 13}" y="${b.y + 21}">${esc(g.name)}${many ? `<tspan class="many" dx="8">${esc(many)}</tspan>` : ""}</text></g>`;
}
function drawRow(id, r) {
  const s = service(id), middle = r.y + r.h / 2, left = r.x + 43;
  const words = r.role ? [["", -1.5, r.name], ["role", 12.5, r.role]] : [["alone", 4.5, r.name]];
  return `<g class="node row${D.mainPath.includes(id) ? " main" : ""}" data-svc="${esc(id)}" tabindex="0" role="button" aria-label="${esc(s.name)}"><rect class="pad" x="${r.x}" y="${r.y + 1}" width="${r.w}" height="${r.h - 2}" rx="8"/>` +
    `<rect class="tile${s.tile === "dark" ? " dark" : ""}" x="${r.x + 7}" y="${middle - 14}" width="28" height="28" rx="7.5"/>${image(id, r.x + 21, middle, 17)}` +
    words.map(([cls, down, text]) => `<text class="${cls}" x="${left}" y="${middle + down}">${esc(text)}</text>`).join("") + "</g>";
}
function drawLine(l, i) {
  const pts = l.pts, last = pts.length - 1, metro = l.flow !== undefined, n = l.rank === 0 ? 11 : metro ? 12 : 8;
  const wide = view === "board" && l.rank ? `;--w:${(1.2 + Math.min(4.5, Math.log2(l.apis.length) * 1.1)).toFixed(1)}` : "";
  const open = `<g class="link r${l.rank} ${l.style}${metro ? " track" : ""}" style="${metro ? `--c:var(--f${l.flow % 10})` : ""}${wide}" data-line="${i}">`;
  if (metro) {                         /* a flow's line runs into its stops, the arrow is on the way */
    const d = round(pts, 14), [x, y] = l.mid, k = pts.findIndex((p, j) => j && x >= Math.min(p[0], pts[j - 1][0]) - 1 && x <= Math.max(p[0], pts[j - 1][0]) + 1 && y >= Math.min(p[1], pts[j - 1][1]) - 1 && y <= Math.max(p[1], pts[j - 1][1]) + 1);
    const a = pts[Math.max(0, k - 1)], b = pts[Math.max(1, k)], q = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = [(b[0] - a[0]) / q, (b[1] - a[1]) / q], at = (m) => [x + u[0] * m, y + u[1] * m], s = l.both ? 9 : 0;
    return `${open}<path class="line" d="${d}"/><path class="head there" d="${head(at(6 + s), at(0), n)}"/>${l.both ? `<path class="head back" d="${head(at(-6 - s), at(0), n)}"/>` : ""}<path class="hit" d="${round(pts)}"/></g>`;
  }
  return `${open}<path class="line" d="${round(cut(pts, l.both, n))}"/><path class="head there" d="${head(pts[last], pts[last - 1], n)}"/>${l.both ? `<path class="head back" d="${head(pts[0], pts[1], n)}"/>` : ""}<path class="hit" d="${round(pts)}"/></g>`;
}
function draw() {
  const v = V(), out = [];
  const titled = new Set(Object.keys(v.groups).filter((g) => !g.startsWith("~")).map((g) => GROUP[g].area));
  for (const [id, [x, y, w, h]] of Object.entries(v.areas)) {
    const rect = (m) => `<rect class="zone${m ? " behind" : ""}" x="${x + m}" y="${y + m}" width="${w}" height="${h}" rx="13"/>`;
    out.push(`<g class="tint${titled.has(id) ? " light" : ""}" style="--c:var(--${AREA[id].color})">${AREA[id].many ? rect(7) + rect(3.5) : ""}${rect(0)}</g>`);
  }
  for (const [id, [x, y, w, h]] of Object.entries(v.groups)) if (!id.startsWith("~"))
    out.push(`<g class="tint ${GROUP[id].color ? "deep" : "none"}" style="${colorOf(GROUP[id])}"><rect class="zone inner" data-box="${esc(id)}" x="${x}" y="${y}" width="${w}" height="${h}" rx="9"/></g>`);
  if (view === "metro") D.flows.forEach((f, n) => {      /* each flow on a white edge, so that crossings read as bridges */
    const mine = v.lines.map((l, i) => [l, i]).filter(([l]) => l.flow === n);
    out.push(`<g class="bed">${mine.map(([l]) => `<path d="${round(l.pts, 14)}"/>`).join("")}</g>`, ...mine.map(([l, i]) => drawLine(l, i)));
  });
  else v.lines.map((l, i) => [l, i]).sort((p, q) => q[0].rank - p[0].rank).forEach(([l, i]) => out.push(drawLine(l, i)));
  for (const [id, b] of Object.entries(v.nodes)) out.push(view === "board" ? drawCard(id, b) : drawNode(id, b));
  for (const [id, r] of Object.entries(v.rows || {})) out.push(drawRow(id, r));
  for (const [id, [x, y]] of Object.entries(v.areas))
    out.push(`<text class="title tint${titled.has(id) ? " light" : ""}" style="--c:var(--${AREA[id].color})" data-area="${esc(id)}" x="${x + 11}" y="${y + 19}">${esc(AREA[id].name)}${AREA[id].many ? `<tspan class="many" dx="8">${esc(AREA[id].many)}</tspan>` : ""}</text>`);
  for (const [id, [x, y]] of Object.entries(v.groups)) if (!id.startsWith("~"))
    out.push(`<text class="title tint ${GROUP[id].color ? "deep" : "none"}" style="${colorOf(GROUP[id])}" data-group="${esc(id)}" x="${x + 8}" y="${y + 14.5}">${esc(GROUP[id].name)}</text>`);
  if (view === "metro") { const used = {}; D.flows.forEach((f, n) => out.push(startOf(f, n, used[f.steps[0].from] = (used[f.steps[0].from] ?? -1) + 1))); }
  world.innerHTML = out.join("") + '<g id="joints"></g><g id="steps"></g>';
  fitTitles();
  els = { node: {}, card: {}, line: [], start: {} };
  world.querySelectorAll(".node").forEach((e) => { e.dataset.svc ? els.node[e.dataset.svc] = e : els.card[e.dataset.group] = e; });
  world.querySelectorAll(".link").forEach((e) => { els.line[+e.dataset.line] = e; });
  world.querySelectorAll(".start").forEach((e) => { els.start[e.dataset.flow] = e; });
  hush();
}
/* titles grow when the map gets small, but never wider than their box */
function fitTitles() {
  world.querySelectorAll(".title").forEach((e) => {
    const area = e.dataset.area, r = area ? V().areas[area] : V().groups[e.dataset.group];
    const [name, more] = [e.firstChild.textContent, e.querySelector(".many")?.textContent];
    pen.font = `${area ? "750 14.5px" : "650 11.5px"} "Nunito Sans"`;
    let wide = pen.measureText(name).width, free = r[2] - (area ? 20 : 14);
    if (more) { pen.font = '11px "DM Mono"'; free -= pen.measureText(more).width + 8; }
    e.style.setProperty("--fit", Math.max(0.75, free / wide).toFixed(3));
  });
}
/* the number of a flow, where its line begins */
function startOf(f, n, k) {
  const l = V().lines[lineOf(f.steps[0], n)];
  if (!l) return "";
  const pts = l.a === f.steps[0].from ? l.pts : [...l.pts].reverse(), [a, b] = pts, q = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, m = Math.min(23 + k * 20, q - 8);
  return `<g class="start" style="--c:var(--f${n % 10})" data-flow="${esc(f.id)}" transform="translate(${a[0] + (b[0] - a[0]) / q * m} ${a[1] + (b[1] - a[1]) / q * m})"><circle r="9"/><text y="4">${n + 1}</text></g>`;
}

/* ------------------------------------------------------------ moving about */
function place() {
  world.setAttribute("transform", `translate(${box.x} ${box.y}) scale(${box.k})`);
  const z = (want, most) => Math.max(1, Math.min(most, want / box.k)).toFixed(3);
  world.style.setProperty("--name-zoom", z(0.76, 1.16));
  world.style.setProperty("--group-zoom", z(0.86, 1.25));
  world.style.setProperty("--area-zoom", z(0.95, 1.35));
  let grain = 16 * Math.max(0.01, box.k); while (grain < 12) grain *= 2; while (grain > 24) grain /= 2;      /* the paper keeps its grain at every zoom */
  Object.assign(stage.style, { backgroundSize: `${grain}px ${grain}px`, backgroundPosition: `${box.x}px ${box.y}px` });
  placeTags();
}
let foot = 0;                                            /* what the legend takes at the bottom, when it fits nowhere else */
function room() {
  const card = $("card").hidden ? 0 : small.matches ? 1 : 2;
  return { w: stage.clientWidth - (card === 2 ? $("card").offsetWidth + 24 : 0), h: stage.clientHeight - (card === 1 ? $("card").offsetHeight : foot) };
}
function whole(h) {
  const [w, t] = V().size, W = stage.clientWidth, H = stage.clientHeight - h, pad = 8;
  const k = Math.min(1.3, (W - pad * 2) / w, (H - pad * 2) / t);
  return { k, x: (W - w * k) / 2, y: (H - t * k) / 2 };
}
/* one explanation of the colours at a time: a flow has its own in its bar. In the Metro the legend is the list of flows, so it stays */
const wantsLegend = () => !flow && (shows("legend") || view === "metro");
const seeLegend = () => { $("legend").hidden = !wantsLegend() || !$("card").hidden && $("legend").className === "tr"; };
/* the legend goes to a corner where it covers nothing; without one it becomes a strip under the map */
function placeLegend() {
  const e = $("legend"), v = V();
  foot = 0; seeLegend();
  if (small.matches || !wantsLegend()) return;
  e.hidden = false;
  const at = whole(0), on = (x, y, w, h) => [x * at.k + at.x, y * at.k + at.y, (x + w) * at.k + at.x, (y + h) * at.k + at.y];
  const things = [...Object.values(v.areas).map((r) => on(...r)), ...Object.values(v.nodes).map((b) => on(b.x - b.w / 2, b.y, b.w, b.h + 30))];
  for (const l of v.lines) if (!waits(l)) for (let i = 1; i < l.pts.length; i++) { const [xs, ys] = [0, 1].map((k) => [l.pts[i - 1][k], l.pts[i][k]].sort((m, n) => m - n)); things.push(on(xs[0], ys[0], xs[1] - xs[0], ys[1] - ys[0])); }
  const free = ["tl", "bl", "tr"].some((corner) => {
    e.className = corner;
    const x = e.offsetLeft, y = e.offsetTop, w = x + e.offsetWidth, h = y + e.offsetHeight;
    return !things.some((r) => r[0] < w + 5 && r[2] > x - 5 && r[1] < h + 5 && r[3] > y - 5);
  });
  if (!free) { e.className = "strip"; foot = e.offsetHeight + 12; }
  seeLegend();
}
function fit(rect, most = 1.3, pad = 10) {
  if (!rect) return move(whole(foot));
  const { w: W, h: H } = room(), k = Math.min(most, (W - pad * 2) / rect[2], (H - pad * 2) / rect[3]);
  move({ k, x: (W - rect[2] * k) / 2 - rect[0] * k, y: (H - rect[3] * k) / 2 - rect[1] * k });
}
/* aim: where the map is going, or stands. parked: which drawing it was, and where, before a card moved it (no box: all of
 * it was on the screen). It goes back there when the card closes, unless the reader has moved the map since */
let moving = 0, aim = null, parked = null;
const atRest = () => { const a = aim || box, b = whole(foot); return Math.abs(a.k - b.k) < 0.002 && Math.abs(a.x - b.x) < 1 && Math.abs(a.y - b.y) < 1; };
const standing = () => (box.ready ? { view, box: atRest() ? null : aim || { ...box } } : null);
const byHand = () => { cancelAnimationFrame(moving); aim = parked = null; if (flow) flow.moved = true; };
function park() { if (!parked && !flow && $("card").hidden) parked = standing(); }
function comeBack() { const to = parked; parked = null; if (to?.view === view) to.box ? move(to.box) : fit(); }
function move(to) {
  cancelAnimationFrame(moving); aim = to;
  if (calm.matches || document.hidden || !box.ready) { box = { ...to, ready: true }; place(); return; }
  const from = { ...box }, t0 = performance.now();
  const tick = (t) => {
    const q = Math.max(0, Math.min(1, (t - t0) / 260)), e = 1 - (1 - q) ** 3;      /* a late frame carries a time from before t0 */
    box = { x: from.x + (to.x - from.x) * e, y: from.y + (to.y - from.y) * e, k: from.k + (to.k - from.k) * e, ready: true };
    place();
    if (q < 1) moving = requestAnimationFrame(tick);
  };
  moving = requestAnimationFrame(tick);
}
function zoomAt(x, y, f) {
  byHand();
  const k = Math.max(0.08, Math.min(4, box.k * f));
  box.x = x - (x - box.x) * k / box.k; box.y = y - (y - box.y) * k / box.k; box.k = k;
  place();
}
/* how big the map would be with all of these on the screen */
function spread(ids) {
  const bs = ids.map(spot).filter(Boolean), { w, h } = room();
  const far = (k, more) => Math.max(...bs.map((b) => b[k])) - Math.min(...bs.map((b) => b[k])) + more;
  return Math.min(w / far("x", 180), h / far("y", 170));
}
/* brings services into view when they are outside it or too small to read */
function reveal(ids, line, wish) {
  if (wish?.length && spread(wish) > 0.6) ids = wish;
  const bs = ids.map(spot).filter(Boolean), pts = V().lines[line]?.pts || [];
  if (!bs.length) return;
  const xs = [...bs.flatMap((b) => [b.x - b.w / 2, b.x + b.w / 2]), ...pts.map((p) => p[0])], ys = [...bs.map((b) => b.y), ...pts.map((p) => p[1])], more = view === "board" ? 24 : 62;
  const x0 = Math.min(...xs) - more, x1 = Math.max(...xs) + more, y0 = Math.min(...ys) - 34, y1 = Math.max(...ys, ...bs.map((b) => b.y + b.h)) + 58;
  const { w, h } = room(), at = (x, y) => [x * box.k + box.x, y * box.k + box.y], [a, b] = at(x0, y0), [c, d] = at(x1, y1);
  if (a >= 0 && b >= 0 && c <= w && d <= h && box.k > 0.6) return;
  const k = Math.min(Math.max(box.k, 0.9), 1.3, w / (x1 - x0), h / (y1 - y0)), [mw, mh] = V().size;
  /* in the middle, but at the edge of the map no more than a strip of nothing */
  const hold = (middle, screen, map) => (map <= screen ? (screen - map) / 2 : Math.min(30, Math.max(screen - map - 30, screen / 2 - middle)));
  move({ k, x: hold((x0 + x1) / 2 * k, w, mw * k), y: hold((y0 + y1) / 2 * k, h, mh * k) });
}

/* ------------------------------------------------------------ lighting */
/* nodes: ids of services, and "group:" + id for the cards of the Board */
function light(nodes, links) {
  world.classList.toggle("lit", !!nodes);
  if (nodes && view === "board") for (const id of [...nodes]) { const r = V().rows[id]; if (r) nodes.add("group:" + r.in); }
  for (const [id, e] of Object.entries(els.node)) { e.classList.toggle("lit", !!nodes?.has(id)); e.classList.remove("sel", "now", "tagged"); }
  for (const [id, e] of Object.entries(els.card)) { e.classList.toggle("lit", !!nodes?.has("group:" + id)); e.classList.remove("sel"); }
  els.line.forEach((e, i) => e.classList.toggle("lit", !!links?.has(i)));
  for (const e of Object.values(els.start)) e.classList.toggle("lit", flow ? e.dataset.flow === flow.f.id : !!nodes && [...links || []].some((i) => D.flows[V().lines[i].flow].id === e.dataset.flow));
}
/* The Board draws no arrow inside a card, and none for the quiet services. When one of those is asked for it gets a line
 * of its own: inside a card on a rail next to the rows. rail: 0, 1, 2 ... when there are several at once */
const styleOf = (apis) => (apis.some((x) => x.status === "live" || x.status === "partial") ? "on" : apis.some((x) => x.status !== "unknown") ? "dashed" : "dotted");
function joint(from, to, apis, { both = false, rail = 0, cls = "", pins = "" } = {}) {
  const a = V().rows[from], b = V().rows[to];
  if (!a || !b || a === b) return "";
  const ya = a.y + a.h / 2, yb = b.y + b.h / 2, shift = (rail % 4) * 5, inside = a.in === b.in;
  let start, end, bend;
  if (inside && a.x === b.x) { start = end = a.x + a.w - 34; bend = a.x + a.w - 7 - shift; }
  else {
    const right = b.x > a.x || !inside && b.x === a.x;
    start = right ? a.x + a.w - (inside ? 30 : 3) : a.x + (inside ? 5 : 3); end = right ? b.x + (inside ? 5 : 3) : b.x + b.w - (inside ? 30 : 3);
    bend = !inside ? (start + end) / 2 + shift : right ? b.x - 10 - shift : a.x - 10 - shift;
  }
  const pts = [[start, ya], [bend, ya], [bend, yb], [end, yb]];
  return `<g class="link r1 lit ${styleOf(apis)} ${cls}"><path class="line" d="${round(cut(pts, both, 8))}"/><path class="head" d="${head(pts[3], pts[2], 8)}"/>${both ? `<path class="head" d="${head(pts[0], pts[1], 8)}"/>` : ""}</g>` +
    (pins && `<g transform="translate(${bend} ${(ya + yb) / 2})">${pins}</g>`);
}
/* lines that wait until somebody points at one of their ends. The main path and what is new never do */
const kindOf = (l) => (l.rank === 3 ? "quiet" : l.style !== "on" ? "broken" : l.rank === 1 || lone ? "flows" : "others");
const waits = (l) => l.rank > 0 && l.style !== "new" && l.flow === undefined && !view.startsWith("flow:") && !shows(kindOf(l));
const hush = () => els.line.forEach((e, i) => e.classList.toggle("off", waits(V().lines[i])));
const inLine = (l, id) => (view === "board" ? l.apis.some((n) => D.apis[n].from === id || D.apis[n].to === id) : l.a === id || l.b === id);
function around(id) {
  const nodes = new Set([id]), links = new Set(), near = {}, all = apisIn(view), shown = new Set(), ends = {};
  V().lines.forEach((l, i) => {
    if (!inLine(l, id)) return;
    links.add(i);
    for (const n of l.apis) if (view === "board" || all[n].from === id || all[n].to === id) shown.add(n);
    if (view !== "board") for (const [s, p] of [[l.a, l.pts[0]], [l.b, l.pts[l.pts.length - 1]]]) (ends[s] ||= []).push(p[1]);
  });
  all.forEach((x, n) => {
    if (x.from !== id && x.to !== id || view !== "board" && !shown.has(n)) return;
    const out = x.from === id, other = out ? x.to : x.from, t = near[other] ||= { gets: [], sends: [], apis: [], lone: !shown.has(n) };
    nodes.add(other); t.apis.push(x); t[out ? "gets" : "sends"].push(x.carries || x.name);
  });
  return { nodes, links, near, ends };
}
function lightService(id, chosen) {
  const { nodes, links, near, ends } = around(id);
  light(nodes, links);
  if (chosen) els.node[id]?.classList.add("sel");
  if (view === "board") {
    const mine = V().rows[id], far = ([o]) => Math.abs(V().rows[o].y - mine.y);
    $("joints").innerHTML = Object.entries(near).filter(([o, t]) => t.lone && V().rows[o].in === mine.in).sort((p, q) => far(q) - far(p))
      .map(([o, t], rail) => (t.gets.length ? joint(id, o, t.apis, { both: t.sends.length > 0, rail }) : joint(o, id, t.apis, { rail }))).join("");
  }
  if (!chosen && !shows("words")) return;
  tagged = Object.entries(near).map(([at, t]) => {
    const many = t.gets.length + t.sends.length > 1 && (t.gets.length && t.sends.length || Math.max(t.gets.length, t.sends.length) > 2), b = spot(at), low = b.y + b.h + 4;
    const text = ["gets", "sends"].filter((verb) => t[verb].length).map((verb) => verb + " " + (many ? t[verb].length : t[verb].join(", "))).join(" and ");
    return { at, text, up: (ends[at] || []).some((y) => y > low) && !(ends[at] || []).some((y) => y < b.y) };
  });
  drawTags();
  if (view === "board") for (const t of tagged) els.node[t.at].classList.add("tagged");
}
function lightGroup(id) {
  const nodes = new Set(["group:" + id, ...GROUP_OF[id]]), links = new Set();
  V().lines.forEach((l, i) => { if (l.a !== id && l.b !== id) return; links.add(i); for (const n of l.apis) { nodes.add(D.apis[n].from); nodes.add(D.apis[n].to); } });
  light(nodes, links);
}
function lightLine(i, chosen) {
  const l = V().lines[i], all = apisIn(view), ids = new Set(view === "board" ? l.apis.flatMap((n) => [all[n].from, all[n].to]) : [l.a, l.b]);
  light(new Set(ids), new Set([i]));
  if (chosen || shows("words")) labelLine(i, phraseOf(l), [...ids]);
}
/* what a line carries, in a few words */
function phraseOf(l) {
  const all = apisIn(view), words = [...new Set(l.apis.map((n) => all[n].carries || all[n].name))];
  return words.slice(0, 2).join(", ") + (words.length > 2 ? ` +${words.length - 2}` : "");
}
const titleBoxes = () => [...world.querySelectorAll(".title")].map((e) => e.getBBox()).filter((b) => b.width).map((b) => [b.x, b.y, b.x + b.width, b.y + b.height]);
/* the lines that are lit, as thin boxes */
const litLines = () => V().lines.flatMap((l, i) => (els.line[i].classList.contains("lit") ? l.pts.slice(1).map(([x, y], n) => [Math.min(x, l.pts[n][0]) - 2, Math.min(y, l.pts[n][1]) - 2, Math.max(x, l.pts[n][0]) + 2, Math.max(y, l.pts[n][1]) + 2]) : []));
/* makes a label as wide as its text, also when that takes two lines */
function hug(e) {
  const text = document.createRange(); text.selectNodeContents(e);
  e.style.width = Math.ceil(Math.max(...[...text.getClientRects()].map((r) => r.width))) + 11 + "px";
}
/* A label next to a line. It never covers one of these services or numbers: with no room, there is no label. It keeps off titles when it can */
function labelLine(i, text, ids, pins = []) {
  if (!text) return;
  const path = els.line[i].querySelector(".hit"), length = path.getTotalLength();
  tagged = [{ text, ids, pins, mid: V().lines[i].mid, along: [0.35, 0.65, 0.2, 0.8, 0.1, 0.9].map((q) => { const p = path.getPointAtLength(length * q); return [p.x, p.y]; }), titles: titleBoxes() }];
  drawTags();
}
function placeSaying(e, t, at) {
  const w = e.offsetWidth, h = e.offsetHeight, put = (x, y) => [x, y, x + w, y + h], off = (more) => 5 + more * box.k, onScreen = ([a, b, c, d]) => [...at(a, b), ...at(c, d)];
  const taken = [...t.pins.map(([x, y]) => [x - 10, y - 10, x + 10, y + 10]), ...t.ids.flatMap(covers).map(([a, b, c, d]) => [a - 2, b - 2, c + 2, d + 2])].map(onScreen);
  const beside = ([x, y], m) => [put(x - w / 2, y - m - h), put(x + m, y - h / 2), put(x - w - m, y - h / 2), put(x - w / 2, y + m), put(x + m, y - m - h), put(x + m, y + m), put(x - w - m, y - m - h), put(x - w - m, y + m)];
  const places = [...beside(at(...t.mid), off(t.pins.length ? 10 : 0)), ...t.along.flatMap((p) => beside(at(...p), off(0))), ...beside(at(...t.mid), off(28))];
  let [best, covered] = freest(places, [...taken, ...t.titles.map(onScreen)]);
  if (covered >= 1) [best, covered] = freest(places, taken);
  e.style.left = best[0] + "px"; e.style.top = best[1] + "px"; e.style.visibility = covered < 1 ? "" : "hidden";
}
function drawTags() {
  $("tags").innerHTML = tagged.map((t) => `<span class="${t.along ? "saying" : view === "board" ? "in-row" : ""}">${esc(t.text)}</span>`).join("");
  if (tagged.length && !tagged[0].along && view !== "board") { [...$("tags").children].forEach(hug); tagged.avoid = [...titleBoxes().map((b) => [...b, 3]), ...litLines().map((b) => [...b, 1])]; }
  placeTags();
}
function placeTags() {
  if (!tagged.length) return;
  const spans = [...$("tags").children], at = (x, y) => [x * box.k + box.x, y * box.k + box.y];
  if (tagged[0].along) return placeSaying(spans[0], tagged[0], at);
  if (view === "board") return spans.forEach((e, i) => {
    const r = V().rows[tagged[i].at], [x, y] = at(r.x + 41, r.y + r.h / 2 + 2.5);
    e.style.left = x + "px"; e.style.top = y + "px"; e.style.scale = box.k;
  });
  /* under the name or over the tile; where that covers something, the next free place. A service or a label is worst to cover, then a title, then a line */
  const z = Math.max(0.82, Math.min(1.1, box.k)), taken = [...world.querySelectorAll(".node.lit")].flatMap((n) => covers(n.dataset.svc).map(([a, b, c, d]) => [...at(a, b), ...at(c, d), 10]));
  for (const [a, b, c, d, bad] of tagged.avoid || []) taken.push([...at(a, b), ...at(c, d), bad]);
  spans.forEach((e, i) => {
    const t = tagged[i], b = spot(t.at); if (!b) return;
    const w = e.offsetWidth * z, h = e.offsetHeight * z, names = b.say && b.say !== "under" ? 0 : namesOf(t.at).length * LINE;
    const [x, over] = at(b.x, b.y - 5 - (b.say === "over" ? namesOf(t.at).length * LINE : 0)), [, under] = at(b.x, b.y + b.h + 7 + names), [right, mid] = at(b.x + b.w / 2 + 7, b.y + b.h / 2), [left] = at(b.x - b.w / 2 - 7, 0);
    const put = (l, u) => [l, u, l + w, u + h], centre = x - w / 2, sides = [put(centre, under), put(centre, over - h)];
    if (t.up) sides.reverse();
    const lower = [1, 2].flatMap((n) => [put(centre, under + n * (h + 1)), put(centre, over - h - n * (h + 1))]);
    const [spot_] = freest([...sides, put(right, mid - h / 2), put(left - w, mid - h / 2), put(x - 14, under), put(x - w + 14, under), put(x - 14, over - h), put(x - w + 14, over - h), ...lower], taken);
    taken.push([...spot_, 10]);
    e.style.left = spot_[0] + "px"; e.style.top = spot_[1] + "px"; e.style.scale = z;
  });
}
/* the tile, the name and the badge of a service, as boxes [left, top, right, bottom] on the drawing */
const pen = document.createElement("canvas").getContext("2d");
function covers(id) {
  const b = spot(id); if (!b) return [];
  const half = b.w / 2, tile = [b.x - half, b.y, b.x + half, b.y + b.h];
  if (b.row) return [[b.row.x, b.y, b.row.x + b.w, b.y + b.h]];
  pen.font = '700 12.5px "Nunito Sans"';
  const names = namesOf(id), grow = parseFloat(world.style.getPropertyValue("--name-zoom")) || 1, wide = Math.max(...names.map((n) => pen.measureText(n).width)) * grow;
  const [x, y] = nameAt(b, names.length), left = b.say === "right" ? x : x - wide / 2;
  const badge = els.node[id]?.querySelector(".badge rect")?.getBBox();
  return [tile, [left - 1, y - 11 * grow, left + wide + 1, y + (names.length - 1) * LINE + 4], ...(badge ? [[badge.x, badge.y, badge.x + badge.width, badge.y + badge.height]] : [])];
}
/* back to what is chosen: a step, a service, a line, or nothing */
function relight() {
  tagged = []; $("tags").textContent = ""; $("joints").textContent = "";
  world.querySelectorAll(".link.now, .only-there, .only-back, .asked").forEach((e) => e.classList.remove("now", "only-there", "only-back", "asked"));
  document.body.classList.toggle("aside", !!(flow && sel));
  if (sel?.kind === "svc") return lightService(sel.id, true);
  if (sel?.kind === "line") return lightLine(sel.i, true);
  if (sel?.kind === "group") { lightGroup(sel.id); els.card[sel.id].classList.add("sel"); return; }
  if (sel?.kind === "set") {
    if (sel.group) world.querySelectorAll(".inner, .title").forEach((e) => { if ((e.dataset.box || e.dataset.group) === sel.group) e.classList.add("asked"); });
    return light(new Set(sel.nodes), sel.links);
  }
  if (flow) return lightFlow();
  light(null);
}

/* ------------------------------------------------------------ flows */
const carriesStep = (x, s) => x.name === s.api && [x.from, x.to].join() === [s.from, s.to].join();
/* the line of a step; n: the flow, for the Metro, where each flow has its own line */
const lineOf = (s, n = flow?.f.n) => V().lines.findIndex((l) => (l.flow === undefined || l.flow === n) && l.apis.some((i) => carriesStep(apisIn(view)[i], s)));
const apiOf = (s) => apisIn(view).find((x) => carriesStep(x, s));
function openFlow(id, where, step = 0) {
  const f = flowById[id];
  const own = where ? where === "own" : f.kind === "proposal" ? false : settings.flows === "own";
  const from = flow ? flow.from : parked || standing();
  stop(); sel = null; hideCard(); parked = null;
  flow = { f, step, own, from, details: flow?.details || false };
  document.body.classList.add("playing");
  $("player").hidden = false;
  drawPlayer();
  setView(own ? "flow:" + id : f.kind === "proposal" ? "proposal:" + id : base());
  placeLegend(); fit();
  if (box.k < 0.62) reveal([...new Set(f.steps.flatMap((s) => [s.from, s.to]))]);
  if (step) goStep(step);
}
function lightFlow() {
  const { f, step } = flow, nodes = new Set(), links = new Set(), at = {}, now = f.steps[step - 1];
  f.steps.forEach((s, i) => { const n = lineOf(s); nodes.add(s.from); nodes.add(s.to); if (n >= 0) links.add(n); (at[n < 0 ? s.from + ">" + s.to : n] ||= []).push(i); });
  (f.services || []).forEach((s) => nodes.add(s.id));
  light(nodes, links);
  const pin = (i, x, y) => `<g class="step${i === step - 1 ? " now" : ""}" data-step="${i + 1}" transform="translate(${x} ${y})"><circle r="9"/><text y="3.8">${i + 1}</text></g>`;
  let pins = "", inner = "", rails = 0;
  for (const [n, list] of Object.entries(at)) {          /* only the ways that this flow goes */
    const l = V().lines[n];
    if (!l) {
      const s = f.steps[list[0]];
      inner += joint(s.from, s.to, list.map((i) => apiOf(f.steps[i])), { rail: rails++, cls: list.includes(step - 1) ? "now" : "", pins: list.map((i, k) => pin(i, (k - (list.length - 1) / 2) * 19, 0)).join("") });
      continue;
    }
    const there = list.some((i) => goes(f.steps[i], l) > 0);
    els.line[n].classList.toggle("only-there", there && list.every((i) => goes(f.steps[i], l) > 0));
    els.line[n].classList.toggle("only-back", !there);
    pins += list.map((i, k) => pin(i, l.mid[0] + (k - (list.length - 1) / 2) * 19, l.mid[1])).join("");
  }
  $("joints").innerHTML = inner; $("steps").innerHTML = pins;
  if (now) { els.line[lineOf(now)]?.classList.add("now"); for (const s of [now.from, now.to]) els.node[s]?.classList.add("now"); }
}
const goes = (s, l) => ((view === "board" ? V().rows[s.from].in : s.from) === l.a ? 1 : -1);
const plain = (s) => (s.title || "").replace(/^\d+[.)]\s*/, "");
const nameOf = (id) => (flow?.f.services || []).find((s) => s.id === id)?.name || D.services[id]?.name || id;
/* draws the inside of something again. The focus stays on the same control; says false when that one is gone */
function redraw(root, html) {
  const had = root.contains(document.activeElement) && document.activeElement !== root && JSON.stringify(document.activeElement.dataset);
  root.innerHTML = html;
  const same = had && [...root.querySelectorAll("button, input")].find((b) => !b.disabled && JSON.stringify(b.dataset) === had);
  same && same.focus({ preventScroll: true });
  return !had || !!same;
}
const count = (n, word) => (n ? `${n} ${word}${n > 1 ? "s" : ""}` : "");
function drawPlayer() {
  const { f, step, own } = flow, now = f.steps[step - 1], last = step === f.steps.length, idea = f.kind === "proposal", x = now && apiOf(now);
  const control = (name, key, pic, data, off = false, cls = "") => `<button ${data} class="${cls}" aria-label="${name}" title="${name} (${key})"${off ? " disabled" : ""}>${icon(pic)}</button>`;
  const [title, text] = now ? [`${step}. ${plain(now) || nameOf(now.from) + " → " + nameOf(now.to)}`, now.text] : [f.title, f.question || f.text];
  /* what the colours of this flow mean: only what is on the screen */
  const today = new Set(f.steps.map(apiOf).filter((a) => a && D.apis.includes(a)).map((a) => styleOf([a]))), paint = !own && !idea && base() === "metro" ? `f${f.n % 10}` : "way";
  const line = (color, dash, words) => `<span><svg viewBox="0 0 22 8" aria-hidden="true"><path d="M1 4h20" stroke="var(--${color})" stroke-width="2.4" stroke-dasharray="${dash || "none"}"/></svg>${words}</span>`;
  const news = [count(f.services?.length, "new service"), count(f.apis?.length, "new API"), count(f.changes?.length, "new job")].filter(Boolean).join(" · ");
  const key = [idea && line("fresh", "5 3", !step && shows("news") && news || "new"), idea && today.has("on") && line("way", "", "there today"), today.has("dashed") && line(paint, "5 3", "not in production"), today.has("dotted") && line(paint, "1.5 3.5", "not confirmed")].filter(Boolean);
  const actions = [`<span class="either">${[["map", "On the map"], ["own", "On its own"]].map(([to, word]) => `<button data-where="${to}" aria-pressed="${own === (to === "own")}">${word}</button>`).join("")}</span>`,
    `<button class="btn" data-details aria-pressed="${flow.details}" title="The API of the step: what travels, an example, the code">Details</button>`, '<button class="btn" data-about>All steps</button>', `<button class="btn bare" data-end title="Close (Esc)" aria-label="Close">${icon("x")}</button>`];
  const html = `<div class="controls">${control("Previous step", "←", "left", 'data-go="-1"', !step)}${control(flow.timer ? "Pause" : "Play", "space", flow.timer ? "pause" : "play", "data-play", false, "play")}${control("Next step", "→", "right", 'data-go="1"', last)}</div>` +
    `<div class="said"><b>${esc(title)}</b>${x && shows("ends") ? `<small>${esc(nameOf(now.from))} → ${esc(nameOf(now.to))}<code>${esc(x.name)}</code><i class="chip">${esc(x.kind)}</i></small>` : ""}${text ? `<span>${esc(text)}</span>` : ""}</div>` +
    `<div class="actions">${key.length ? `<div class="key hint">${key.join("")}</div>` : ""}<div class="does">${actions.join("")}</div></div>` +
    `<ol${shows("titles") ? "" : ' class="untitled"'}>${f.steps.map((s, i) => { const n = i + 1, is = n === step ? "now" : n < step ? "done" : "", name = `${n}. ${esc(plain(s) || nameOf(s.to))}`; return `<li class="${is}"><button data-step="${n}" aria-label="Step ${n}"${shows("titles") ? "" : ` title="${name}"`}${is === "now" ? ' aria-current="step"' : ""}><span>${name}</span></button></li>`; }).join("")}</ol>`;
  if (!redraw($("player"), html)) focusPlayer();
}
function goStep(n) {
  if (!flow) return;
  flow.step = Math.max(0, Math.min(flow.f.steps.length, n)); sel = null;
  const s = flow.f.steps[flow.step - 1];
  drawPlayer();
  if (s && flow.details) showStep(s); else hideCard();
  relight(); remember(); sendParcel(s);
  if (s) reveal([s.from, s.to], lineOf(s));
}
function showStep(s) {
  const n = flow.step, x = apiOf(s);
  showCard(() => top_("", plain(s) || x.name, `step ${n}`) + apiCard(x, null, "all"));
}
/* the first of these places that covers nothing, or else the one that covers least. Says how much that is. A fifth number says how bad it is to cover something */
function freest(places, taken) {
  let best = places[0], least = Infinity;
  for (const p of places) {
    let sum = 0;
    for (const t of taken) sum += Math.max(0, Math.min(p[2], t[2]) - Math.max(p[0], t[0])) * Math.max(0, Math.min(p[3], t[3]) - Math.max(p[1], t[1])) * (t[4] || 1);
    if (sum < least - 0.5) [best, least] = [p, sum];
    if (sum < 0.5) break;
  }
  return [best, least];
}
/* a dot that travels along the line of the step, with the name of what it carries */
let running = 0;
const svgGroup = (cls, html) => { const g = document.createElementNS("http://www.w3.org/2000/svg", "g"); g.setAttribute("class", cls); g.innerHTML = html; world.append(g); return g; };
function sendParcel(s) {
  cancelAnimationFrame(running);
  world.querySelectorAll(".parcel").forEach((e) => e.remove());
  const i = s ? lineOf(s) : -1; if (i < 0) return;
  const l = V().lines[i], path = els.line[i].querySelector(".hit"), length = path.getTotalLength(), back = goes(s, l) < 0, { steps } = flow.f;
  if (shows("words")) labelLine(i, apiOf(s)?.carries, [...new Set(steps.flatMap((x) => [x.from, x.to]))], steps.map((x) => V().lines[lineOf(x)]?.mid).filter(Boolean));
  if (!shows("dot")) return;
  const parcel = svgGroup("parcel", '<circle r="10"/><circle r="5.5"/>');
  const at = (q) => { const p = path.getPointAtLength(length * (back ? 1 - q : q)); parcel.setAttribute("transform", `translate(${p.x} ${p.y})`); };
  if (calm.matches) return at(0.72);
  const began = performance.now(), way = Math.min(1900, 650 + length * 1.1);
  const tick = (now) => {
    const q = (now - began) % (way + 450) / way;           /* it rests a moment before it goes again */
    parcel.style.opacity = +(q <= 1); at(Math.min(1, q)); running = requestAnimationFrame(tick);
  };
  running = requestAnimationFrame(tick);
}
function play() {
  if (flow.timer) return stop();
  if (flow.step >= flow.f.steps.length) flow.step = 0;
  const next = () => {
    if (flow.step >= flow.f.steps.length) return stop();
    goStep(flow.step + 1);
    flow.timer = setTimeout(next, Math.max(2600, 1400 + 38 * (flow.f.steps[flow.step - 1].text || "").length)); drawPlayer();     /* time to read it */
  };
  next();
}
function stop() { if (flow?.timer) { clearTimeout(flow.timer); flow.timer = 0; drawPlayer(); } }
function closeFlow() {
  const { from, moved } = flow, stay = moved && view === base();      /* the reader moved this very drawing: leave it there */
  stop(); flow = null; sendParcel(); $("player").hidden = true; document.body.classList.remove("playing"); $("steps").textContent = "";
  sel = null; hideCard(); box.ready = stay; setView(base());
  if (stay) placeLegend();
  else if (from?.view === view && from.box) { box.ready = false; move(from.box); }        /* to where the reader was before the flow */
}

/* ------------------------------------------------------------ cards */
function proofLink(p) {
  const m = /^([\w.-]+)\/(.+?):(\d+)(?:-(\d+))?@([0-9a-f]+)$/.exec(p), base = m && D.repos[m[1]];
  const text = m ? `${m[1]}/${m[2]}:${m[3]}` : p;
  if (!base || !/^https?:\/\//.test(base)) return esc(text);
  const root = base.replace(/\/$/, ""), lab = /gitlab/.test(root);
  return `<a href="${esc(`${root}${lab ? "/-" : ""}/blob/${m[5]}/${m[2]}#L${m[3]}${m[4] ? (lab ? "-" : "-L") + m[4] : ""}`)}" target="_blank" rel="noopener">${esc(text)}</a>`;
}
const proofs = (list) => (list?.length ? `<details><summary>Where the code says so (${list.length})</summary><div class="proof">${list.map(proofLink).join("<br>")}</div></details>` : "");
function sample(messages, open) {
  if (!messages) return "";
  const one = ({ title, line, body = "" }) => (title ? `<div class="hint">${esc(title)}</div>` : "") + "<pre>" + (line ? `<b>${esc(line)}</b>` : "") + esc(typeof body === "string" ? body : JSON.stringify(body, null, 2)) + "</pre>";
  return `<details${open || shows("examples") ? " open" : ""}><summary>What it looks like (made-up values)</summary>${messages.map(one).join("")}</details>`;
}
/* One API: a line that says who, what and how, and the rest under it. me: the service whose card this is.
 * open: true, or "all" for its example too. ends: false when the card itself says between whom */
function apiCard(x, me, open, ends = true) {
  const go = (id) => `<button data-svc="${esc(id)}">${esc(service(id)?.name || id)}</button>`;
  const who = me ? (x.from === me ? "to " + go(x.to) : "from " + go(x.from)) : ends ? `${go(x.from)} → ${go(x.to)}` : "";
  const state = !D.apis.includes(x) ? '<i class="chip new">new</i>' : x.status === "live" ? "" : `<i class="chip ${x.status}">${esc(STATUS[x.status])}</i>`;
  const more = [x.text && `<p>${esc(x.text)}</p>`, x.note && `<p class="hint">${esc(x.note)}</p>`, x.pulled && `<p class="hint">${esc(service(x.to)?.name || x.to)} comes and takes it.</p>`].filter(Boolean).join("");
  return `<details class="api"${open || shows("apis") ? " open" : ""}><summary>${icon("right")}${who ? `<span class="ends">${who}</span>` : ""}<span class="what">${x.carries ? esc(x.carries) : `<code>${esc(x.name)}</code>`}</span><span class="chips">${state}<i class="chip">${esc(x.kind)}</i></span></summary>` +
    `<div class="name">${esc(x.name)}</div>${more}${sample(x.example, open === "all")}${proofs(x.proof)}</details>`;
}
const pic = (s) => `<img alt="" class="face${s.tile === "dark" ? " dark" : ""}" src="${D.icons[s._icon]}">`;
const face = (s) => `<span class="face">${s ? `<img alt="" src="${D.icons[s._icon]}">` : ""}</span>`;
const link = (u, t) => (/^https?:\/\//.test(u) ? `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t || u.replace(/^https?:\/\/(www\.)?/, ""))}</a>` : esc(t || u));
/* html: a function that makes the card, so that it can be made again when the settings change */
let written = null;
function showCard(html) {
  park();
  written = html; $("card").innerHTML = html(); $("card").hidden = false; $("card").scrollTop = 0; seeLegend();
  for (const d of $("card").querySelectorAll(".api")) d.was = d.open;
}
/* the keyboard goes where the reader is: into the card that opened, and back to the service when it closes */
let before = null;
function focusCard() {
  const c = $("card"); if (c.hidden) return;
  if (!c.contains(document.activeElement)) before = document.activeElement;
  c.focus({ preventScroll: true });
}
const focusPlayer = () => $("player").querySelector("[data-play]")?.focus({ preventScroll: true });
function hideCard() { $("card").hidden = true; seeLegend(); }
const top_ = (img, title, sub, html) => `<div class="top">${img}<div><h2>${html || esc(title)}</h2>${sub ? `<small>${esc(sub)}</small>` : ""}</div><button class="x" data-close title="Close (Esc)" aria-label="Close">${icon("x")}</button></div>`;

/* a part of a card with a title: open, or only its title until somebody clicks it */
const part = (title, open, inside) => (open ? `<h3>${title}</h3>${inside}` : `<details class="fold"><summary>${icon("right")}${title}</summary>${inside}</details>`);
function serviceCard(id, first = "") {
  const s = service(id), all = apisIn(view), g = GROUP[s.group], p = proposalOf(view);
  const gets = all.filter((x) => x.to === id), sends = all.filter((x) => x.from === id), one = gets.length + sends.length === 1;
  const job = p?.changes?.find((c) => c.service === id), fresh = !D.services[id];
  const inFlows = [...D.flows, ...D.proposals].filter((f) => f.steps.some((t) => t.from === id || t.to === id));
  const facts = [["Repo", s.repo && link(D.repos[s.repo] || s.repo, s.repo)], ["Owner", s.owners && esc(s.owners.join(", "))], ["People", s.people && esc(s.people.join(", "))],
    ["Runs", s.runs && esc(typeof s.runs === "string" ? s.runs : Object.values(s.runs).join(", "))], ["Also", s.aliases && esc(s.aliases.join(", "))],
    ["Links", s.links && s.links.map((l) => link(l.url, l.label)).join("<br>")], ["Code", s.proof?.length && s.proof.map(proofLink).join("<br>")]].filter((f) => f[1]);
  const list = (key, title, apis) => (apis.length ? `<h3 data-part="${key}">${title} <span>${apis.length}</span></h3>${apis.map((x) => apiCard(x, id, one)).join("")}` : "");
  const jump = gets.length && sends.length && gets.length + sends.length > 6 ? `<div class="many-btns"><button class="btn" data-jump="sends">Sends ${sends.length}</button><button class="btn" data-jump="gets">Gets ${gets.length}</button></div>` : "";
  return top_(pic(s), s.name, [AREA[s.area].name, g?.name, s.role].filter(Boolean).join(" · "), fresh ? `${esc(s.name)} <i class="chip new">new</i>` : "") + first +
    (s.text ? `<p>${esc(s.text)}</p>` : "") + (job ? `<p><i class="chip new">new job</i> ${esc(job.job)}</p>` : "") +
    (fresh ? "" : `<button class="btn bare ask" data-ask="${esc(id)}">${askLabel()}</button>`) + jump + list("sends", "Sends", sends) + list("gets", "Gets", gets) +
    (inFlows.length ? part(`In these flows <span>${inFlows.length}</span>`, shows("inflows"), `<div class="many-btns">${inFlows.map((f) => `<button class="btn" data-flow="${esc(f.id)}">${esc(f.title)}</button>`).join("")}</div>`) : "") +
    (facts.length ? part("Facts", shows("facts"), `<dl>${facts.map(([k, v]) => `<dt>${k}</dt><dd>${v}</dd>`).join("")}</dl>`) : "");
}
function lineCard(i, near = []) {
  const l = V().lines[i], all = apisIn(view), board = view === "board", name = (id) => (board ? GROUP[id].name : service(id).name), mark = l.both ? "↔" : "→";
  const go = (id) => `<button class="linkish" data-${board ? "group" : "svc"}="${esc(id)}">${esc(name(id))}</button>`;
  return top_("", "", count(l.apis.length, "API"), `${go(l.a)} ${mark} ${go(l.b)}`) +
    (near.length > 1 ? `<h3>${near.length} lines share this stretch</h3><div class="many-btns">${near.map((n) => { const m = V().lines[n]; return `<button class="btn" aria-pressed="${n === i}" data-pick="${n}">${esc(name(m.a))} ${m.both ? "↔" : "→"} ${esc(name(m.b))}</button>`; }).join("")}</div>` : "") +
    l.apis.map((n) => apiCard(all[n], null, l.apis.length === 1 && "all", l.both || board)).join("");
}
/* what this map is, where to begin, and how to read it */
function aboutCard() {
  const num = Object.keys(D.services).length, odd = (list) => D.apis.filter((x) => list.includes(x.status)).length, off = odd(["dev", "off", "planned"]), unsure = odd(["unknown"]);
  const row = (data, title, small) => `<button class="pick" ${data}><span><b>${esc(title)}</b>${small ? `<small>${esc(small)}</small>` : ""}</span></button>`;
  const lists = [["Flows", D.flows, "question"], ["Proposals", D.proposals, "question"], ["Missions", D.missions, "note"]];
  return top_("", D.title, [count(num, "service"), count(D.apis.length, "API"), count(D.flows.length, "flow")].filter(Boolean).join(" · ")) + (D.text ? `<p>${esc(D.text)}</p>` : "") +
    (D.mainPath.length ? `<h3>The main path</h3><p class="way">${D.mainPath.map((id) => `<button class="linkish" data-svc="${esc(id)}">${esc(D.services[id].name)}</button>`).join(" → ")}</p>` : "") +
    lists.filter(([, list]) => list.length).map(([name, list, say]) => `<h3>${name}</h3><div>${list.map((f) => row(`data-open="${name}" data-id="${esc(f.id)}"`, f.title, f[say])).join("")}</div>`).join("") +
    `<h3>Parts of the map</h3><div>${D.areas.map((a) => row(`data-area="${esc(a.id)}"`, a.name, [count(Object.values(D.services).filter((s) => s.area === a.id).length, "service"), a.text].filter(Boolean).join(". "))).join("")}</div>` +
    (off || unsure ? `<h3>Worth a look</h3><div>${off ? row('data-status="dashed"', "Not in production", count(off, "API")) : ""}${unsure ? row('data-status="dotted"', "Not confirmed", count(unsure, "API")) : ""}</div>` : "") +
    (small.matches || !shows("legend") ? `<h3>What the lines mean</h3><div class="key">${legendHtml(true)}</div>` : "") + `<p class="hint">Built on ${esc(D.date)} with stack-atlas.</p>`;
}
function pickList(ids) { return ids.map((i) => { const s = D.services[i]; return `<button class="pick" data-svc="${esc(i)}">${face(s)}<span><b>${esc(s.name)}</b>${s.role ? `<small>${esc(s.role)}</small>` : ""}</span></button>`; }).join(""); }
function setCard(title, sub, text, ids, extra = "") {
  showCard(() => top_("", title, sub) + (text ? `<p>${esc(text)}</p>` : "") + extra + `<h3>Services <span>${ids.length}</span></h3><div>` + pickList(ids) + "</div>");
}

/* ------------------------------------------------------------ the link for Claude
 * The page is for people. An agent reads the small files in read/, so it gets their address. That works only while the
 * page still stands next to them: a little picture in read/ tells. Without them the facts themselves are copied. */
let folder = D.home && D.home.replace(/\/*$/, "/");
if (!folder && /^(file|https?):$/.test(location.protocol)) {
  const probe = new Image(), here = decodeURIComponent(location.href.replace(/[?#].*$/, "").replace(/[^/]*$/, "").replace(/^file:\/\//, ""));
  probe.onload = () => { folder = here; document.querySelectorAll("[data-ask]").forEach((b) => { b.innerHTML = askLabel(); }); };
  probe.src = "read/here.svg";
}
const askLabel = () => icon("link") + `<span>${folder ? "Link" : "Facts"} for Claude</span>`;
const name_ = (id) => D.services[id].name;
const oneLine = (x) => `- ${name_(x.from)} -> ${name_(x.to)}: ${x.name} [${x.kind}${x.status === "live" ? "" : ", " + STATUS[x.status]}]`;
const allOf = (x) => [oneLine(x), x.text, x.note, x.pulled && `${name_(x.to)} comes and takes it.`, x.proof?.length && "Code: " + x.proof.join(", ")].filter(Boolean).join(" ");
function askText(id) {
  const s = D.services[id], read = folder + "read/", mine = s && D.apis.filter((x) => x.from === id || x.to === id);
  if (s && folder) return `About ${s.name} (${D.title}): open ${read}services/${id}.md for its job, its ${mine.length} APIs and the lines of code that show them. Every other service has a file next to it; the list is ${read}index.md.`;
  if (folder) return `${D.title} has an atlas: ${Object.keys(D.services).length} services and what they send each other. Start at ${read}index.md and open only what you need: ${read}services/<id>.md for a service, ${read}flows/<id>.md for a flow. Each fact names the code it comes from; look there before you build on it.`;
  if (s) return [`About ${s.name} (${D.title}, ${D.date})`, s.text, s.repo && `Repo: ${s.repo}`, "", ...mine.map(allOf)].filter((x) => x !== undefined).join("\n");
  return [`${D.title}, ${D.date}. Services:`, ...Object.values(D.services).map((x) => `- ${x.name}${x.repo ? ` (${x.repo})` : ""}: ${x.role || x.text || ""}`), "", "What they send each other:", ...D.apis.map(oneLine)].join("\n");
}
/* Some frames refuse the clipboard. Then the copy event of the page carries the text. */
function copyByEvent(text) {
  const give = (e) => { e.preventDefault(); e.clipboardData.setData("text/plain", text); };
  document.addEventListener("copy", give);
  getSelection().selectAllChildren(document.body); /* Safari copies only when something is selected */
  const went = document.execCommand("copy");
  getSelection().removeAllRanges();
  document.removeEventListener("copy", give);
  return went;
}
async function copy(button, text) {
  const went = await Promise.resolve(navigator.clipboard?.writeText(text).then(() => true)).catch(() => false) || copyByEvent(text), word = button.querySelector("span");
  word.dataset.label ||= word.textContent;
  word.textContent = went ? "Copied" : "Could not copy";
  clearTimeout(button.back);
  button.back = setTimeout(() => { word.textContent = word.dataset.label; }, 2000);
}

/* ------------------------------------------------------------ choosing */
function setView(v) {
  const same = v === view && box.ready;
  view = v;
  document.body.dataset.view = v.split(":")[0];
  if (!same) { draw(); legend(); placeLegend(); fit(); }
  crumb(); relight(); remember();
}
function setStyle(s) { if (s === style && (flow || view === base())) return; const id = sel?.kind === "svc" && sel.id; style = s; if (!flow) { sel = null; hideCard(); parked = null; setView(base()); if (id) pickService(id); } else if (!flow.own && flow.f.kind === "flow") openFlow(flow.f.id, "map", flow.step); }
function pickService(id) {
  if (!service(id)) return;
  let away = false;
  if (!spot(id)) { if (flow) closeFlow(); if (!spot(id)) { away = view === "metro"; park(); setView("map"); } }
  sel = { kind: "svc", id };
  showCard(() => serviceCard(id, away ? '<p class="hint">No flow stops here, so the Metro leaves it out. You are looking at the main path.</p>' : ""));
  relight(); sendParcel();
  reveal([id], -1, [...around(id).nodes]); remember();
}
const endsOf = (i) => { const m = V().lines[i]; return view === "board" ? [...new Set(m.apis.flatMap((n) => [D.apis[n].from, D.apis[n].to]))] : [m.a, m.b]; };
function pickLine(i, near) { sel = { kind: "line", i }; showCard(() => lineCard(i, near)); relight(); sendParcel(); reveal(endsOf(i), i); remember(); }
function pickApi(n) {
  if (flow) closeFlow();
  setView(base()); park();
  const has = () => V().lines.findIndex((l) => l.apis.includes(n));
  if (has() < 0 || view === "board") setView("map");
  pickLine(has());
}
function pickSet(id, title, sub, text, ids, apis, extra) {
  const nodes = new Set(ids), links = new Set();
  V().lines.forEach((l, i) => {
    if (apis ? !l.apis.some((n) => apis.has(n)) : view === "board" ? !l.apis.some((n) => nodes.has(D.apis[n].from) && nodes.has(D.apis[n].to)) : !(nodes.has(l.a) && nodes.has(l.b))) return;
    links.add(i); if (apis) for (const n of l.apis) if (apis.has(n)) { nodes.add(D.apis[n].from); nodes.add(D.apis[n].to); }
  });
  sel = { kind: "set", id, ids, nodes, links, group: id.startsWith("group-") && id.slice(6) };
  setCard(title, sub, text, ids, extra); relight(); reveal(ids); remember();
}
function pickGroup(id) {
  const g = GROUP[id], ids = GROUP_OF[id] || [];
  if (view === "metro") { park(); setView("map"); }
  if (view !== "board") return pickSet("group-" + id, g.name, AREA[g.area].name, g.text, ids);
  setCard(g.name, g.name === AREA[g.area].name ? "" : AREA[g.area].name, g.text, ids);
  sel = { kind: "group", id }; relight(); reveal(ids); remember();
}
function pickArea(id) {
  const ids = Object.values(D.services).filter((s) => s.area === id).map((s) => s.id), n = AREA[id].groups.length;
  if (view === "metro") { park(); setView("map"); }
  pickSet("area-" + id, AREA[id].name, n ? `${n} group${n > 1 ? "s" : ""}` : "", AREA[id].text, ids);
}
function pickMission(id) {
  const m = D.missions.find((x) => x.id === id);
  if (flow) closeFlow();
  park(); setView("map");
  const apis = new Set(); (m.apis || []).forEach(([a, b, n]) => D.apis.forEach((x, i) => { if (x.from === a && x.to === b && (!n || x.name === n)) apis.add(i); }));
  pickSet("mission-" + id, m.title, "Mission", m.note, m.services || [], apis.size ? apis : null);
  crumb(); reveal(m.services || []);
}
/* a list of APIs that share something */
function pickApis(id, title, sub, list) {
  if (flow) closeFlow();
  park(); setView("map");
  sel = { kind: "set", id, nodes: new Set(list.flatMap((i) => [D.apis[i].from, D.apis[i].to])), links: new Set(V().lines.map((l, i) => (l.apis.some((n) => list.includes(n)) ? i : -1)).filter((i) => i >= 0)) };
  showCard(() => top_("", title, sub) + list.map((i) => apiCard(D.apis[i])).join(""));
  relight(); reveal([...sel.nodes]); remember();
}
function pickStatus(kind) {
  const want = kind === "dotted" ? ["unknown"] : ["dev", "off", "planned"], list = D.apis.map((x, i) => (want.includes(x.status) ? i : -1)).filter((i) => i >= 0);
  pickApis("status-" + kind, kind === "dotted" ? "Not confirmed" : "Not in production", `${list.length} APIs`, list);
}
const pickTopic = (t) => pickApis(t.id, t.name, `${t.kind} · ${t.who}`, t.list);
function pickAbout() {
  if (flow) closeFlow();
  sel = { kind: "about" };
  showCard(aboutCard); relight(); remember();
}
/* the settings changed how much there is to see */
function again() {
  const whole_ = !flow && (!sel || sel.kind === "about") && atRest(), card = $("card"), apis = () => [...card.querySelectorAll(".api")];
  hush(); legend(); placeLegend();
  if (flow) drawPlayer(); else if (whole_) fit();
  if (!card.hidden) {
    const y = card.scrollTop, mine = apis().map((d) => (d.open === d.was ? null : d.open));      /* what the reader folded or unfolded stays so */
    redraw(card, written()); card.scrollTop = y;
    apis().forEach((d, i) => { d.was = d.open; if (mine[i] != null) d.open = mine[i]; });
  }
  relight();
  if (flow?.step && !sel) sendParcel(flow.f.steps[flow.step - 1]);
}
function clear() {
  const held = $("card").contains(document.activeElement), id = sel?.kind === "svc" && sel.id;
  sel = null; hideCard();
  if (flow) goStep(flow.step);
  else if (view !== base()) { setView(base()); comeBack(); }             /* something that the chosen style does not show was open */
  else { crumb(); relight(); remember(); comeBack(); }
  if (held) (els.node[id] || before)?.focus?.({ preventScroll: true });
}

/* ------------------------------------------------------------ the address: letters, digits and hyphens only, so that it survives everywhere */
let traveling = false, pending = false;                   /* traveling: the reader came by a link or by Back, so this is no new place */
const placeOf = (h) => h.replace(/^((?:flow|proposal)-.+--(?:own|map))--\d+$/, "$1");      /* the steps of a flow are one place */
function remember() {
  let h = "map";
  /* the style is in the address when it is not the reader's own one. A drawing that a card needed for a moment is not */
  const line = sel?.kind === "line" && V().lines[sel.i], other = view === "board" && line && !flow ? "board" : !flow?.own && style !== settings.style ? style : "";
  if (flow) h = `${flow.f.kind}-${flow.f.id}--${flow.own ? "own" : "map"}${flow.step ? "--" + flow.step : ""}`;
  else if (sel?.kind === "svc") h = "svc-" + sel.id;
  else if (sel?.kind === "group") h = "group-" + sel.id.replace("~", "");
  else if (line) h = `line-${line.a}--${line.b}`.replace(/~/g, "");
  else if (sel?.kind === "set") h = sel.id;
  else if (sel?.kind === "about") h = "about";
  if (other) h = h === "map" ? other : `${other}--${h}`;
  wanted = h;
  if (!pending) { pending = true; queueMicrotask(write); }
}
/* One click may pass through several places. Only where it ends goes into the history of the browser */
let wanted = "map";
function write() {
  const now = decodeURIComponent(location.hash.slice(1)), newPlace = !traveling && placeOf(now) !== placeOf(wanted);
  pending = traveling = false;
  if (now === wanted) return;
  const entry = [null, "", "#" + wanted];
  try { if (newPlace) history.pushState(...entry); else history.replaceState(...entry); } catch { /* inside a frame, the browser may refuse this */ }
}
function go(hash) {
  traveling = true;
  let h; try { h = decodeURIComponent(hash.replace(/^#/, "")).replace(/[@:>]/g, "--"); } catch { h = ""; }
  const s = /^(main|board|metro)(?:--(.*))?$/.exec(h);
  style = settings.style;
  if (s) { style = s[1]; h = s[2] || ""; }
  const m = /^(flow|proposal)-(.+?)(?:--(own|map))?(?:--(\d+))?$/.exec(h);
  if (m && flowById[m[2]]) return openFlow(m[2], m[3], +m[4] || 0);
  if (flow) closeFlow();
  const at = h.indexOf("-"), kind = h.slice(0, at), id = h.slice(at + 1);
  sel = null;
  setView(base());
  if (h === "about") pickAbout();
  else if (kind === "svc" && D.services[id]) pickService(id);
  else if (kind === "line") { const [a, b] = id.split("--"), at = (p, q) => V().lines.findIndex((l) => l.a.replace("~", "") === p && l.b.replace("~", "") === q), has = () => Math.max(at(a, b), at(b, a)); if (has() < 0) setView("map"); if (has() >= 0) pickLine(at(a, b) < 0 ? at(b, a) : at(a, b)); }
  else if (kind === "group" && (GROUP[id] || GROUP["~" + id])) pickGroup(GROUP[id] ? id : "~" + id);
  else if (kind === "area" && AREA[id]) pickArea(id);
  else if (kind === "mission" && D.missions.some((x) => x.id === id)) pickMission(id);
  else if (kind === "status") pickStatus(id);
  else if (kind === "api" && TOPICS.some((t) => t.id === h)) pickTopic(TOPICS.find((t) => t.id === h));
  else { hideCard(); comeBack(); }
}
addEventListener("hashchange", () => go(location.hash));

/* ------------------------------------------------------------ search */
/* APIs with the same name that meet in some service are one topic, one route, one table: found once, with all who use it */
const TOPICS = [];
{
  const byName = {};
  D.apis.forEach((x, i) => (byName[x.kind + " " + x.name] ||= []).push(i));
  for (const same of Object.values(byName)) {
    let sets = [];
    for (const i of same) {
      const { from, to } = D.apis[i], [near, far] = [sets.filter((s) => s.ids.has(from) || s.ids.has(to)), sets.filter((s) => !s.ids.has(from) && !s.ids.has(to))];
      sets = [...far, { ids: new Set([from, to, ...near.flatMap((s) => [...s.ids])]), list: [...near.flatMap((s) => s.list), i] }];
    }
    for (const { list } of sets) if (list.length > 1) {
      const x = D.apis[list[0]], side = (way) => [...new Set(list.map((i) => D.apis[i][way]))].sort(), some = (ids) => (ids.length === 1 ? D.services[ids[0]].name : `${ids.length} services`);
      const froms = side("from");
      const id = `api-${x.name.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, "-").replace(/^-|-$/g, "")}--${froms[0]}`, same_ = TOPICS.filter((t) => t.id.replace(/--\d+$/, "") === id).length;
      TOPICS.push({ id: same_ ? `${id}--${same_ + 1}` : id, name: x.name, kind: x.kind, who: `${some(froms)} → ${some(side("to"))}`, list: list.sort((a, b) => a - b) });
    }
  }
}
/* words: what something is called. more: what is said about it, which counts less. A hit there shows the sentence */
const index = [], stories = (f) => [f.question, f.text, ...f.steps.flatMap((s) => [s.title, s.text])], said = (list) => list.flatMap((i) => [D.apis[i].text, D.apis[i].note]);
for (const s of Object.values(D.services)) index.push({ t: s.name, sub: s.role || s.text, k: "service", s, words: [s.id, s.name, s.role, s.repo, ...(s.aliases || []), ...(s.owners || []), ...(s.people || [])], more: [s.text], go: () => { if (flow) closeFlow(); pickService(s.id); } });
for (const t of TOPICS) index.push({ t: t.name, sub: t.who, k: t.kind, words: [t.name, t.kind, ...new Set(t.list.flatMap((i) => [D.apis[i].carries, D.apis[i].status, STATUS[D.apis[i].status]]))], more: said(t.list), go: () => pickTopic(t) });
D.apis.forEach((x, i) => { if (!TOPICS.some((t) => t.list.includes(i))) index.push({ t: x.name, sub: `${D.services[x.from].name} → ${D.services[x.to].name}`, k: x.kind, words: [x.name, x.carries, x.kind, x.status, STATUS[x.status]], more: said([i]), go: () => pickApi(i) }); });
for (const a of D.areas) index.push({ t: a.name, sub: a.text, k: "area", words: [a.name], more: [a.text], go: () => { if (flow) closeFlow(); pickArea(a.id); } });
for (const g of Object.values(GROUP)) if (GROUP_OF[g.id] && !g.id.startsWith("~")) index.push({ t: g.name, sub: AREA[g.area].name, k: "group", words: [g.name], more: [g.text], go: () => { if (flow) closeFlow(); pickGroup(g.id); reveal(GROUP_OF[g.id]); } });
for (const f of Object.values(flowById)) index.push({ t: f.title, sub: f.question, k: f.kind, words: [f.title, f.id], more: [...stories(f), ...(f.changes || []).map((c) => c.job), ...(f.apis || []).map((x) => x.name)], go: () => openFlow(f.id) });
for (const p of D.proposals) for (const s of p.services || []) index.push({ t: s.name, sub: `New in: ${p.title}`, k: "proposal", s, words: [s.id, s.name, s.role], more: [s.text], go: () => { openFlow(p.id); pickService(s.id); } });
for (const m of D.missions) index.push({ t: m.title, sub: m.note, k: "mission", words: [m.title], more: [m.note], go: () => pickMission(m.id) });
let hits = [], at = 0;
function search() {
  const words = $("q").value.toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) { $("hits").hidden = true; return; }
  const begins = (text, w) => { const s = text.toLowerCase(); for (let p = s.indexOf(w); p >= 0; p = s.indexOf(w, p + 1)) if (!p || /[^\p{L}\p{N}]/u.test(s[p - 1])) return p; return -1; };
  const score = (e) => {
    let sum = 0, why = "";
    for (const w of words) {
      let best = 0;
      for (const f of e.words) { if (!f) continue; const t = String(f).toLowerCase(), p = t.indexOf(w); if (p < 0) continue; best = Math.max(best, t === w ? 9 : p === 0 ? 6 : /[^a-z0-9]/.test(t[p - 1]) ? 4 : 2); }
      if (!best && w.length > 2) for (const f of e.more) {
        const p = f ? begins(f, w) : -1; if (p < 0) continue;
        const from = p < 40 ? 0 : f.indexOf(" ", p - 34) + 1;
        best = 1; why ||= (from ? "… " : "") + f.slice(from, from + 90) + (f.length > from + 90 ? " …" : ""); break;
      }
      if (!best) return null; sum += best;
    }
    return { e, why, sum: sum + (e.k === "service" ? 1.5 : 0) };
  };
  const found = index.map(score).filter(Boolean).sort((a, b) => b.sum - a.sum).slice(0, 40); at = 0; hits = found.map((h) => h.e);
  $("hits").innerHTML = found.map(({ e: h, why }, i) => `<button class="pick${i ? "" : " on"}" role="option" data-hit="${i}">${h.s ? face(h.s) : ""}<span><b>${esc(h.t)}</b>${why || h.sub ? `<small>${esc(why || h.sub)}</small>` : ""}</span><i>${esc(h.k)}</i></button>`).join("") || '<div class="pick hint">Nothing here has this name.</div>';
  $("hits").hidden = false;
}
function take(i) { const h = hits[i]; if (!h) return; $("hits").hidden = true; $("q").value = ""; $("q").blur(); h.go(); $("card").hidden && flow ? focusPlayer() : focusCard(); }
$("q").addEventListener("input", search);
$("q").addEventListener("focus", search);
$("q").addEventListener("keydown", (e) => {
  if (e.key === "Enter") take(at);
  else if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); at = (at + (e.key === "ArrowDown" ? 1 : hits.length - 1)) % (hits.length || 1); [...$("hits").children].forEach((c, i) => { c.classList.toggle("on", i === at); if (i === at) c.scrollIntoView({ block: "nearest" }); }); }
});
$("hits").addEventListener("mousedown", (e) => { const b = e.target.closest("[data-hit]"); if (b) { e.preventDefault(); take(+b.dataset.hit); } });
$("q").addEventListener("blur", () => { $("hits").hidden = true; });

/* ------------------------------------------------------------ bars and menus */
function crumb() {
  const m = sel?.kind === "set" && sel.id.startsWith("mission-") && D.missions.find((x) => "mission-" + x.id === sel.id);
  $("crumb").innerHTML = flow || m ? `<button data-home>Map</button> › ${flow ? (flow.f.kind === "flow" ? "Flow: " : "Proposal: ") + esc(flow.f.title) : "Mission: " + esc(m.title)}` : "";
}
const legend = () => { $("legend").innerHTML = legendHtml(); };
/* all: also the lines that wait now, for the card about this map */
function legendHtml(all) {
  const lines = V().lines.filter((l) => all || !waits(l)), has = (test) => lines.some(test), board = view === "board";
  if (view === "metro") {
    const rows = D.flows.map((f, n) => `<li><button data-flow="${esc(f.id)}" style="--c:var(--f${n % 10})"><b>${n + 1}</b>${esc(f.title)}</button></li>`);
    const words = [has((l) => l.style !== "on") && "Broken lines are not in production, or not confirmed.", V().left && `${V().left} services are in no flow, so they are not here.`];
    return `<ul class="flows">${rows.join("")}</ul>${words.filter(Boolean).map((w) => `<p>${w}</p>`).join("")}`;
  }
  /* [is it on this drawing, its colour, how wide, its dashes, what it means, the list that it opens] */
  const kinds = [[has((l) => !l.rank), "main", 3.4, "", "main path"], [has((l) => l.rank === 1 && l.style === "on"), "data", board ? 3 : 1.8, "", "in a flow"],
    [has((l) => l.rank > 1 && l.style === "on"), "data-2", board ? 3 : 1.5, "", lone ? "other APIs" : "in no flow"],
    [has((l) => l.style === "dashed"), "data", 1.6, "5 3", "not in production", "dashed"], [has((l) => l.style === "dotted"), "data", 1.9, "1.5 3.5", "not confirmed", "dotted"]];
  const opens = (list) => list && D.apis.some((x) => (list === "dotted") === (x.status === "unknown") && x.status !== "live" && x.status !== "partial");
  const items = kinds.filter((k) => k[0]).map(([, color, wide, dash, words, list]) => `<li><svg viewBox="0 0 22 8" aria-hidden="true"><path d="M1 4h20" stroke="var(--${color})" stroke-width="${wide}" stroke-dasharray="${dash || "none"}"/></svg>${opens(list) ? `<button data-status="${list}">${words}</button>` : words}</li>`);
  const more = V().lines.length - lines.length, quiet = board && D.quiet.map((q) => esc(D.services[q].name)).join(", ");
  const words = ["Arrows follow the data. Answers are not drawn.", board && "Wider: more APIs.", more && `${more} more line${more > 1 ? "s show" : " shows"} when you point at a service.`, quiet && `Only a few lines of ${quiet} are drawn here.`];
  return `<ul>${items.join("")}</ul><p>${words.filter(Boolean).join(" ")}</p>`;
}
const LISTS = { Flows: [D.flows, "question"], Missions: [D.missions, "note"], Proposals: [D.proposals, "question"] };
const opener = (name, inside, cls = "") => `<button class="btn bare ${cls}" data-menu="${name}" aria-haspopup="true" aria-expanded="false"${cls ? ` title="${name}" aria-label="${name}"` : ""}>${inside}</button>`;
$("menus").innerHTML = `<button class="btn bare ask" data-ask title="Copies where an agent finds these facts. Paste it into Claude Code">${askLabel()}</button>` +
  Object.keys(LISTS).filter((k) => LISTS[k][0].length).map((k) => opener(k, `${k}<span class="chev">${icon("down")}</span>`)).join("") + opener("Settings", icon("sliders"), "gear");
/* a small picture of a style: this atlas itself, drawn in that style */
function preview(name) {
  const v = D.views[name]; if (!v) return '<svg viewBox="0 0 150 74" aria-hidden="true"></svg>';
  const [w, h] = v.size, px = Math.max(w / 140, h / 68), dot = (x, y, a, b, more) => `<rect x="${x - a / 2}" y="${y - b / 2}" width="${a}" height="${b}" ${more}/>`;
  const zones = Object.entries(v.areas).map(([id, [x, y, a, b]]) => `<rect class="tint zone" style="--c:var(--${AREA[id].color});stroke-width:${px}" x="${x}" y="${y}" width="${a}" height="${b}" rx="${4 * px}"/>`);
  const lines = v.lines.filter((l) => l.rank === 0 || name !== "map").map((l) => `<path d="${round(l.pts, 3 * px)}" fill="none" stroke="var(--${name === "metro" ? "f" + l.flow % 10 : l.rank ? "data-2" : "main"})" stroke-width="${(name === "board" && l.rank ? 0.9 : 2.2) * px}"/>`);
  const nodes = Object.values(v.nodes).map((b) => (name === "board" ? dot(b.x, b.y + b.h / 2, b.w, b.h, `fill="var(--surface)" stroke="var(--data-2)" stroke-width="${px}" rx="${2 * px}"`) : dot(b.x, b.y + b.h / 2, 3.4 * px, 3.4 * px, `fill="${name === "metro" ? "var(--surface)" : "var(--data)"}" stroke="${name === "metro" ? "var(--text)" : "none"}" stroke-width="${0.8 * px}" rx="${px}"`)));
  const rows = Object.values(v.rows || {}).map((r) => `<path d="M${r.x + 12} ${r.y + r.h / 2}h${r.w * 0.6}" stroke="var(--data)" stroke-width="${px}"/>`);
  return `<svg viewBox="${-3 * px} ${-3 * px} ${w + 6 * px} ${h + 6 * px}" aria-hidden="true">${zones.join("")}${lines.join("")}${nodes.join("")}${rows.join("")}</svg>`;
}
const STYLES = { main: ["Main path", "The one path that matters runs straight through"], board: ["Board", "Groups as cards, with an arrow for all they share"], metro: ["Metro", "Flows as coloured lines, services as stations"] };
const CHOICES = [["flows", "Flows open", { map: "On the map", own: "On their own" }], ["wheel", "Scroll wheel", { zoom: "Zooms", pan: "Moves" }], ["theme", "Theme", { auto: "System", light: "Light", dark: "Dark" }]];
let page = "";                                           /* "" or "levels": what the settings show */
const either = (key, name, words) => `<div class="either" role="group" aria-label="${name}">${Object.entries(words).map(([to, word]) => `<button data-set="${key}" data-to="${to}" aria-pressed="${settings[key] === to}">${word}</button>`).join("")}</div>`;
function settingsHtml() {
  if (page === "levels") return levelsHtml();
  const on = style in STYLES ? style : "main", missing = { board: "Needs two groups", metro: "Needs a flow" }, changed = Object.keys(settings.shows).length;
  const looks = Object.entries(STYLES).map(([k, [name, say]]) => { const there = k === "main" || D.views[k]; return `<button data-set="style" data-to="${k}" aria-pressed="${k === on}"${there ? "" : " disabled"}>${preview(k === "main" ? "map" : k)}<b>${name}</b><span>${there ? say : missing[k]}</span></button>`; });
  const detail = `<div class="set"><span>Detail</span><div class="how">${either("level", "Detail", Object.fromEntries(Object.entries(LEVELS).map(([k, [name]]) => [k, name])))}<button class="btn bare" data-page="levels" title="Choose what each level shows" aria-label="Choose what each level shows">${icon("gear")}</button></div></div>` +
    `<p class="hint about-level">${changed ? "With your own changes. The gear shows them." : LEVELS[settings.level][1]}</p>`;
  const rows = CHOICES.map(([k, name, words]) => `<div class="set"><span>${name}</span>${either(k, name, words)}</div>`);
  const keys = [["/", "search"], ["0", "fit"], ["+ -", "zoom"], ["← →", "steps"], ["space", "play"], ["Esc", "close"]].map(([k, does]) => `${k.split(" ").map((x) => `<kbd>${x}</kbd>`).join(" ")} ${does}`);
  return `<h2>Style</h2><div class="looks">${looks.join("")}</div>${detail}${rows.join("")}<footer class="hint">${keys.join(" &nbsp; ")}</footer>`;
}
/* the table behind the gear: a row for each thing, a column for each level */
function levelsHtml() {
  const names = Object.entries(LEVELS), on = (k) => (k === settings.level ? ' class="on"' : "");
  const row = (key, [name]) => `<tr${settings.shows[key] ? ' class="changed"' : ""}><th scope="row">${name}</th>${names.map(([k, [level]], n) => `<td${on(k)}><input type="checkbox" data-tick="${key}" data-at="${n}" aria-label="${name}: ${level}"${rowOf(key)[n] === "1" ? " checked" : ""}></td>`).join("")}</tr>`;
  return `<div class="back"><button class="btn bare" data-page="" title="Back to the settings" aria-label="Back to the settings">${icon("left")}</button><h2>What each level shows</h2>${Object.keys(settings.shows).length ? '<button class="btn" data-reset>Back to the defaults</button>' : ""}</div>` +
    `<table><thead><tr><td></td>${names.map(([k, [level]]) => `<th scope="col"${on(k)}><button data-set="level" data-to="${k}" aria-pressed="${k === settings.level}" title="Use this level">${level}</button></th>`).join("")}</tr></thead>` +
    Object.entries(THINGS).map(([title, rows]) => `<tbody><tr><th colspan="5" scope="rowgroup">${title}</th></tr>${Object.entries(rows).filter(([, r]) => r[2] !== false).map(([key, r]) => row(key, r)).join("")}</tbody>`).join("") +
    `</table><footer class="hint">Services, the main path and what a proposal adds always show. What a level leaves out comes back when you point at something or open it.</footer>`;
}
const redrawMenu = () => { if (!$("menu").hidden && $("menu").dataset.name === "Settings") redraw($("menu"), settingsHtml()); };
function openMenu(name, button) {
  const m = $("menu"), again = !m.hidden && m.dataset.name === name;
  closeMenu(); if (again) return;
  const [list, say] = LISTS[name] || []; page = "";
  m.innerHTML = list ? list.map((f) => `<button class="pick" data-open="${name}" data-id="${esc(f.id)}"><span><b>${esc(f.title)}</b>${f[say] ? `<small>${esc(f[say])}</small>` : ""}</span></button>`).join("") : settingsHtml();
  m.classList.toggle("settings", !list); m.dataset.name = name; m.hidden = false;
  button.setAttribute("aria-expanded", "true");
  const at = button.getBoundingClientRect(), left = Math.min(at.right, innerWidth - 10) - m.offsetWidth;
  Object.assign(m.style, { top: `${at.bottom + 8}px`, left: `${Math.max(8, left)}px` });
}
function closeMenu() { $("menu").hidden = true; document.querySelectorAll("[data-menu]").forEach((b) => b.setAttribute("aria-expanded", "false")); }

/* ------------------------------------------------------------ events */
document.addEventListener("click", (e) => {
  const b = e.target.closest("button, [data-svc], [data-group], [data-area], [data-step], [data-line], [data-flow]"), d = b?.dataset;
  if (!e.target.closest("#menu, [data-menu]")) closeMenu();
  if (dragged) { dragged = false; return; }
  if (!d) { if (e.target.closest("#drawing") && sel) clear(); return; }
  if (d.menu) { openMenu(d.menu, b); if (!e.detail) $("menu").querySelector("button:not(:disabled)")?.focus(); }
  else if (d.home !== undefined) { if (flow) closeFlow(); style = settings.style; sel = null; hideCard(); parked = null; box.ready = false; setView(base()); }
  else if (d.ask !== undefined) copy(b, askText(d.ask));
  else if (d.info !== undefined) { sel?.kind === "about" ? clear() : (pickAbout(), focusCard()); }
  else if (d.set) { change(d.set, d.to); if (d.set === "style") setStyle(d.to); if (d.set === "level") again(); redrawMenu(); }
  else if (d.page !== undefined) { page = d.page; redrawMenu(); if (!e.detail) $("menu").querySelector(page ? "[data-page]" : '[data-page="levels"]').focus(); $("menu").scrollTop = 0; }
  else if (d.reset !== undefined) { change("shows", {}); again(); redrawMenu(); if (!e.detail) $("menu").querySelector("[data-page]").focus(); }
  else if (d.jump) { const c = $("card"); c.scrollTo({ top: c.querySelector(`[data-part="${d.jump}"]`).offsetTop - 12, behavior: calm.matches ? "auto" : "smooth" }); }
  else if (d.open) { closeMenu(); if (d.open === "Missions") { pickMission(d.id); focusCard(); } else { openFlow(d.id); if (!e.detail) focusPlayer(); } }
  else if (d.z) { byHand(); d.z === "fit" ? fit() : zoomAt(room().w / 2, stage.clientHeight / 2, d.z === "in" ? 1.3 : 1 / 1.3); }
  else if (d.end !== undefined) closeFlow();
  else if (d.close !== undefined) { if (flow?.details && !sel) flow.details = false; clear(); }
  else if (d.where) { if ((d.where === "own") !== flow.own) openFlow(flow.f.id, d.where, flow.step); }
  else if (d.go) { stop(); goStep(flow.step + +d.go); }
  else if (d.play !== undefined) play();
  else if (d.details !== undefined) { flow.details = !flow.details; goStep(flow.details ? flow.step || 1 : flow.step); }
  else if (d.about !== undefined) aboutFlow();
  else if (d.step) { stop(); goStep(+d.step); }
  else if (d.flow) { openFlow(d.flow); if (!e.detail) focusPlayer(); }
  else {
    if (d.status) pickStatus(d.status);
    else if (d.pick) pickLine(+d.pick, nearLast);
    else if (d.svc) pickService(d.svc);
    else if (d.group) pickGroup(d.group);
    else if (d.area) pickArea(d.area);
    else if (d.line) { nearLast = linesAt(e); pickLine(+d.line, nearLast); }
    focusCard();
  }
});
document.addEventListener("change", (e) => {
  const { tick, at } = e.target.dataset; if (!tick) return;
  const row = [...rowOf(tick)]; row[at] = +e.target.checked;
  const { [tick]: old, ...rest } = settings.shows;
  change("shows", row.join("") === USUAL[tick] ? rest : { ...rest, [tick]: row.join("") });
  again(); redrawMenu();
});
let nearLast = [];
function linesAt(e) {
  const r = stage.getBoundingClientRect(), x = (e.clientX - r.left - box.x) / box.k, y = (e.clientY - r.top - box.y) / box.k, reach = 4;
  return V().lines.map((l, i) => [l, i]).filter(([l, i]) => getComputedStyle(els.line[i]).display !== "none" && l.pts.some((p, n) => n && x >= Math.min(p[0], l.pts[n - 1][0]) - reach && x <= Math.max(p[0], l.pts[n - 1][0]) + reach && y >= Math.min(p[1], l.pts[n - 1][1]) - reach && y <= Math.max(p[1], l.pts[n - 1][1]) + reach)).map((p) => p[1]);
}
function aboutFlow() {
  const { kind, title, question, text, link: more, services = [], apis = [], changes = [], steps } = flow.f;
  const block = (name, list, one) => (list.length ? `<h3>${name}</h3>${list.map(one).join("")}` : ""), job = (name, does) => `<div class="api"><b>${esc(name)}</b><p>${esc(does || "")}</p></div>`;
  showCard(() => top_("", title, kind) + [question, text].filter(Boolean).map((x) => `<p>${esc(x)}</p>`).join("") + (more ? `<p>${link(more)}</p>` : "") +
    block("New services", services, (s) => job(s.name, s.text)) + (kind === "proposal" ? block("New APIs", apis, (x) => apiCard(x)) : "") + block("New jobs", changes, (c) => job(nameOf(c.service), c.job)) +
    "<h3>Steps</h3><div>" + steps.map((s, i) => `<button class="pick" data-step="${i + 1}"><i>${i + 1}</i><span><b>${esc(plain(s) || s.api)}</b><small>${esc(nameOf(s.from))} → ${esc(nameOf(s.to))}</small></span></button>`).join("") + "</div>");
}
/* the map answers the pointer while nothing is chosen, and while the card about it is open */
const idle = () => !pointers.size && !flow && (!sel || sel.kind === "about");
svg.addEventListener("pointerover", (e) => {
  if (!idle()) return;
  const n = e.target.closest(".node"), l = e.target.closest(".link[data-line]"), f = e.target.closest(".start");
  if (n) n.dataset.svc ? lightService(n.dataset.svc) : lightGroup(n.dataset.group);
  else if (l || f) { const k = l ? +l.dataset.line : -1, m = V().lines[k], fl = f ? flowById[f.dataset.flow].n : m.flow; if (fl === undefined) return lightLine(k); const same = V().lines.map((x, i) => [x, i]).filter(([x]) => x.flow === fl); const stops = new Set(same.flatMap(([x]) => [x.a, x.b])); light(new Set(stops), new Set(same.map((x) => x[1]))); if (l && shows("words")) labelLine(k, phraseOf(m), [...stops]); }
});
svg.addEventListener("pointerout", (e) => { if (idle() && e.target.closest(".node, .link, .start") && !e.relatedTarget?.closest?.(".node, .link, .start")) relight(); });
const pointers = new Map(); let dragged = false, start = null;
svg.addEventListener("pointerdown", (e) => { if (e.button) return; pointers.set(e.pointerId, [e.clientX, e.clientY]); start = [e.clientX, e.clientY]; dragged = false; cancelAnimationFrame(moving); });
addEventListener("pointermove", (e) => {
  const p = pointers.get(e.pointerId); if (!p) return;
  if (!dragged && Math.hypot(e.clientX - start[0], e.clientY - start[1]) < 4 && pointers.size < 2) return;
  if (!dragged) byHand();
  dragged = true; svg.classList.add("drag");
  if (pointers.size === 2) {
    const o = [...pointers].find(([id]) => id !== e.pointerId)[1], r = stage.getBoundingClientRect();
    zoomAt((o[0] + e.clientX) / 2 - r.left, (o[1] + e.clientY) / 2 - r.top, Math.hypot(e.clientX - o[0], e.clientY - o[1]) / (Math.hypot(p[0] - o[0], p[1] - o[1]) || 1));
  }
  const n = pointers.size; box.x += (e.clientX - p[0]) / n; box.y += (e.clientY - p[1]) / n; place();
  pointers.set(e.pointerId, [e.clientX, e.clientY]);
});
for (const t of ["pointerup", "pointercancel"]) addEventListener(t, (e) => { if (pointers.delete(e.pointerId) && !pointers.size) { svg.classList.remove("drag"); if (dragged) setTimeout(() => { dragged = false; }, 0); } });
svg.addEventListener("wheel", (e) => {
  e.preventDefault();
  const r = stage.getBoundingClientRect(), side = Math.abs(e.deltaX) > Math.abs(e.deltaY);
  if (e.ctrlKey || e.metaKey || (settings.wheel === "zoom" && !side)) zoomAt(e.clientX - r.left, e.clientY - r.top, Math.exp(-Math.max(-60, Math.min(60, e.deltaY * (e.deltaMode ? 16 : 1))) * (e.ctrlKey ? 0.012 : 0.004)));
  else { byHand(); box.x -= e.deltaX; box.y -= e.deltaY; place(); }
}, { passive: false });
addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    if (!$("menu").hidden) { const b = document.querySelector('[data-menu][aria-expanded="true"]'); closeMenu(); b?.focus(); } else if (document.activeElement === $("q")) { $("q").value = ""; $("q").blur(); } else if (sel || !$("card").hidden) { if (flow?.details && !sel) flow.details = false; clear(); } else if (flow) closeFlow();
    return;
  }
  if (e.target.closest("input") || e.metaKey || e.ctrlKey || e.altKey) return;
  if (e.key === "/") { e.preventDefault(); $("q").focus(); }
  else if (e.key === "0") { byHand(); fit(); }
  else if (e.key === "+" || e.key === "=") zoomAt(room().w / 2, stage.clientHeight / 2, 1.25);
  else if (e.key === "-") zoomAt(room().w / 2, stage.clientHeight / 2, 0.8);
  else if (flow && (e.key === "ArrowRight" || e.key === "ArrowLeft")) { stop(); goStep(flow.step + (e.key === "ArrowRight" ? 1 : -1)); }
  else if ((e.key === "Enter" || e.key === " ") && e.target.closest(".node")) { e.preventDefault(); const n = e.target.closest(".node"); n.dataset.svc ? pickService(n.dataset.svc) : pickGroup(n.dataset.group); focusCard(); }
  else if (flow && e.key === " " && !e.target.closest("button, summary, a")) { e.preventDefault(); play(); }
});
/* The page got another size, as a phone does while it opens it: the whole map again, and then what the reader had chosen.
 * No ride for the map here, because reveal looks at where it stands */
let size = 0;
addEventListener("resize", () => { clearTimeout(size); size = setTimeout(() => {
  placeLegend(); box.ready = false; fit();
  if (parked) parked.box = null;
  if (flow?.from) flow.from.box = null;
  if (flow?.step) { const s = flow.f.steps[flow.step - 1]; reveal([s.from, s.to], lineOf(s)); }
  else if (sel?.kind === "svc") reveal([sel.id]);
  else if (sel?.kind === "line") reveal(endsOf(sel.i), sel.i);
  else if (sel?.kind === "group") reveal(GROUP_OF[sel.id] || []);
  else if (sel?.kind === "set") reveal(sel.ids || [...sel.nodes]);
}, 80); });

$("title").textContent = D.title; $("title").title = D.text;
if (D.back) {
  Object.assign($("back"), { href: D.back.url, title: "Back to " + D.back.label, hidden: false, innerHTML: `${icon("left")}<span>${esc(D.back.label)}</span>` });
  $("back").setAttribute("aria-label", $("back").title);
}
applySettings();
{ const plain_ = /^#?(map)?$/.test(location.hash); go(location.hash); if (plain_ && shows("about")) pickAbout(); }
/* names are measured with the page's own font */
document.fonts?.ready.then(() => { fitTitles(); if (!flow && (!sel || sel.kind === "about")) { placeLegend(); fit(); } });
