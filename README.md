<div align="center">

<img src="img/logo.svg" width="64" height="64" alt="">

# 幽霊道路マップ

**決まったまま何十年も造られない都市計画道路と、その計画線の上に建つ家を、PLATEAU のオープンデータで地図と3Dに**

Ghost Roads Map · 東京都台東区・静岡県浜松市・神奈川県相模原市 · アーバンデータチャレンジ2026

[地図を開く](https://praveensaharan.github.io/yurei-doro-map/map.html?city=13106) ·
[プロジェクトの説明](https://praveensaharan.github.io/yurei-doro-map/) ·
[English](https://praveensaharan.github.io/yurei-doro-map/en/) ·
[全国96都市の一覧](https://praveensaharan.github.io/yurei-doro-map/national.html) ·
[検証結果](pipeline/VALIDATION.md)

![Code: MIT](https://img.shields.io/badge/code-MIT-1f6feb)
![Data: CC BY 4.0](https://img.shields.io/badge/data-CC%20BY%204.0-2da44e)
![Python 3.12](https://img.shields.io/badge/python-3.12-3776ab)
![PLATEAU](https://img.shields.io/badge/built%20on-PLATEAU-6f42c1)

</div>

![台東区谷中一丁目。1946年に決まった環状第3号線の計画区域（紫）と、その中に建つ建物（赤）。地点を調べると、路線・決定年・道路化・許可基準が分かる](img/app-ja.webp)

## 概要

都市計画道路の区域（計画線）の中では、都市計画法第53条により、建て替えても3階までなどに制限されます。事業が始まらないまま何十年もたつ路線では、その制限が世代を超えて続きます。それでも、自分の土地が線にかかるかは地図を見ても分かりにくいのが現状です。

幽霊道路マップは、PLATEAU の都市計画決定情報・道路・建築物モデルと国勢調査を組み合わせて、次の問いに答えます。

- **かかるのか**：その地点は計画区域の中か、路線はいつ決まったか
- **何階まで**：その市の第53条の許可基準と、今の建物が基準に収まる規模か
- **いつ完成するのか**：これまでの道路化のペースが続いた場合の完成見込み
- **何人に関わるのか**：まだ道路でない計画線の上の建物と、住む人（推計）

> [!NOTE]
> 市の公式情報ではありません。道路化と住む人は推定で、法的な判断には使えません。敷地が区域にかかるかは、各市区の窓口で確かめてください。

## 主な数字

| 都市 | PLATEAU | 路線（うち道路化80%未満） | 線の中の建物 | うち第53条の基準内 | 住む人（推計） |
|---|---|---:|---:|---:|---:|
| 東京都台東区 | 2025年度 | 29（1） | 239 | 173 | 393 |
| 静岡県浜松市 | 2023年度 | 144（52） | 3,300 | 3,274 | 5,158 |
| 神奈川県相模原市 | 2024年度 | 73（29） | 1,169 | 1,160 | 2,938 |
| **3都市** | | **246（82）** | **4,708** | **4,607** | **8,489** |

- **全国**：PLATEAU に決定日がある96都市・6,974区間（3,677路線）のうち、43%が決定から50年以上。80年以上の路線は182。国の都市計画決定GISデータ（令和7年度）では、当初決定日がある区間は191,584区間の0.2%だけです。
- **完成見込み**：これまでのペースでは、2100年までに終わらない路線が浜松市に26、相模原市に9あります。
- **例**：台東区の環状第3号線（1946年決定、幅30 m）は道路化約73%。谷中で寺と墓地と家の上を通る計画のままで、計画線の中に128棟が建っています。

## 機能

| 機能 | 内容 | 共有用URL |
|---|---|---|
| 地点の判定 | 住所か地図のクリックで、計画区域の中か、路線・決定年・道路化・完成見込み、その市の第53条の基準と窓口 | `?q=住所`、`?at=緯度,経度` |
| 経過年数の色分け | 決定から70年以上／50年／30年／30年未満。まだ道路でない部分（推定）は灰色 | `?city=13106\|22130\|14150` |
| 線の中の建物 | 用途・階数・高さ・区域に入る割合・第53条の基準・住む人の推計 | — |
| 路線の表 | 決定が古い順・住む人が多い順・建物が多い順・完成が遠い順。住む人が多い未完成の路線へワンクリックで3D表示 | `?route=3・3・8` |
| 3D／リアル3D | 高さ付きの建物と周りの建物。PLATEAU のテクスチャ付き建物（LOD2、3D Tiles）に切り替え | `&view=3d`、`&real=1` |
| 道路ができたら | 計画線内の建物を沈め、計画幅員の道路面を表示（0〜100%） | `&build=100` |
| 航空写真 | 地理院の全国最新写真で現地を確認 | `&base=photo` |
| 全国一覧 | 96都市の区間数、経過年数、最も古い決定年 | [`national.html`](https://praveensaharan.github.io/yurei-doro-map/national.html) |
| オープンデータ | 路線別・建物別の表、市の資料との比較（CSV） | [`download/`](download/) |

英語表示は `&lang=en`。スマートフォンでも、登録やログインなしで使えます。

| 3D表示 | 「道路ができたら」100% |
|---|---|
| ![計画区域の中に赤い建物が高さ付きで立つ](img/f-build-before.webp) | ![計画線内の建物が沈み、計画幅員の道路面に変わる](img/f-build-after.webp) |

<p align="center"><img src="img/real3d-yanaka.webp" width="640" alt="リアル3D：PLATEAU のテクスチャ付き建物で見た谷中。紫の環状第3号線の計画区域が家並みを横切り、区域内の建物は赤"><br>
<sub>リアル3D（<a href="https://praveensaharan.github.io/yurei-doro-map/map.html?city=13106&amp;view=3d&amp;real=1#17.6/35.72050/139.76800/70/58">この画面を開く</a>）</sub></p>

## 仕組み

```text
1 計画区域    PLATEAU 都市計画決定情報（位置、幅員、決定日）
2 横断面      計画の中心線に沿って10 mごと
3 道路化      計画幅員の2/3以上が今の道路面（PLATEAU 道路モデル）なら「道路」。
              その横断面の延長の割合。80%以上で整備済、30%以上で一部
4 未整備部分  計画区域から道路面を引く（幅4 m未満の帯は除く）
5 線の中の建物 建物の面積の20%以上が未整備部分にかかる建物（PLATEAU 建築物モデル）
6 住む人      2020年国勢調査 250 mメッシュ人口を、建物の住宅床面積で配分
7 完成見込み  ペース＝道路化÷決定からの年数。予測ではなく単純な計算
```

判定の基準値は [`pipeline/config/params.json`](pipeline/config/params.json) にあります。

### 検証

推定を各市が公表している路線別の整備状況と比べました。

| | 浜松市（2012年の見直し資料） | 相模原市（2021年3月末の一覧） |
|---|---:|---:|
| 決定年の一致 | 51/51 | 65/66 |
| 整備済・一部・未整備の3区分の一致 | 32/35 | 39/40 |
| 道路化の順位相関（Spearman） | 0.73 | 0.79 |
| 差の中央値 | 10ポイント | 0ポイント |

差が50ポイントを超えた3路線は航空写真で確かめました。浜松市の3・4・92 砂山寺島線は2012年の資料より後に整備されたとみられ、推定は今の状態と合っています。3・5・210 八幡中村線は推定の誤りです。相模原市の3・5・5 橋本駅東通り線は、2021年以降に工事用地になっています。台東区は路線別の整備状況が公表されていないため、航空写真で確かめました。詳しくは [VALIDATION.md](pipeline/VALIDATION.md)。

### データの作り直し

`data/` と `download/` は、`pipeline/` のコードでオープンデータから作り直せます（Python 3.12）。

```sh
pip install shapely pygeoops pyproj numpy scipy lxml requests remotezip
python -m pipeline.run --fetch   # PLATEAU と国勢調査を取得して3都市を計算（約10 GB、30分ほど）
python -m pipeline.run 22130     # 1都市だけ計算し直す
python -m pipeline.validate      # 最初の公開版・市の資料と比べて VALIDATION.md を書く
```

PLATEAU の都市ごとの zip は大きい（浜松市はテクスチャと地形を含めて約270 GB）ため、HTTP の範囲指定で都市計画決定情報（urf）、道路（tran）、建築物（bldg）のフォルダだけを読み込みます。PLATEAU のある市なら、同じ方法で作れます。

### API

`server/` は、静的サイトと読み取り専用の JSON API を1つのコンテナで配信します（FastAPI、Cloud Run 向け）。何も保存せず、座標は POST で送るため URL やログに残りません。

| エンドポイント | 返すもの |
|---|---|
| `POST /api/plot` | その地点が計画区域の中か。中なら路線、決定年、道路化、第53条の基準と窓口、そこに建つ建物、完成見込み。外なら最も近い計画道路と距離 |
| `GET /api/routes/{code}` | その市の全路線：決定年、幅員、延長、道路化、市の資料の値、線の中の建物と住む人、完成見込み |
| `GET /api/cities` | 対象の都市と主な数字、市の資料との比較 |

```sh
pip install -r server/requirements.txt
uvicorn server.app:app --port 8080         # http://localhost:8080/api/docs
```

デプロイ手順は [server/README.md](server/README.md) を見てください。

## 前提と限界

- 道路化は推定で、市の公式な整備状況ではありません。
- 住所検索の位置は代表点（町丁目・街区）で、敷地の境界ではありません。
- 住む人は、メッシュ人口を住宅の床面積で配分した推計で、実数ではありません。
- 相模原市の PLATEAU には幅員の属性がないため、市の一覧の計画幅員を使い、一覧にない区間は計画区域の形から測りました。路線名と番号が市の一覧と合わない区間があり（267区間中64区間、最初の版の集計）、照合には路線名を使いました。
- 全国一覧（`data/national.json`、`download/age_by_route.csv` など）は最初の版（2026年11月）の集計で、`pipeline/` では作り直していません。

## セキュリティとプライバシー

- 静的サイトです。ログイン、クッキー、アクセス解析はありません。
- 住所検索は、入力を国土地理院の住所検索APIに送るだけで、保存しません。
- 地図ライブラリはサブリソース完全性（SRI）で固定し、Content-Security-Policy で読み込み先を限っています。
- 地図は unpkg と国土地理院に、リアル3D は PLATEAU の配信サーバーと gstatic（3Dモデルのデコーダー）にも、説明ページは Google Fonts に接続します。これらのサービスには閲覧者の IP アドレスが送られます。

## データ出典

| データ | 提供 |
|---|---|
| 都市計画決定情報モデル、交通（道路）モデル、建築物モデル | 国土交通省 Project PLATEAU |
| 都市計画決定GISデータ（令和7年度） | 国土交通省（全国一覧の比較に使用） |
| 令和2年国勢調査 250 mメッシュ人口 | 総務省統計局（e-Stat） |
| 地理院タイル（淡色地図・全国最新写真）、住所検索API | 国土地理院 |
| 第2次浜松市都市計画道路見直し計画、都市計画施設等の区域内における建築の許可について | 浜松市 |
| 都市計画道路見直しの方針（令和4年3月）、都市計画施設及び市街地開発事業地内の建築等許可申請書 | 相模原市 |
| 都市計画道路区域内の建築制限への対応 | 東京都都市整備局 |

## ライセンス

コード（HTML、JavaScript、`pipeline/`、`server/`）は [MIT License](LICENSE) です。`data/` と `download/` のファイルは CC BY 4.0 です。再利用するときは、このプロジェクトと上記の出典を表示してください。

---

## English

**Ghost Roads Map** shows planned city roads (都市計画道路) that were decided decades ago and are still not built, and the buildings that stand on their lines. Inside a planned road, Article 53 of the City Planning Act limits what may be built (usually 3 storeys or fewer, no basement, easy to remove), often for generations. An Urban Data Challenge 2026 entry. [Map](https://praveensaharan.github.io/yurei-doro-map/map.html?city=13106&lang=en) · [About](https://praveensaharan.github.io/yurei-doro-map/en/) · [National table](https://praveensaharan.github.io/yurei-doro-map/national.html?lang=en)

- **Where.** Taito City (Tokyo), Hamamatsu (Shizuoka) and Sagamihara (Kanagawa), built from PLATEAU 3D city models. A national table covers 96 cities: 43% of 6,974 planned-road sections were decided 50 or more years ago, and 182 routes are 80 or more years old.
- **What it answers.** For any address:
  - Is the plot inside a planned road, and when was the road decided?
  - How much of the road is built (estimate), and when would it be finished at the pace so far?
  - What does the city's Article 53 rule allow, and does the building there fit it?
- **Key figures.** In the three cities, 4,708 buildings stand on parts of planned roads that are not yet road, and about 8,500 people live in them. At the pace so far, 26 routes in Hamamatsu and 9 in Sagamihara will not be finished by 2100.
- **Views.** Routes coloured by age. Buildings on the line, with their use, storeys, share inside the line and residents. Routes sortable by age, residents, buildings or completion. 3D, textured PLATEAU buildings ("real 3D"), an "if the road were built" slider, and aerial photos.
- **Built share is an estimate.** Cross-sections are taken every 10 m. One counts as built when at least 2/3 of the planned width is existing road surface. Compared with each city's own table:
  - Decision years match for 116 of 117 routes.
  - The three-way built status matches for 39 of 40 routes in Sagamihara and 32 of 35 in Hamamatsu.
  - See [VALIDATION.md](pipeline/VALIDATION.md).
- **Rebuild.** `python -m pipeline.run --fetch` (Python 3.12; downloads about 10 GB and runs for about 30 minutes) rebuilds `data/` and `download/`. It reads only the needed folders from each city's PLATEAU zip by HTTP range requests.
- **API.** `server/` serves the site and a read-only JSON API (FastAPI, for Cloud Run). See [server/README.md](server/README.md).
- **Not official.** Address search gives a representative point, not a plot boundary. Ask the city's planning desk whether a plot is inside the line.
- **License.** Code: MIT. `data/` and `download/`: CC BY 4.0. Credit this project and the sources above.
