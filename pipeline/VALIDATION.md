# Validation: rebuilt pipeline vs. first published data

The first version's processing code was not kept. `python -m pipeline.run` rebuilds every file in `data/` and
`download/` from the PLATEAU CityGML archives and the 2020 census. This compares its output with the first
published files (read from git, commit a0bf728) and, where a city publishes its own table, with that table.

Rules the rebuilt run uses (pipeline/config/params.json):

- Built share: a cross-section every 10 m along the plan's centreline counts as built when existing road surface (PLATEAU tran) covers at least 67% of it. Built = 80% or more, partly = 30% or more.
- Unbuilt part ('ghost'): the plan minus road surface, with strips narrower than 4 m removed.
- Building on the line: at least 20% of its footprint stands in the unbuilt part. This is the first
  version's rule, worked out from its output; Taito reproduces the same 239 buildings.
- Article 53 limits: storeys (unknown storeys estimated at 3.0 m each), plus height in Tokyo, and no basement.
- Residents: 2020 census population of each 250 m mesh, shared among its buildings by residential floor area.
  An estimate for planning, not a count.

## 台東区（東京都, 13106）

| Figure | First version | Rebuilt |
|---|---:|---:|
| Planned-road features | 31 | 31 |
| Routes | 29 | 29 |
| Routes under 80% built (estimate) | 1 | 1 |
| Unbuilt-part ('ghost') features | 13 | 12 |
| Buildings on the line | 239 | 239 |
| of them within the Article 53 limits | 173 | 173 |
| Residents on the line (estimate, new) | – | 393 |
| of them on routes under 80% built (new) | – | 259 |
| Grey background buildings for 3D (new) | – | 1,751 |

Per planned-road feature (matched by PLATEAU gml_id):

- Features in both: 31 (only first version: 0, only rebuilt: 0).
- Same decision year: 31 / 31 (100%); same width: 31 / 31 (100%); same length: 31 / 31 (100%); same first notice: 31 / 31 (100%); same route number: 31 / 31 (100%).
- Built share (cross-sections): same class (built / partly / unbuilt) 31 / 31 (100%); within 10 points 31 / 31 (100%); correlation 0.973.

Buildings on the line (matched by PLATEAU building gml_id):

- In both: 238; only first version: 1; only rebuilt: 1.
- Of those in both, same planned road: 237 / 238 (100%); same Article 53 result: 238 / 238 (100%).

## 浜松市（静岡県, 22130）

| Figure | First version | Rebuilt |
|---|---:|---:|
| Planned-road features | 161 | 161 |
| Routes | 144 | 144 |
| Routes under 80% built (estimate) | 47 | 52 |
| Unbuilt-part ('ghost') features | 95 | 93 |
| Buildings on the line | 3,323 | 3,300 |
| of them within the Article 53 limits | 3,301 | 3,274 |
| Residents on the line (estimate, new) | – | 5,158 |
| of them on routes under 80% built (new) | – | 4,872 |
| Grey background buildings for 3D (new) | – | 28,562 |

Per planned-road feature (matched by PLATEAU gml_id):

- Features in both: 161 (only first version: 0, only rebuilt: 0).
- Same decision year: 161 / 161 (100%); same width: 161 / 161 (100%); same length: 161 / 161 (100%); same first notice: 161 / 161 (100%); same route number: 161 / 161 (100%).
- Built share (cross-sections): same class (built / partly / unbuilt) 151 / 161 (94%); within 10 points 149 / 161 (93%); correlation 0.973.

Buildings on the line (matched by PLATEAU building gml_id):

- In both: 3,293; only first version: 30; only rebuilt: 7.
- Of those in both, same planned road: 3285 / 3293 (100%); same Article 53 result: 3289 / 3293 (100%).

Check against the city's own table (第2次都市計画道路見直し計画, 2012):

| | First version | Rebuilt |
|---|---:|---:|
| Decision year agrees | 51 / 51 | 51 / 51 |
| Built status agrees (built / partly / unbuilt) | 29 / 35 | 32 / 35 |
| Routes the city lists as built, found built | 10/11 | 10/11 |
| Rank correlation of built share (Spearman) | 0.59 | 0.73 |
| Median gap in built share | 0.1 | 0.1 |
| Mean gap (ours minus city) | 0.11 | 0.06 |

City-table inputs: `pipeline/config/official_22130.csv` matches the first version's `download/validation_22130.csv` on 51 of 51 routes (every column).

## 相模原市（神奈川県, 14150）

| Figure | First version | Rebuilt |
|---|---:|---:|
| Planned-road features | 280 | 280 |
| Routes | 73 | 73 |
| Routes under 80% built (estimate) | 26 | 29 |
| Unbuilt-part ('ghost') features | 115 | 112 |
| Buildings on the line | 1,169 | 1,169 |
| of them within the Article 53 limits | 1,161 | 1,160 |
| Residents on the line (estimate, new) | – | 2,938 |
| of them on routes under 80% built (new) | – | 2,747 |
| Grey background buildings for 3D (new) | – | 10,832 |

