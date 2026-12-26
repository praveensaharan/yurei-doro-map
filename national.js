"use strict";
// 幽霊道路マップ: national table of planned-road ages (data/national.json). Moved out of national.html for the CSP.
const params = new URLSearchParams(location.search);
const LANG = params.get("lang") === "en" ? "en" : "ja";
const T = {
  ja: {
    back: "地図に戻る", title: "全国の幽霊道路",
    intro: "都市計画道路は、決定してから何年たっているのか。国土交通省の3D都市モデル（PLATEAU）のうち、都市計画決定情報に交通施設がある都市の計画道路を、すべて集計しました。",
    chartHead: "決定した年代別の計画道路", chartNote: "区間数（3D都市モデルの地物数）。変更日しか分からない区間は、その変更年で数えています（実際の決定はそれより前）。グラフにカーソルを当てると数が出ます。",
    tableHead: "都市別", tableNote: "見出しをクリックすると並べ替えます。「決定からの年数」は最低年数の中央値です。",
    thPref: "都道府県", thCity: "都市", thFeat: "区間", thAge: "決定からの年数", th50: "50年以上", th70: "70年以上", thOld: "最も古い決定", thMap: "地図",
    method: "方法：当初決定年度がある場合はそれを使い、なければ効力発生日（種類が「決定」のとき）を使います。「変更」しか分からない区間は、決定年がその日より前と分かるだけなので、年数は最低値です。戦災復興院の告示番号がある区間は1948年以前としました。日付が 0001-01-01 のものや、告示した機関と日付が合わないものは除いています。出典：国土交通省の3D都市モデル（都市計画決定情報モデル）と、国土交通省の都市計画決定情報の全国データ（令和7年度）。アーバンデータチャレンジ2026 応募作品。",
    tiles: ["収録都市", "計画道路の区間", "決定から50年以上", "決定から80年以上の路線"],
    gap: (g, s, f) => `<b>国のデータには決定日がほとんど入っていません。</b> 国土交通省「都市計画決定GISデータ（令和7年度）」は全国 ${f(g.layers)} 自治体、${f(g.features)} 本の計画道路を収録していますが、当初決定日（INDate）が入っているのは <b>${g.layers_with_indate} 自治体（区間の ${(g.feature_share_with_indate * 100).toFixed(1)}%）</b>だけです。東京都で計画道路が入っているのは町田市だけでした。このページの年数は、決定日を持つ PLATEAU の都市計画決定情報（${f(s.cities)} 都市）から計算しています。`,
    decade: d => `${d}年代`, decadeShort: d => `${String(d).slice(2)}年代`, sections: n => `${n} 区間`,
    cap: (d, n, old) => `最多は ${d}年代（${n} 区間）。1940年代以前の区間は ${old}。`,
    ageCell: a => `${a}年以上`, mapLink: "地図", failed: "データを読み込めませんでした。時間をおいて再読み込みしてください。", unknown: "不明",
    chartLabel: "決定した年代別の計画道路の区間数",
  },
  en: {
    back: "Back to the map", title: "Ghost roads across Japan",
    intro: "How long ago were Japan's planned roads decided? We counted every planned road in the cities whose PLATEAU urban-planning data includes transport facilities.",
    chartHead: "Planned roads by decade of decision", chartNote: "Counts are PLATEAU features (road sections). Sections known only by a later amendment are counted in that year, so the real decision is earlier. Hover a column for its count.",
    tableHead: "By city", tableNote: "Click a heading to sort. “Years since decision” is the median minimum age. City names are in Japanese.",
    thPref: "Prefecture", thCity: "City", thFeat: "Sections", thAge: "Years since decision", th50: "50+ years", th70: "70+ years", thOld: "Oldest decision", thMap: "Map",
    method: "Method: we use the original decision fiscal year where the city recorded it, otherwise the effective date when its type is “decision”. Where only an amendment date is known, the decision is earlier, so the age is a minimum. Sections carrying a War Damage Reconstruction Board notice are dated 1948 or earlier. Dates of 0001-01-01, and dates that contradict the issuing ministry, are left out. Sources: MLIT Project PLATEAU (urban planning model) and MLIT urban-planning GIS data (FY2025). An Urban Data Challenge 2026 entry.",
    tiles: ["cities covered", "planned road sections", "decided 50+ years ago", "routes decided 80+ years ago"],
    gap: (g, s, f) => `<b>The national data barely records when roads were decided.</b> MLIT's urban-planning GIS data (FY2025) holds ${f(g.features)} planned-road lines from ${f(g.layers)} municipalities, but only <b>${g.layers_with_indate} municipalities (${(g.feature_share_with_indate * 100).toFixed(1)}% of lines)</b> carry a decision date. In Tokyo, only Machida has planned roads in it at all. The ages on this page come from PLATEAU's urban-planning data for ${f(s.cities)} cities, which does carry dates.`,
    decade: d => `${d}s`, decadeShort: d => `’${String(d).slice(2)}`, sections: n => `${n} sections`,
    cap: (d, n, old) => `The busiest decade is the ${d}s (${n} sections). Sections from the 1940s or earlier: ${old}.`,
    ageCell: a => `${a}+ yrs`, mapLink: "Map", failed: "The data could not be loaded. Please reload in a moment.", unknown: "n/a",
    chartLabel: "Planned road sections by decade of decision",
  },
}[LANG];

