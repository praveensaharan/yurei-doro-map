"use strict";
// 幽霊道路マップ / Ghost Roads Map. Data: data/{city}_*.json, built by pipeline/ (python -m pipeline.run).
const params = new URLSearchParams(location.search);
const LANG = params.get("lang") === "en" ? "en" : "ja";
const code = params.get("city") || "22130";
const DECK = { src: "https://unpkg.com/deck.gl@9.4.3/dist.min.js", sri: "sha384-i1oEksWcnrBq2c6M9ZD1WeS/+NNIeLYtazbzBSrlSCJrzS75zOAlZxpJJ+DJdLNq" };
const GH = "https://github.com/praveensaharan/yurei-doro-map/blob/main/";
const GH_TREE = "https://github.com/praveensaharan/yurei-doro-map/tree/main/";  // folders

const T = {
  ja: {
    title: "幽霊道路マップ", tagline: "決定から何十年もたった都市計画道路と、計画線の上に建つ建物", about: "このプロジェクトについて",
    city: "都市", checkHead: "この場所は計画道路にかかる？", checkBtn: "調べる", clickHint: "地図をクリックしても調べられます。",
    overview: "概要", lg70: "決定70年以上", lg50: "50年から69年", lg30: "30年から49年", lg0: "30年未満",
    lgGhost: "まだ道路でない部分（推定）", lgBldg: "計画線内の建物", lgCtx: "周りの建物（3D）",
    view3d: "3D表示", photo: "航空写真",
    real3d: "リアル3D", loading3d: "読み込み中…", real3dFail: "3Dデータを読み込めませんでした。",
    real3dNote: "PLATEAU のテクスチャ付き建物モデル（LOD2）を表示しています。赤い箱が計画線内の建物です。高さは近くの地盤高で合わせた近似です。",
    emph: "70年以上だけ強調", routesHead: "路線", viewHead: "表示", methodHead: "データと方法",
    sortLabel: "並べ方", sortYear: "決定が古い順", sortPeople: "住む人が多い順", sortBldg: "建物が多い順", sortLate: "完成が遠い順",
    picksHead: "決定から30年以上、まだできていない路線（住む人が多い順）", pickPeople: p => `約${p}人`, thRoute: "路線", thYear: "決定", thBuilt: "道路化", thBldg: "建物", thDone: "完成見込み",
    buildHead: "道路ができたら", buildNote: "右へ動かすと、計画線内の建物が沈み、まだ道路でない部分が計画幅員の道路面に変わります（イメージ）。",
    buildRes: (n, p) => `この都市の計画どおりに道路ができると、建物 ${n} 棟（住む人 約${p}人、推計）が移転の対象になります。`,
    address: "住所", placeholder: ex => ex ? `住所を入力（例：${ex}）` : "住所を入力", searching: "検索中です。",
    notFound: "見つかりませんでした。町名や番地を変えて試してください。", noData: c => `データが見つかりません（${c}）。`,
    plateau: y => `PLATEAU ${y}年度データ`, unknown: "不明", unnamed: "名称不明",
    stats: ["計画道路の区間", "決定から70年以上", "計画線内の建物", "うち70年以上の路線上", "線上に住む人（推計）", "今のペースでは2100年までに終わらない路線"],
    years: (a, exact) => `${a}年${exact ? "" : "以上"}`, onHoldTag: "廃止保留",
    inside: "都市計画道路の計画区域内です", width: w => `計画幅員 ${w} m`,
    decided: (y, a) => `${y}年に決定（${a}経過）`, builtEst: b => `道路化 約${b}%（推定）`,
    onHold: m => `2012年の見直しで ${m} m が廃止候補とされ、手続きが保留されています。`,
    permitHead: "建てるときは許可が必要です（都市計画法第53条）。",
    permitWho: (who) => `${who}の許可基準では、次のすべてを満たす建物なら許可されます。`,
    storeys: (n, h, who) => `階数が${n}以下${h ? `、高さ${h}m以下` : ""}${n > 2 ? `（法律の原則は2階以下。${who}は${n}階まで緩和）` : ""}`,
    noBasement: "地階がない", structure: "主要構造部が木造・鉄骨造・コンクリートブロック造など（容易に移転・除却できるもの）",
    moveLine: "道路の事業が始まると、建物は移転の対象になります。", source: "出典", contact: "問い合わせ",
    pointNote: "住所の位置は代表点（町丁目・街区）です。敷地ごとの正確な区域は市の窓口で確認してください。",
    outside: "計画区域の外です", near: (n, d) => `ただし ${n} の計画区域まで約 ${d} m です。区域の境界付近で建てる場合は、市の窓口に相談するよう案内されています。`,
    nearest: (n, d) => `最寄りの計画道路：${n}（約 ${d} m）`, coverage: "このマップの対象は PLATEAU に収録された都市計画道路だけです。",
    tokyo: "東京都",
    routeLine: (n, p) => `この路線の計画線内には建物 ${n} 棟、住む人 約${p}人（推計）。`,
    outlookLine: t => `完成見込み（これまでのペースが続いた場合）：${t}`,
    oDone: "ほぼ完成（8割以上）", oYear: y => `${y}年ごろ`, oAfter: "2100年以降", oNever: "このペースでは完成しない（まだ道路の部分がない）", oUnknown: "判定できない",
    oShort: { done: "完成", after: "2100年〜", never: "見込みなし", unknown: "—" },
    bHead: "計画線内の建物", bHere: "この地点の建物",
    bUse: u => `用途：${u}`, bStoreys: (s, e) => s ? `${s}階建て` : `約${e}階（高さから推定）`, bHeight: h => `高さ ${h} m`,
    bInside: p => `建物の約${p}%が計画区域内`,
    bFits: (n, h) => `第53条の許可基準（${n}階以下${h ? `・${h}m以下` : ""}）に収まる規模です。`,
    bOver: (n, h) => `第53条の許可基準（${n}階以下${h ? `・${h}m以下` : ""}）を超える規模です。同じ規模での建て替えは許可されない可能性があります。`,
    bRes: n => `住んでいる人（推計）：約${n}人`, bResNone: "住宅ではない建物です（推計の住む人 0人）",
    bRoad: (l, y) => `路線：${l}、${y}`,
    popDecided: (y, a) => `当初決定 ${y}年（${a}経過）`, popWidth: (w, l) => `計画幅員 ${w} m、延長 ${l} m`,
    popBuilt: (b, a) => `道路化（推定、延長）${b}%（面積では ${a}%）`, popOfficial: (y, v) => `市の資料（${y}年）${v}%`,
    popBldg: (n, p) => `計画線内の建物 ${n} 棟（住む人 約${p}人、推計）`, popOnHold: m => `廃止手続き保留 ${m} m`, popFirst: "当初告示",
    method: (m, v, rv) => `      決定年は PLATEAU 都市計画決定情報（urf）の当初決定年度と効力発生日。「以上」は変更日しか分からない路線です。<br>
      道路化は、計画道路の中心線に沿って10mごとに横断面をとり、計画幅員の2/3以上が既存の道路面（PLATEAU 道路モデル LOD1）になっている区間の延長の割合です。<b>推定値</b>で、公式の整備状況ではありません。<br>
      ${v ? `検証として、${m.city}の${rv}の路線別整備状況と比べました。決定年は ${v.year_agree}/${v.year_checked} 路線で一致。道路化の3区分（整備済、一部、未整備）は ${v.class_agree}/${v.status_routes} 路線で一致し、差の中央値は ${Math.round(v.median_abs_diff * 100)}ポイントです。${m.official_year}年以降に整備された区間があると、推定は高めに出ます。<br>` : "この市は路線別の整備状況を公表していないため、航空写真で確かめました。<br>"}
      計画線内の建物は、PLATEAU 建築物モデルのうち、建物面積の20%以上が「まだ道路でない部分」（計画区域から道路面を除き、幅4m未満の細い帯を除いた範囲）にあるものです。<br>
      住む人は、2020年国勢調査の250mメッシュ人口を、メッシュ内の建物に住宅の床面積（建築面積×階数×用途の重み）で配分した<b>推計</b>です。<br>
      完成見込みは「決定から今までの道路化のペース」が続いた場合の単純な計算で、予測ではありません。<br>
      データは <a href="${GH_TREE}pipeline">pipeline/</a> で PLATEAU CityGML から作り直せます（<a href="${GH}pipeline/VALIDATION.md">検証</a>）。
      CSV：<a href="download/routes_${m.code}.csv">路線</a>、<a href="download/buildings_on_line_${m.code}.csv">建物</a>、<a href="download/validation_${m.code}.csv">検証</a>。住所検索は国土地理院の住所検索APIを使っています。<br>
      出典：国土交通省 PLATEAU、総務省統計局 国勢調査（e-Stat）、国土地理院 地理院タイル、${m.city}と東京都の公表資料。アーバンデータチャレンジ2026 応募作品。<br>
      <a href="national.html">全国96都市の「決定からの年数」一覧を見る</a>`,
    checkLabel: "検証資料",
  },
  en: {
    title: "Ghost Roads Map", tagline: "Planned roads decided decades ago, and the buildings standing on their lines", about: "About this project",
    city: "City", checkHead: "Is this spot on a planned road?", checkBtn: "Check", clickHint: "You can also click the map.",
    overview: "Overview", lg70: "Planned 70+ years ago", lg50: "50 to 69 years", lg30: "30 to 49 years", lg0: "Under 30 years",
    lgGhost: "Not yet road (estimate)", lgBldg: "Building inside the line", lgCtx: "Other buildings (3D)",
    view3d: "3D view", photo: "Aerial photo",
    real3d: "Real 3D", loading3d: "Loading…", real3dFail: "Could not load the 3D data.",
    real3dNote: "Textured PLATEAU building models (LOD2). Red boxes are the buildings inside the line. Heights are matched to nearby ground, so expect small offsets.",
    emph: "Highlight 70+ years", routesHead: "Routes", viewHead: "View", methodHead: "Data and method",
    sortLabel: "Sort", sortYear: "oldest plan first", sortPeople: "most residents", sortBldg: "most buildings", sortLate: "furthest from done",
    picksHead: "Planned 30+ years ago, still unfinished: most residents first", pickPeople: p => `~${p} people`, thRoute: "Route", thYear: "Planned", thBuilt: "Built", thBldg: "Bldgs", thDone: "Done by",
    buildHead: "If the road is built", buildNote: "Slide right: buildings inside the line sink and the unbuilt part turns into road at the planned width (illustration).",
    buildRes: (n, p) => `Built as planned, the roads in this city would displace ${n} buildings (about ${p} residents, estimate).`,
    address: "Address", placeholder: ex => ex ? `Japanese address, e.g. ${ex}` : "Japanese address", searching: "Searching.",
    notFound: "Not found. Try a different town or block name, in Japanese.", noData: c => `No data for ${c}.`,
    plateau: y => `PLATEAU data, FY${y}`, unknown: "n/a", unnamed: "Unnamed route",
    stats: ["planned road sections", "planned 70+ years ago", "buildings inside the lines", "of them on 70+ year-old plans", "people living on the lines (estimate)", "routes not done by 2100 at today's pace"],
    years: (a, exact) => `${a}${exact ? "" : "+"} years`, onHoldTag: "Abolition on hold",
    inside: "Inside a planned road", width: w => `planned width ${w} m`,
    decided: (y, a) => `planned in ${y} (${a} ago)`, builtEst: b => `about ${b}% built (estimate)`,
    onHold: m => `The city's 2012 review proposed abolishing ${m} m of this road; the procedure is on hold.`,
    permitHead: "Building here needs a permit (City Planning Act, Article 53).",
    permitWho: (who) => `Under ${who}'s rule, a building is allowed only if all of these hold:`,
    storeys: (n, h, who) => `${n} storeys or fewer${h ? `, ${h} m or lower` : ""}${n > 2 ? ` (the Act's default is 2; ${who} allows ${n})` : ""}`,
    noBasement: "no basement", structure: "a light, movable structure: wood, steel or concrete block",
    moveLine: "When the road is built, buildings in its path have to move.", source: "Source", contact: "Contact",
    pointNote: "An address point is a block or town centre, not an exact plot. Ask the city for the official line.",
    outside: "Not inside a planned road", near: (n, d) => `But ${n} passes about ${d} m away. Near the line, the city asks you to check before building.`,
    nearest: (n, d) => `Nearest planned road: ${n}, about ${d} m away.`, coverage: "Only planned roads in PLATEAU are covered.",
    tokyo: "Tokyo",
    routeLine: (n, p) => `On this route's line: ${n} buildings, about ${p} residents (estimate).`,
    outlookLine: t => `Done by, if the pace so far continues: ${t}`,
    oDone: "essentially done (80%+)", oYear: y => `around ${y}`, oAfter: "after 2100", oNever: "never at this pace (no part built yet)", oUnknown: "cannot tell",
    oShort: { done: "done", after: "2100+", never: "never", unknown: "n/a" },
    bHead: "Building inside the line", bHere: "The building at this spot",
    bUse: u => `Use: ${u}`, bStoreys: (s, e) => s ? `${s} storeys` : `about ${e} storeys (from height)`, bHeight: h => `${h} m tall`,
    bInside: p => `about ${p}% of the building is inside the planned road`,
    bFits: (n, h) => `Within the Article 53 limits (${n} storeys${h ? `, ${h} m` : ""}).`,
    bOver: (n, h) => `Exceeds the Article 53 limits (${n} storeys${h ? `, ${h} m` : ""}): a rebuild at this size may not be allowed.`,
    bRes: n => `Residents (estimate): about ${n}`, bResNone: "Not a residential building (0 residents in the estimate)",
    bRoad: (l, y) => `Route: ${l}, ${y}`,
    popDecided: (y, a) => `Planned in ${y} (${a} ago)`, popWidth: (w, l) => `${w} m wide, ${l} m long`,
    popBuilt: (b, a) => `Built (estimate, by length) ${b}% (by area ${a}%)`, popOfficial: (y, v) => `City figure (${y}) ${v}%`,
    popBldg: (n, p) => `${n} buildings inside the line (about ${p} residents, estimate)`, popOnHold: m => `Abolition on hold, ${m} m`, popFirst: "First notice",
    method: (m, v, rv) => `      Decision years come from PLATEAU's urban-planning layer (urf). A "+" means only a later amendment date is known.<br>
      "Built" is an estimate: every 10 m along each planned road we take a cross-section and check whether existing road surface (PLATEAU road model, LOD1) covers at least 2/3 of the planned width. It is not the city's official status.<br>
      ${v ? `We checked it against ${m.name_en || m.city}'s own ${rv} (${m.official_year}): decision years agree on ${v.year_agree} of ${v.year_checked} routes, and built / partly built / unbuilt agrees on ${v.class_agree} of ${v.status_routes}, with a median gap of ${Math.round(v.median_abs_diff * 100)} points. Roads built after ${m.official_year} make the estimate run higher.<br>` : "This city publishes no route-by-route status, so we spot-checked on aerial photos.<br>"}
      A building counts as inside the line when at least 20% of its footprint stands in the not-yet-road part (planned area minus road surface, ignoring strips narrower than 4 m).<br>
      Residents are an <b>estimate</b>: 2020 census population per 250 m mesh, shared among the buildings in that mesh by residential floor area (footprint × storeys × a weight for use).<br>
      "Done by" is simple arithmetic: the pace from decision to today, continued. It is not a forecast.<br>
      All data can be rebuilt from PLATEAU CityGML with <a href="${GH_TREE}pipeline">pipeline/</a> (<a href="${GH}pipeline/VALIDATION.md">validation</a>).
      CSV: <a href="download/routes_${m.code}.csv">routes</a>, <a href="download/buildings_on_line_${m.code}.csv">buildings</a>, <a href="download/validation_${m.code}.csv">validation</a>. Address search uses the GSI address API.<br>
      Sources: MLIT Project PLATEAU, the 2020 Census (e-Stat), GSI map tiles, and documents published by the city and the Tokyo Metropolitan Government. An Urban Data Challenge 2026 entry.<br>
      <a href="national.html?lang=en">See the national table for 96 cities</a>`,
    checkLabel: "official table",
  },
}[LANG];

document.documentElement.lang = LANG;
if (LANG === "en") document.title = "Ghost Roads Map";
document.querySelectorAll("[data-t]").forEach(el => { const v = T[el.dataset.t]; if (typeof v === "string") el.textContent = v; });
const $ = id => document.getElementById(id);
$("q").setAttribute("aria-label", T.address);
$("q").placeholder = T.placeholder("");
$("aboutLink").href = document.querySelector(".brand a").href = LANG === "en" ? "en/" : "index.html";
const other = new URLSearchParams(location.search); other.set("lang", LANG === "en" ? "ja" : "en");
if (LANG === "en") other.delete("lang");
const langLink = $("lang");
langLink.href = "?" + other.toString() + location.hash;
langLink.textContent = LANG === "en" ? "日本語" : "English";
langLink.hreflang = LANG === "en" ? "ja" : "en";
langLink.onclick = () => { langLink.href = "?" + other.toString() + location.hash; };

const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const base = `data/${code}_`;
const fmt = n => n == null || n === "" ? T.unknown : Number(n).toLocaleString(LANG === "en" ? "en-US" : "ja-JP");
const people = n => n == null ? T.unknown : n >= 10 ? fmt(Math.round(n)) : String(Math.round(n * 10) / 10);
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const label = p => [p.route_no, p.route_name].filter(Boolean).map(esc).join(" ") || T.unnamed;
const isExact = p => p.exact === true || p.exact === "true";
// PLATEAU building-use labels (urban planning basic survey codes) in English
const USE_EN = { "業務施設": "office", "商業施設": "commercial", "宿泊施設": "hotel", "商業系複合施設": "mixed commercial",
  "住宅": "house", "共同住宅": "apartments", "店舗等併用住宅": "house with a shop", "店舗等併用共同住宅": "apartments with shops",
  "作業所併用住宅": "house with a workshop", "官公庁施設": "public office", "文教厚生施設": "school, clinic or welfare",
  "運輸倉庫施設": "transport or warehouse", "工場": "factory", "農林漁業用施設": "farm or fishery", "供給処理施設": "utility",
  "防衛施設": "defence", "その他": "other", "不明": "unknown" };
const useLabel = u => LANG === "en" ? (USE_EN[u] || u || T.unknown) : (u || T.unknown);
const who = m => m.max_height ? T.tokyo : (LANG === "en" ? (m.name_en || m.city).split(",")[0] : m.city);
const outlookText = p => ({ done: T.oDone, year: T.oYear(p.finish_year), after: T.oAfter, never: T.oNever }[p.outlook] || T.oUnknown);
const outlookShort = p => p.outlook === "year" ? String(p.finish_year) : T.oShort[p.outlook] || T.oShort.unknown;

const initialHash = location.hash;  // read before MapLibre starts writing the view into the hash
const map = new maplibregl.Map({
  container: "map",
  style: { version: 8,
    sources: {
      gsi: { type: "raster", tiles: ["https://cyberjapandata.gsi.go.jp/xyz/pale/{z}/{x}/{y}.png"], tileSize: 256, maxzoom: 18,
        attribution: '<a href="https://maps.gsi.go.jp/development/ichiran.html">地理院タイル</a> | 国土交通省 PLATEAU' },
      photo: { type: "raster", tiles: ["https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg"], tileSize: 256, maxzoom: 18,
        attribution: '<a href="https://maps.gsi.go.jp/development/ichiran.html">地理院タイル（全国最新写真）</a> | 国土交通省 PLATEAU' } },
    layers: [{ id: "gsi", type: "raster", source: "gsi" },
             { id: "photo", type: "raster", source: "photo", layout: { visibility: "none" } }] },
  center: [137.73, 34.71], zoom: 12, maxPitch: 70, hash: true,
});
map.addControl(new maplibregl.NavigationControl());

const AGE = ["coalesce", ["get", "age"], -1];  // a few sections have no decision year
function ageColor() {
  return ["case", [">=", AGE, 70], css("--age70"), [">=", AGE, 50], css("--age50"),
    [">=", AGE, 30], css("--age30"), css("--age0")];
}
async function getJSON(u) { try { const r = await fetch(u); return r.ok ? r.json() : null; } catch { return null; } }

// --- geometry helpers (lon/lat, small distances) ---
function inRing(pt, ring) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i], [xj, yj] = ring[j];
    if (((yi > pt[1]) !== (yj > pt[1])) && pt[0] < (xj - xi) * (pt[1] - yi) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}
function polys(g) { return !g ? [] : g.type === "Polygon" ? [g.coordinates] : g.type === "MultiPolygon" ? g.coordinates : []; }
function contains(g, pt) { return polys(g).some(p => inRing(pt, p[0]) && !p.slice(1).some(h => inRing(pt, h))); }
function metres(a, b) {
  const k = Math.PI / 180, x = (b[0] - a[0]) * Math.cos((a[1] + b[1]) / 2 * k) * 6371000 * k, y = (b[1] - a[1]) * 6371000 * k;
  return Math.hypot(x, y);
}
function distToSeg(p, a, b) {
  const k = Math.cos(p[1] * Math.PI / 180), ax = (a[0] - p[0]) * k, ay = a[1] - p[1], bx = (b[0] - p[0]) * k, by = b[1] - p[1];
  const dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy;
  const t = L ? Math.max(0, Math.min(1, -(ax * dx + ay * dy) / L)) : 0;
  return metres(p, [p[0] + (ax + t * dx) / k, p[1] + ay + t * dy]);
}
function distTo(g, pt) {
  let d = Infinity;
  for (const p of polys(g)) for (const ring of p) for (let i = 1; i < ring.length; i++) d = Math.min(d, distToSeg(pt, ring[i - 1], ring[i]));
  return d;
}
function boundsOf(g) {
  const b = new maplibregl.LngLatBounds();
  const walk = c => typeof c[0] === "number" ? b.extend(c) : c.forEach(walk);
  walk(g.coordinates);
  return b;
}
function centreOf(g) { const b = boundsOf(g).getCenter(); return [b.lng, b.lat]; }

let DATA = null, marker = null;

function permitHTML(meta) {
  const w = who(meta);
  const name = LANG === "en" && meta.permit_name_en ? `${esc(meta.permit_name_en)} (${esc(meta.permit_name)})` : esc(meta.permit_name);
  const contact = LANG === "en" && meta.contact_en ? meta.contact_en : meta.contact;
  return `<b>${T.permitHead}</b> ${esc(T.permitWho(w))}
    <ul><li>${esc(T.storeys(meta.max_storeys, meta.max_height, w))}</li><li>${T.noBasement}</li><li>${T.structure}</li></ul>
    ${T.moveLine}<br>
    ${T.source}: <a href="${esc(meta.permit_url)}" target="_blank" rel="noopener">${name}</a><br>
    ${T.contact}: ${esc(contact)}`;
}

// One building: what it is, how much is inside the line, whether it fits the Article 53 limits, who lives there.
function buildingHTML(b, head) {
  const m = DATA.meta, road = DATA.byId[b.road_id] || {};
  const route = DATA.routeOf[b.road_id] || road;
  const size = [T.bStoreys(b.storeys, b.storeys_est), b.h ? T.bHeight(b.h) : ""].filter(Boolean).join("、".replace("、", LANG === "en" ? ", " : "、"));
  return `<b>${esc(head)}</b><br>
    ${esc(T.bUse(useLabel(b.usage_label)))} · ${esc(size)}<br>
    ${esc(T.bInside(b.overlap_pct))}<br>
    ${esc((b.permit_class === true || b.permit_class === "true" ? T.bFits : T.bOver)(m.max_storeys, m.max_height))}<br>
    ${b.est_residents > 0 ? esc(T.bRes(people(b.est_residents))) : esc(T.bResNone)}<br>
    ${road.gml_id ? `${T.bRoad(label(road), esc(T.decided(road.year, T.years(road.age, isExact(road)))))}<br>
    ${esc(T.outlookLine(outlookText(route)))}` : ""}`;
}

function check(lngLat, title) {
  if (!DATA) return;
  const pt = [lngLat.lng, lngLat.lat];
  if (marker) marker.remove();
  marker = new maplibregl.Marker({ color: css("--accent") }).setLngLat(pt).addTo(map);
  const hits = DATA.planned.features.filter(f => contains(f.geometry, pt));
  const el = $("result");
  const where = title ? `<div class="muted">${esc(title)}</div>` : "";
  if (hits.length) {
    const p = hits[0].properties;
    const r = DATA.routeOf[p.gml_id] || p;
    const b = DATA.bldg ? DATA.bldg.features.find(f => contains(f.geometry, pt)) : null;
    el.innerHTML = `<div class="card in">${where}<b class="t">${T.inside}</b><br>
      <b>${label(p)}</b> (${esc(T.width(fmt(p.width_m)))})<br>
      ${esc(T.decided(p.year, T.years(p.age, isExact(p))))}${LANG === "en" ? ", " : "、"}${esc(T.builtEst(p.built_pct))}<br>
      ${esc(T.outlookLine(outlookText(r)))}<br>
      ${esc(T.routeLine(fmt(r.bldg_on_line ?? p.bldg_on_line), people(r.residents ?? p.residents)))}
      ${p.on_hold_m ? `<br><span class="tag">${T.onHoldTag}</span> ${esc(T.onHold(fmt(p.on_hold_m)))}` : ""}
      ${b ? `<hr class="sep"><div class="bcard">${buildingHTML(b.properties, T.bHere)}</div>` : ""}
      <hr class="sep">${permitHTML(DATA.meta)}
      <div class="muted mt8">${T.pointNote}</div></div>`;
    return;
  }
  let best = null, bd = Infinity;
  for (const f of DATA.planned.features) { const d = distTo(f.geometry, pt); if (d < bd) { bd = d; best = f; } }
  const near = best && bd <= 50;
  el.innerHTML = `<div class="card out">${where}<b class="t">${T.outside}</b><br>
    ${near ? T.near(`<b>${label(best.properties)}</b>`, Math.round(bd)) : best ? T.nearest(label(best.properties), fmt(Math.round(bd))) : ""}
    <div class="muted mt8">${T.coverage}</div></div>`;
}

$("search").onsubmit = async e => {
  e.preventDefault();
  const q = $("q").value.trim();
  if (!q) return;
  const el = $("result");
  el.innerHTML = `<div class="card">${T.searching}</div>`;
  const city = DATA?.meta?.city || "";
  const r = await getJSON("https://msearch.gsi.go.jp/address-search/AddressSearch?q=" + encodeURIComponent(q.includes(city) ? q : city + q));
  const b = DATA?.meta?.bounds;
  const hit = (r || []).find(x => { const [lo, la] = x.geometry.coordinates; return !b || (lo >= b[0] - .05 && lo <= b[2] + .05 && la >= b[1] - .05 && la <= b[3] + .05); });
  if (!hit) { el.innerHTML = `<div class="card">${T.notFound}</div>`; return; }
  const [lo, la] = hit.geometry.coordinates;
  map.flyTo({ center: [lo, la], zoom: 17 });
  check({ lng: lo, lat: la }, hit.properties.title);
};

getJSON("data/cities.json").then(list => {
  const sel = $("city");
  (list || [{ code, name: code }]).forEach(c => sel.add(new Option(LANG === "en" ? (c.name_en || c.name) : c.name, c.code, false, c.code === code)));
  sel.onchange = () => { const p = new URLSearchParams({ city: sel.value }); if (LANG === "en") p.set("lang", "en"); location.href = "?" + p; };
});

const dataP = Promise.all([
  getJSON(base + "meta.json"), getJSON(base + "planned.geojson"), getJSON(base + "ghost.geojson"),
  getJSON(base + "bldg.geojson"), getJSON(base + "routes.json")]);
const whenStyle = () => new Promise(res => map.isStyleLoaded() ? res() : map.once("style.load", res));

Promise.all([dataP, whenStyle()]).then(([[meta, planned, ghost, bldg, routes]]) => {
  if (!planned || !meta) { $("sub").textContent = T.noData(code); return; }
  const f = planned.features.map(x => x.properties);
  const byId = Object.fromEntries(f.map(p => [p.gml_id, p]));
  const routeOf = {};
  (routes || []).forEach(r => r.gml_ids.forEach(id => { routeOf[id] = r; }));
  DATA = { meta, planned, bldg, routes, byId, routeOf,
    centres: planned.features.map(x => [...centreOf(x.geometry), x.properties.zg ?? meta.z_city ?? 0]) };
  $("sub").textContent = T.plateau(meta.plateau_year);
  if (meta.example) $("q").placeholder = T.placeholder(meta.example);
  if (!initialHash) map.fitBounds(openingBounds(meta, bldg), { padding: 30, duration: 0 });

  map.addSource("planned", { type: "geojson", data: planned });
  map.addLayer({ id: "planned", type: "fill", source: "planned", paint: { "fill-color": ageColor(), "fill-opacity": 0.75 } });
  map.addLayer({ id: "planned-line", type: "line", source: "planned", paint: { "line-color": ageColor(), "line-width": 1 } });
  if (ghost) {
    map.addSource("ghost", { type: "geojson", data: ghost });
    map.addLayer({ id: "ghost", type: "fill-extrusion", source: "ghost",
      paint: { "fill-extrusion-color": css("--ghost"), "fill-extrusion-height": 8, "fill-extrusion-opacity": 0.55 } });
  }
  if (bldg) {
    map.addSource("bldg", { type: "geojson", data: bldg });
    map.addLayer({ id: "bldg", type: "fill-extrusion", source: "bldg",
      paint: { "fill-extrusion-color": css("--bldg"), "fill-extrusion-height": ["coalesce", ["get", "h"], 6], "fill-extrusion-opacity": 0.9 } });
  }

  const nbOld = bldg ? bldg.features.filter(b => (byId[b.properties.road_id] || {}).age >= 70).length : null;
  const late = (routes || []).filter(r => r.outlook === "after" || r.outlook === "never").length;
  $("stats").innerHTML = [fmt(f.length), fmt(f.filter(p => p.age >= 70).length), fmt(meta.buildings), fmt(nbOld),
    fmt(meta.residents_on_line), fmt(late)]
    .map((v, i) => `<div class="stat"><b>${v}</b><span>${T.stats[i]}</span></div>`).join("");
  $("buildRes").textContent = T.buildRes(fmt(meta.buildings), fmt(meta.residents_on_line));

  // route table, sortable; routes.json comes oldest first
  const list = routes || f;
  const lateRank = p => ({ never: 9999, after: 9000, year: p.finish_year, done: 0 }[p.outlook] ?? -1);
  const sorters = {
    people: (a, b) => (b.residents || 0) - (a.residents || 0),
    bldg: (a, b) => (b.bldg_on_line || 0) - (a.bldg_on_line || 0),
    late: (a, b) => lateRank(b) - lateRank(a) || (a.year || 9999) - (b.year || 9999),
  };
  const rowOf = p => {
    const tr = document.createElement("tr"); tr.className = "r"; tr.tabIndex = 0;
    const top = p.route_no || p.route_name || T.unknown, second = p.route_no && p.route_name ? p.route_name : "";
    tr.innerHTML = `<td>${esc(top)}${second ? `<small>${esc(second)}</small>` : ""}${p.on_hold_m ? `<span class="tag">${T.onHoldTag}</span>` : ""}</td>
      <td>${p.year ?? T.unknown}<small>${p.age != null ? esc(T.years(p.age, isExact(p))) : T.unknown}</small></td>
      <td>${p.built_pct ?? T.unknown}%<div class="bar"><i></i></div></td>
      <td>${p.bldg_on_line ?? 0}${p.residents ? `<small>${LANG === "en" ? "~" : "約"}${people(p.residents)}${LANG === "en" ? " ppl" : "人"}</small>` : ""}</td>
      <td class="${p.outlook === "after" || p.outlook === "never" ? "late" : ""}">${esc(outlookShort(p))}</td>`;
    tr.querySelector(".bar i").style.width = `${p.built_pct ?? 0}%`;
    const go = () => focusRoute(p);
    tr.onclick = go;
    tr.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } };
    return tr;
  };
  const renderRows = () => {
    const by = sorters[$("sort").value];
    $("rows").replaceChildren(...(by ? [...list].sort(by) : list).slice(0, 150).map(rowOf));
  };
  $("sort").onchange = renderRows;
  renderRows();

  // quick picks: old (30+ years) unfinished (under 80% built) routes with the most residents on the line, shown in 3D
  const picks = (routes || []).filter(r => r.built_pct < 80 && r.age >= 30 && r.residents >= 1).sort((a, b) => b.residents - a.residents).slice(0, 3);
  if (picks.length) {
    $("pickrow").replaceChildren(...picks.map(r => {
      const b = document.createElement("button"); b.type = "button"; b.className = "pick";
      b.innerHTML = `<span>${esc(r.route_name || r.route_no || T.unnamed)}</span><small>${esc(T.pickPeople(people(r.residents)))} · ${esc(T.years(r.age, isExact(r)))}</small>`;
      b.onclick = () => showRoute3D(r);
      return b;
    }));
    $("picks").hidden = false;
  }

  const reviewLabel = LANG === "en" ? `<a href="${esc(meta.review_url)}" target="_blank" rel="noopener">${esc(meta.review_label_en || T.checkLabel)}</a>`
    : `<a href="${esc(meta.review_url)}" target="_blank" rel="noopener">${esc(meta.review_label)}（${meta.official_year}年）</a>`;
  $("method").innerHTML = T.method(meta, meta.validation, reviewLabel);

  map.on("click", e => {
    const hb = bldg ? map.queryRenderedFeatures(e.point, { layers: ["bldg"] })[0] : null;
    const hit = map.queryRenderedFeatures(e.point, { layers: ["planned"] })[0];
    check(e.lngLat);
    if (hb) {
      new maplibregl.Popup().setLngLat(e.lngLat).setHTML(buildingHTML(hb.properties, T.bHead)).addTo(map);
      return;
    }
    if (!hit) return;
    const p = hit.properties;
    const r = routeOf[p.gml_id] || p;
    new maplibregl.Popup().setLngLat(e.lngLat).setHTML(
      `<b>${label(p)}</b><br>${esc(T.popDecided(p.year, T.years(p.age, isExact(p))))}<br>` +
      `${esc(T.popWidth(fmt(p.width_m), fmt(p.length_m)))}<br>` +
      `${esc(T.popBuilt(p.built_pct, p.area_pct))}` +
      `${p.official_pct != null && p.official_pct !== "" && p.official_pct !== "null" ? `<br>${esc(T.popOfficial(DATA.meta.official_year, p.official_pct))}` : ""}<br>` +
      `${esc(T.popBldg(p.bldg_on_line, people(p.residents)))}<br>` +
      `${esc(T.outlookLine(outlookText(r)))}` +
      (p.on_hold_m && p.on_hold_m !== "null" ? `<br><span class="tag">${esc(T.popOnHold(fmt(p.on_hold_m)))}</span>` : "") +
      `<br><span class="muted">${p.start_loc && p.start_loc !== "null" ? esc(p.start_loc) : ""} ${p.end_loc && p.end_loc !== "null" ? "〜 " + esc(p.end_loc) : ""}${p.first_notice && p.first_notice !== "null" ? "<br>" + T.popFirst + ": " + esc(p.first_notice) : ""}</span>`
    ).addTo(map);
  });
  for (const id of ["planned", "bldg"]) {
    if (!map.getLayer(id)) continue;
    map.on("mouseenter", id, () => map.getCanvas().style.cursor = "pointer");
    map.on("mouseleave", id, () => map.getCanvas().style.cursor = "");
  }

  $("old").onchange = applyFill;
  applyFill();

  // ?route=3・3・8 zooms to a route, ?base=photo starts on the aerial photo
  const rq = params.get("route");
  if (rq) {
    const k = rq.normalize("NFKC").replace(/[･・.\s]/g, "");
    const feats = planned.features.filter(x => String(x.properties.route_no).normalize("NFKC").replace(/[･・.\s]/g, "") === k);
    if (feats.length) focusRoute({ gml_ids: feats.map(x => x.properties.gml_id) }, !initialHash, 0);
  }
  if (params.get("base") === "photo") setBase(true);

  // shareable lookups: ?q=住所 and ?at=lat,lon
  const q0 = params.get("q");
  if (q0) { $("q").value = q0; $("search").requestSubmit(); }
  const at = (params.get("at") || "").split(",").map(Number);
  if (at.length === 2 && at.every(Number.isFinite)) { map.jumpTo({ center: [at[1], at[0]], zoom: Math.max(map.getZoom(), 17) }); check({ lng: at[1], lat: at[0] }); }

  // ?view=3d, ?build=0..100, ?real=1
  const b0 = Number(params.get("build"));
  if (params.get("view") === "3d" || b0 > 0) set3D(true, !!initialHash);
  if (b0 > 0) { $("build").value = String(Math.min(100, b0)); applyBuild(); }
  if (params.get("real") === "1") setReal(true);
});

// Open on where the buildings inside the lines stand (5th to 95th percentile), not on the whole municipality.
function openingBounds(meta, bldg) {
  const pts = (bldg?.features || []).map(x => polys(x.geometry)[0]?.[0]?.[0]).filter(Boolean);
  if (pts.length < 20) return [[meta.bounds[0], meta.bounds[1]], [meta.bounds[2], meta.bounds[3]]];
  const q = (a, t) => a[Math.round(t * (a.length - 1))];
  const xs = pts.map(p => p[0]).sort((a, b) => a - b), ys = pts.map(p => p[1]).sort((a, b) => a - b);
  return [[q(xs, 0.05), q(ys, 0.05)], [q(xs, 0.95), q(ys, 0.95)]];
}

// Outline one route in cyan and, unless told not to, fit the map to it.
function focusRoute(r, move = true, duration) {
  const ids = r.gml_ids || [r.gml_id];
  const filter = ["in", ["get", "gml_id"], ["literal", ids]];
  if (map.getLayer("focus")) map.setFilter("focus", filter);
  else map.addLayer({ id: "focus", type: "line", source: "planned", filter, paint: { "line-color": "#00b8d4", "line-width": 4 } });
  if (!move) return;
  const set = new Set(ids), b = new maplibregl.LngLatBounds();
  DATA.planned.features.forEach(x => { if (set.has(x.properties.gml_id)) b.extend(boundsOf(x.geometry)); });
  if (!b.isEmpty()) map.fitBounds(b, { padding: 60, maxZoom: 17, ...(duration != null ? { duration } : {}) });
}

// A pick: fly in 3D to where the route's buildings stand closest together.
function showRoute3D(r) {
  focusRoute(r, false);
  const ids = new Set(r.gml_ids);
  const pts = (DATA.bldg?.features || []).filter(x => ids.has(x.properties.road_id)).map(x => centreOf(x.geometry));
  if (!pts.length) { focusRoute(r); return; }
  let best = pts[0], bn = -1;
  for (const p of pts) {
    let n = 0;
    for (const o of pts) if (metres(p, o) < 150) n++;
    if (n > bn) { bn = n; best = p; }
  }
  loadContext();
  map.flyTo({ center: best, zoom: 16.6, pitch: 60, bearing: -25 });
}

const press = (id, on) => $(id).setAttribute("aria-pressed", on ? "true" : "false");

function applyFill() {
  if (!map.getLayer("planned")) return;
  const photo = !!$("base").dataset.photo;
  map.setPaintProperty("planned", "fill-opacity", photo ? 0.15 : $("old").checked ? ["case", [">=", AGE, 70], 0.85, 0.25] : 0.75);
}

function setBase(photo) {
  map.setLayoutProperty("photo", "visibility", photo ? "visible" : "none");
  map.setLayoutProperty("gsi", "visibility", photo ? "none" : "visible");
  press("base", photo);
  $("base").dataset.photo = photo ? "1" : "";
  if (map.getLayer("planned")) {
    applyFill();
    map.setPaintProperty("planned-line", "line-width", photo ? 2.5 : 1);
    map.setPaintProperty("planned-line", "line-color", photo ? css("--focus-line") : ageColor());
  }
}
$("base").onclick = () => setBase(!$("base").dataset.photo);

// --- 3D: grey context buildings around the unbuilt parts, loaded the first time 3D is used ---
let ctxLoading = null;
function loadContext() {
  if (ctxLoading) return ctxLoading;
  ctxLoading = getJSON(base + "context.geojson").then(ctx => {
    if (!ctx || map.getSource("context")) return;
    map.addSource("context", { type: "geojson", data: ctx });
    map.addLayer({ id: "context", type: "fill-extrusion", source: "context",
      layout: { visibility: real ? "none" : "visible" },
      paint: { "fill-extrusion-color": css("--ctx"), "fill-extrusion-height": ["coalesce", ["get", "h"], 6], "fill-extrusion-opacity": 0.8 } },
      map.getLayer("ghost") ? "ghost" : map.getLayer("bldg") ? "bldg" : undefined);
    $("lgCtx").hidden = false;
  });
  return ctxLoading;
}
function set3D(on, keepView) {
  if (on) loadContext();
  if (!keepView) map.easeTo({ pitch: on ? 60 : 0, bearing: on ? -20 : 0, zoom: on ? Math.max(map.getZoom(), 15.5) : map.getZoom() });
  press("pitch", on);
}
$("pitch").onclick = () => set3D(map.getPitch() <= 10);
map.on("pitchend", () => { const on = map.getPitch() > 10; if (on) loadContext(); press("pitch", on); });

// --- "if the road is built": red buildings sink, the unbuilt part becomes flat road ---
function applyBuild() {
  const t = Number($("build").value) / 100;
  $("buildOut").textContent = `${Math.round(t * 100)}%`;
  if (map.getLayer("bldg")) {
    map.setPaintProperty("bldg", "fill-extrusion-height", ["*", ["coalesce", ["get", "h"], 6], 1 - t]);
    map.setPaintProperty("bldg", "fill-extrusion-opacity", real ? 0.6 * (1 - t) + 0.05 : 0.9 * (1 - t) + 0.05);
  }
  if (map.getLayer("ghost")) {
    map.setPaintProperty("ghost", "fill-extrusion-height", 8 * (1 - t) + 0.4 * t);
    map.setPaintProperty("ghost", "fill-extrusion-color", t > 0.5 ? css("--road") : css("--ghost"));
    map.setPaintProperty("ghost", "fill-extrusion-opacity", 0.55 + 0.4 * t);
  }
  $("buildRes").hidden = t < 1;
}
$("build").oninput = () => {
  if (map.getPitch() <= 10) set3D(true);
  applyBuild();
};

// --- real 3D: textured PLATEAU LOD2 tiles through deck.gl, loaded only on request ---
let real = false, overlay = null;
function loadScript(src, sri) {
  return new Promise((res, rej) => {
    const s = document.createElement("script");
    s.src = src; s.integrity = sri; s.crossOrigin = "anonymous"; s.onload = res; s.onerror = rej;
    document.head.appendChild(s);
  });
}
// PLATEAU 3D Tiles carry ellipsoid heights; MapLibre's ground is 0. Lower each tile by geoid + local ground height.
function groundAt(lon, lat) {
  const k = Math.cos(lat * Math.PI / 180);
  let best = DATA.meta.z_city ?? 0, bd = Infinity;
  for (const [x, y, z] of DATA.centres) { const d = ((x - lon) * k) ** 2 + (y - lat) ** 2; if (d < bd) { bd = d; best = z; } }
  return best;
}
const lowered = new WeakSet();
function tileLayers(visible) {
  return (DATA.meta.tiles3d || []).map((t, i) => new deck.Tile3DLayer({
    id: "plateau" + i, data: t.url, visible,
    // loaders.gl cannot yet decode EXT_mesh_features on Draco-compressed PLATEAU tiles: skip the feature tables
    loadOptions: { gltf: { excludeExtensions: { EXT_mesh_features: false, EXT_structural_metadata: false } } },
    onTileLoad: tile => {
      // deck.gl's tile objects are sealed, so remember lowered tiles in a WeakSet instead of tagging them
      const o = tile.content && tile.content.cartographicOrigin;
      if (o && !lowered.has(o)) { o.z = o.z - ((DATA.meta.geoid_m || 0) + groundAt(o.x, o.y)); lowered.add(o); }
    },
  }));
}
async function setReal(on) {
  if (!DATA) return;
  const btn = $("real");
  if (on && !window.deck) {
    btn.disabled = true; btn.textContent = T.loading3d;
    try { await loadScript(DECK.src, DECK.sri); } catch { btn.disabled = false; btn.textContent = T.real3d; $("realNote").textContent = T.real3dFail; $("realNote").hidden = false; return; }
    btn.disabled = false;
  }
  real = on;
  if (on && !overlay) { overlay = new deck.MapboxOverlay({ interleaved: true, layers: tileLayers(true) }); map.addControl(overlay); }
  else if (overlay) overlay.setProps({ layers: tileLayers(on) });
  for (const id of ["ghost", "context"]) if (map.getLayer(id)) map.setLayoutProperty(id, "visibility", on ? "none" : "visible");
  if (map.getLayer("bldg")) map.setPaintProperty("bldg", "fill-extrusion-height", on ? ["+", ["coalesce", ["get", "h"], 6], 0.6] : ["coalesce", ["get", "h"], 6]);
  applyBuild();
  btn.textContent = T.real3d; press("real", on);
  $("realNote").textContent = T.real3dNote; $("realNote").hidden = !on;
  if (on && (map.getPitch() < 30 || map.getZoom() < 15.5)) map.easeTo({ pitch: 60, bearing: -20, zoom: Math.max(map.getZoom(), 16) });
}
$("real").onclick = () => setReal(!real);