Per planned-road feature (matched by PLATEAU gml_id):

- Features in both: 280 (only first version: 0, only rebuilt: 0).
- Same decision year: 280 / 280 (100%); same width: 267 / 280 (95%); same length: 265 / 280 (95%); same first notice: 280 / 280 (100%); same route number: 267 / 280 (95%).
- Built share (cross-sections): same class (built / partly / unbuilt) 255 / 280 (91%); within 10 points 247 / 280 (88%); correlation 0.934.
- Route number differs on 13 features: 大西大通り線: (blank) → 3・3・8; 橋本西通り線: (blank) → 3・3・7 ×2; 橋本駅南口駅前通り線: (blank) → 3・1・3; 橋本駅氷川線: (blank) → 3・4・21 ×2; 相模原与瀬線: (blank) → 3・3・6 ×2; 相模原二ツ塚線: (blank) → 座3・4・3 ×4; 相模原市役所前通り線: (blank) → 3・1・1.
- Width (m) differs on 13 features: さがみ縦貫道路: 18.0 → 24.0; 下九沢淵野辺線: 7.9 → 18.0; 南橋本弥栄荘線: 9.0 → 11.0; 国道２０号線: 8.0 → 11.0; 橋本西通り線: 22.0 → 16.1; 橋本駅東通り線: 41.1 → 15.0; 橋本駅氷川線: 18.0 → 19.9; 橋本駅氷川線: 18.0 → 23.6; 相原城山線: 9.0 → 11.0; 相模原与瀬線: 8.0 → 11.0; 相模原市役所前通り線: 40.0 → 34.4; 相模原横山線: 8.0 → 11.0; 相模原町田線: 15.3 → 25.0.
- Length (m) differs on 15 features: さがみ縦貫道路: 1690.0 → 1720.0; 上溝昭和橋線: 170.0 → 160.0; 上鶴間線: 110.0 → 100.0; 下九沢淵野辺線: 4800.0 → 4770.0; 南橋本青葉線: 6080.0 → 6070.0; 城山津久井線: 50.0 → 60.0; 村富相武台線: 110.0 → 120.0; 橋本相原線: 220.0 → 230.0; 橋本駅前通り線: 830.0 → 840.0; 町田厚木線: 550.0 → 540.0; 相模原市役所前通り線: 2520.0 → 2490.0; 相模原駅共和線: 2670.0 → 2620.0; 相模大野北口線: 420.0 → 410.0; 相模大野線: 40.0 → 70.0; 相模大野線: 90.0 → 110.0.

Buildings on the line (matched by PLATEAU building gml_id):

- In both: 1,165; only first version: 4; only rebuilt: 4.
- Of those in both, same planned road: 1158 / 1165 (99%); same Article 53 result: 1165 / 1165 (100%).

Check against the city's own table (都市計画道路見直しの方針 表1, 2021):

| | First version | Rebuilt |
|---|---:|---:|
| Decision year agrees | 65 / 66 | 65 / 66 |
| Built status agrees (built / partly / unbuilt) | 39 / 41 | 39 / 40 |
| Routes the city lists as built, found built | 34/35 | 32/33 |
| Rank correlation of built share (Spearman) | 0.77 | 0.79 |
| Median gap in built share | 0.0 | 0.0 |
| Mean gap (ours minus city) | -0.0 | -0.01 |

City-table inputs: `pipeline/config/official_14150.csv` matches the first version's `download/validation_14150.csv` on 66 of 66 routes (every column).

## Why the figures differ

- Decision year and first notice are read from the same PLATEAU attributes in every city, so they match.
- Width and length: Taito and Hamamatsu carry them as PLATEAU attributes, so they match. Sagamihara has neither.
  Width comes from the city's table (計画幅員), looked up by the section's own serial number (3・4・9) and then by
  route name, as the first version did; otherwise it is plan area divided by centreline length. The remaining
  differences are sections the table does not cover (the two measurements differ) and a few where the first
  version used a value we could not trace to the table.
  Length is the measured centreline rounded to 10 m; the centreline algorithm differs from the first version's,
  which moves short or branching sections by 10 to 30 m.
- Route numbers: Hamamatsu's PLATEAU names contain stray spaces and half-width dots ('3・3・ 7', '3･4･33');
  the rebuilt run now prints them cleaned, as the first version did. In Sagamihara the first version left the number blank when a route was not in
  the city's table; the rebuilt run uses PLATEAU's own routeSerialNumber there (座 = a road number of neighbouring Zama).
- Built share: the first version's exact cross-section placement is unknown; small shifts change a few borderline
  routes between classes. Agreement with the cities' own tables is the better test, and it is equal or better.
- City tables: route names are matched after normalising (翠ヶ丘線 = 翠ケ丘線, 国道１６号線 = 国道16号線). A route's
  built share is compared only when our plan length is within 10% of the table's length, so the set of
  comparable routes moves by a few when measured lengths change.
- Residents, finish-year outlook and background buildings are new in this version.

The rebuilt figures are now the ones shown on the site.
