# 幽霊道路マップ

決定から何十年もたった都市計画道路と、その計画線の上に建つ建物を地図で確かめるためのウェブマップです。アーバンデータチャレンジ2026 応募作品。

- **プロジェクトの説明（日本語）:** https://praveensaharan.github.io/yurei-doro-map/
- **About this project (English):** https://praveensaharan.github.io/yurei-doro-map/en/
- **地図 / Map:** `map.html?city=13106`（東京都台東区）、`?city=22130`（浜松市）、`?city=14150`（相模原市）。`&lang=en` で英語表示
- **全国96都市の一覧 / National table:** `national.html`（`?lang=en` で英語）

## できること
- 都市計画道路を、当初決定からの経過年数で色分けして表示します。
- 計画区域のうち、まだ道路になっていない部分（推定）を灰色の立体で表示します。
- 計画線内に建つ建物を赤で表示します（PLATEAU 建築物モデル、高さ付き）。建物をクリックすると、用途、階数、計画区域に入る割合、第53条の許可基準に収まる規模か、住む人の推計を表示します。
- 線の上に住む人を推計します（2020年国勢調査の250mメッシュ人口を、建物の住宅床面積で配分）。
- 路線ごとに、これまでの道路化のペースが続いた場合の完成見込み（何年ごろか、2100年以降か）を表示します。予測ではなく単純な計算です。
- 路線の表は、決定が古い順、住む人が多い順、建物が多い順、完成が遠い順に並べ替えられます。決定から30年以上たった未完成の路線のうち、住む人が多い3路線は、ワンクリックで3Dの現場に移動できます。
- 3D表示では、周りの建物を白い模型で表示します。「リアル3D」で PLATEAU のテクスチャ付き建物（LOD2、3D Tiles）に切り替えられます。「道路ができたら」のスライダーで、計画線内の建物が消えて道路になった姿を見られます。
- 地理院の航空写真に切り替えて、現地の様子を確かめられます。
- 住所を入力するか地図をクリックすると、その場所が計画区域内かどうかと、都市計画法第53条の許可基準（その市の基準）を表示します。
- 共有用のリンク:
  - `?q=住所` で住所を検索した状態
  - `?at=緯度,経度` で地点を判定した状態
  - `?route=3・3・8` で路線を表示した状態
  - `&base=photo` を付けると航空写真で開きます
  - `&view=3d` で3D、`&real=1` でリアル3D、`&build=100` で「道路ができたら」の状態で開きます

## 「道路化」の推定と検証
「道路化」は推定値で、市の公式な整備状況ではありません。次の手順で求めています。
1. 計画道路の中心線に沿って、10mごとに横断面をとります。
2. 各横断面で、計画幅員の2/3以上が既存の道路面（PLATEAU 道路モデル LOD1）になっていれば「道路になっている」とします。
3. 道路になっている横断面の延長の割合を「道路化」とします。

各市が公表している路線別の整備状況と比べました。

| | 浜松市（2012年の見直し資料） | 相模原市（2021年3月末の路線一覧） |
|---|---|---|
| 決定年の一致 | 51/51 路線 | 65/66 路線 |
| 整備済・一部・未整備の3区分の一致 | 32/35 路線 | 39/40 路線 |
| 差の中央値 | 10ポイント | 0ポイント |

差が50ポイントを超えた路線は航空写真で確かめました。
- 浜松市の3・4・92 砂山寺島線は、今は道路ができています。2012年の資料より後に整備されたとみられ、推定は現在の状態と合っています。
- 浜松市の3・5・210 八幡中村線は、道路があるのに推定が低く、推定の誤りです。
- 相模原市の橋本駅東通り線は、2021年以降に道路がなくなり、工事用地になっています。
- 台東区は路線別の整備状況が公表されていないため、航空写真で確かめました。谷中一丁目を通る環状第3号線（1946年決定、幅30m）は、寺院・墓地・住宅の上を通る計画のまま、道路になっていません。

相模原市の PLATEAU データでは、路線名と路線番号が市の一覧と合わない区間（267区間中64区間）がありました。照合には路線名を使い、名前と番号が合う区間を優先しています。

住所検索の位置は代表点（町丁目・街区）です。敷地ごとの正確な区域は、市の都市計画担当課で確認してください。

## データの作り直し
`data/` と `download/` の地図用ファイルは、`pipeline/` のコードでオープンデータから作り直せます（Python 3.12）。