document.documentElement.lang = LANG;
if (LANG === "en") document.title = "Ghost roads across Japan";
document.querySelectorAll("[data-t]").forEach(el => { const v = T[el.dataset.t]; if (typeof v === "string") el.textContent = v; });
const q = s => document.getElementById(s);
q("back").href = LANG === "en" ? "map.html?lang=en" : "map.html";
q("lang").href = LANG === "en" ? "national.html" : "national.html?lang=en";
q("lang").textContent = LANG === "en" ? "日本語" : "English";
q("lang").hreflang = LANG === "en" ? "ja" : "en";

const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const fmt = n => n == null ? T.unknown : Number(n).toLocaleString(LANG === "en" ? "en-US" : "ja-JP");
const pct = x => x == null ? T.unknown : Math.round(x * 100) + "%";
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

fetch("data/national.json").then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => {
  const s = d.summary, g = d.mlit_gap;
  q("tiles").innerHTML = [fmt(s.cities), fmt(s.features), pct(s.p50), fmt(s.routes_80)]
    .map((v, i) => `<div class="tile"><div class="label">${T.tiles[i]}</div><div class="value">${v}</div></div>`).join("");
  q("gap").innerHTML = T.gap(g, s, fmt);
  drawChart(d.decades);
  let t; addEventListener("resize", () => { clearTimeout(t); t = setTimeout(() => {
    q("chart").querySelectorAll("svg,.cap").forEach(x => x.remove()); drawChart(d.decades); }, 150); });
  table(d.cities);
}).catch(() => { q("tiles").innerHTML = `<p class="error">${T.failed}</p>`; });