```
pip install shapely pygeoops pyproj numpy scipy lxml requests remotezip
python -m pipeline.run --fetch      # PLATEAU と国勢調査を pipeline/raw/ に取得して、3都市を計算（約10GB、30分ほど）
python -m pipeline.run 22130        # 1都市だけ計算し直す
python -m pipeline.validate         # 最初の公開版・市の資料と比べて pipeline/VALIDATION.md を書く
```

PLATEAU の都市ごとの zip は大きい（浜松市はテクスチャと地形を含めて約270GB）ため、HTTP の範囲指定で都市計画決定情報（urf）、道路（tran）、建築物（bldg）のフォルダだけを読み込みます。判定の基準値は `pipeline/config/params.json` にあります。全国一覧（`data/national.json`、`download/age_by_route.csv`、`age_by_city.csv`、`qa_flags.csv`）は最初の版のまま（2026年11月）で、`pipeline/` では作り直していません。検証結果は [pipeline/VALIDATION.md](pipeline/VALIDATION.md) を見てください。

## 出典
- 国土交通省 Project PLATEAU（都市計画決定情報モデル、交通（道路）モデル、建築物モデル）
- 国土交通省「都市計画決定GISデータ（令和7年度）」（全国一覧の比較に使用）
- 国土地理院（地理院タイル 淡色地図・全国最新写真、住所検索API）
- 総務省統計局「令和2年国勢調査」250mメッシュ人口（e-Stat）
- 浜松市「第2次浜松市都市計画道路見直し計画」「都市計画施設等の区域内における建築の許可について」
- 相模原市「都市計画道路見直しの方針」（令和4年3月）「都市計画施設及び市街地開発事業地内の建築等許可申請書」
- 東京都都市整備局「都市計画道路区域内の建築制限への対応」

## ライセンス
- コード（HTML、map.js、site.js、pipeline/）は MIT ライセンスです。
- data/ のファイルは CC BY 4.0 です。再利用するときは、このプロジェクトと上記の出典を表示してください。

詳しくは LICENSE を見てください。

---

## English

**Ghost Roads Map (幽霊道路マップ)** shows planned city roads (都市計画道路) that were decided decades ago and are still not built, and the buildings that stand on their lines. Inside a planned road, Article 53 of the City Planning Act limits what may be built (usually 3 storeys or fewer, no basement, easy to remove), often for generations. An Urban Data Challenge 2026 entry. About page: https://praveensaharan.github.io/yurei-doro-map/en/ · Map: `map.html?city=13106&lang=en`

- **Where.** Taito City (Tokyo), Hamamatsu (Shizuoka) and Sagamihara (Kanagawa), built from PLATEAU 3D city models. A table of 96 cities nationwide compares how old their planned roads are (`national.html?lang=en`).
- **What you can do.** Type an address or click the map to see whether a spot is inside a planned road, when the road was decided, how much of it is built (estimate), when it would be finished at the pace so far, and the city's Article 53 rule and contact. Click a building for its use, storeys, share inside the line and estimated residents. Sort routes by age, residents, buildings or expected completion. View in 3D, switch to textured PLATEAU buildings, and use the "if the road were built" slider to remove the buildings on the line.
- **Key figures.** In the three cities, 4,708 buildings stand on parts of planned roads that are not yet road, and about 8,500 people live in them. Residents are estimated from the 2020 census 250 m mesh, split by residential floor area.
- **Built share is an estimate.** Cross-sections are taken every 10 m along each planned road. A cross-section counts as built when at least 2/3 of the planned width is existing road surface (PLATEAU road model). Compared with each city's own published table, decision years match for 116 of 117 routes (Hamamatsu 51/51, Sagamihara 65/66), and the three-way built status (built, partly built, not built) matches for 39 of 40 routes in Sagamihara and 32 of 35 in Hamamatsu, where roads built since the city's 2012 sheets read higher. See [pipeline/VALIDATION.md](pipeline/VALIDATION.md).
- **Rebuild.** `python -m pipeline.run --fetch` (Python 3.12; downloads about 10 GB and runs for about 30 minutes) rebuilds `data/` and `download/`. `python -m pipeline.validate` compares the result with the first version and the city tables.
- **Privacy.** A static site with no login, cookies or analytics. Address search sends what you type to the GSI geocoder.
- **Not official.** An address search gives a representative point, not a plot boundary. Ask the city's planning desk whether a plot is inside the line.
- **License.** Code (HTML, map.js, site.js, pipeline/): MIT. `data/`: CC BY 4.0. Credit this project and the sources listed under 出典.