function drawChart(rows) {
  const el0 = q("chart");
  const W = Math.max(300, el0.clientWidth - 32), H = W < 500 ? 220 : 260, m = { t: 24, r: 8, b: 28, l: 44 };
  const iw = W - m.l - m.r, ih = H - m.t - m.b;
  const max = Math.max(...rows.map(r => r.features));
  const top = Math.ceil(max / 500) * 500;
  const band = iw / rows.length, bw = Math.min(24, band * 0.6);
  const y = v => m.t + ih - v / top * ih;
  let svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${T.chartLabel}">`;
  for (let v = 0; v <= top; v += 500) {
    svg += `<line x1="${m.l}" x2="${W - m.r}" y1="${y(v)}" y2="${y(v)}" stroke="${css("--grid")}" stroke-width="1"/>`;
    svg += `<text x="${m.l - 6}" y="${y(v) + 4}" text-anchor="end">${fmt(v)}</text>`;
  }
  rows.forEach((r, i) => {
    const cx = m.l + band * i + band / 2, x = cx - bw / 2, h = r.features / top * ih, yy = m.t + ih - h, rr = Math.min(4, h);
    const path = `M${x},${m.t + ih} V${yy + rr} Q${x},${yy} ${x + rr},${yy} H${x + bw - rr} Q${x + bw},${yy} ${x + bw},${yy + rr} V${m.t + ih} Z`;
    svg += `<path d="${path}" fill="${css("--bar")}"/>`;
    svg += `<rect class="hit" x="${m.l + band * i}" y="${m.t}" width="${band}" height="${ih}" fill="transparent" data-i="${i}"/>`;
    if (band >= 52 || i % 2 === 0) svg += `<text x="${cx}" y="${H - 8}" text-anchor="middle">${band >= 52 ? T.decade(r.decade) : T.decadeShort(r.decade)}</text>`;
    if (r.features === max) svg += `<text class="val" x="${cx}" y="${yy - 6}" text-anchor="middle">${fmt(r.features)}</text>`;
  });
  svg += `</svg>`;
  const tip = q("tip");
  el0.insertAdjacentHTML("beforeend", svg);
  const peak = rows.find(r => r.features === max).decade;
  el0.insertAdjacentHTML("beforeend", `<div class="cap">${T.cap(peak, fmt(max), fmt(rows.filter(r => r.decade < 1950).reduce((a, r) => a + r.features, 0)))}</div>`);
  el0.querySelectorAll(".hit").forEach(h => {
    h.addEventListener("mousemove", e => {
      const r = rows[+h.dataset.i], b = el0.getBoundingClientRect();
      tip.style.display = "block"; tip.innerHTML = `<b>${T.decade(r.decade)}</b> ${T.sections(fmt(r.features))}`;
      tip.style.left = Math.min(e.clientX - b.left + 12, b.width - 140) + "px"; tip.style.top = (e.clientY - b.top - 30) + "px";
    });
    h.addEventListener("mouseleave", () => tip.style.display = "none");
  });
}

function table(rows) {
  const tb = document.querySelector("#tbl tbody");
  const meter = x => `<div class="cell"><div class="meter" title="${pct(x)}"><i data-w="${Math.round((x || 0) * 100)}"></i></div>${pct(x)}</div>`;
  const fill = () => tb.querySelectorAll("i[data-w]").forEach(i => { i.style.width = i.dataset.w + "%"; });
  const paint = list => tb.innerHTML = list.map(c => `<tr>
    <td>${esc(c.pref)}</td><td>${esc(c.city)}</td><td class="num">${fmt(c.features)}</td>
    <td class="num">${c.median_age == null ? T.unknown : T.ageCell(c.median_age)}</td><td>${meter(c.p50)}</td><td>${meter(c.p70)}</td>
    <td class="num">${c.oldest ?? T.unknown}</td><td>${c.map ? `<a href="map.html?city=${esc(c.code)}${LANG === "en" ? "&lang=en" : ""}">${T.mapLink}</a>` : ""}</td></tr>`).join("");
  const render = list => { paint(list); fill(); };
  let key = "p70", dir = -1;
  render(rows);
  const sortBy = th => {
    const k = th.dataset.k; dir = k === key ? -dir : (["pref", "city", "oldest"].includes(k) ? 1 : -1); key = k;
    document.querySelectorAll("#tbl th").forEach(x => x.removeAttribute("aria-sort"));
    th.setAttribute("aria-sort", dir > 0 ? "ascending" : "descending");
    render([...rows].sort((a, b) => {
      const va = a[k] ?? (dir > 0 ? Infinity : -Infinity), vb = b[k] ?? (dir > 0 ? Infinity : -Infinity);
      return (typeof va === "string" ? va.localeCompare(vb, "ja") : va - vb) * dir;
    }));
  };
  document.querySelectorAll("#tbl th").forEach(th => {
    th.onclick = () => sortBy(th);
    th.onkeydown = e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); sortBy(th); } };
  });
}
