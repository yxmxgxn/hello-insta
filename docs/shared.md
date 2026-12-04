# 3サイトで、同じにしておくもの

インスタ検索(hello-insta)・TikTok検索(hello-tiktok)・アメブロ検索(hello-ameblo)は、別々のサイトだが、
次のものは同じにしておく(あとでポータルが3サイトを並べるため)。食い違っていないかは、`tools/check_shared.py` で見る。

```
python tools/check_shared.py     # となりに ../hello-tiktok ../hello-ameblo がある前提。--tiktok / --ameblo でパスを渡してもよい
```

## 1. 定数(変えるときは、3か所を直して、チェックを回す)

| 何 | インスタ(`crawler/fetch.py`) | TikTok(`collect/accounts.py`) | アメブロ(`crawler/`) |
|---|---|---|---|
| 現役グループの見出しと順番 | `GROUPS` | `GROUPS` | `make_links.py` の `GROUPS` |
| OG の見出しの順 | `OG_SECTIONS` | `OG_SECTIONS` | `make_links.py` の `OG_SECTIONS` |
| J.P ROOM・UP-FRONT CREATE の人と順番 | `OG_ORDER` | `OG_ORDER` | `crawl.py` の `OG_GROUPS`(101・102) |
| 現役グループの番号(スプシの GroupNo) | `GROUP_NAMES` | `GROUP_NAMES` | `crawl.py` の `GROUPNO`(同じ番号の分) |
| グループ公式の対象 | `GROUP_OFFICIAL` のキー(`GROUPS` と同じ) | 同左 | (なし) |

- グループ公式の**アカウント名そのもの**と、`EXTRA_ACCOUNTS`(その他・その他のグループ)は、サービスごとに違うので比べない。
- 人の表示名は、スプシ(SNS一覧)の名前をそのまま使う。複数アカウントの人は、名前に `（@ユーザー名）` を付ける(インスタ・TikTok)。
- 人の番号(スプシの1列目)は、アメブロの `m`、インスタ・TikTok の `member_no` と同じ。

## 2. URL・API の形

- 検索 `/api/posts`・`/api/calendar`・`/api/day` の形と、次のキーは、3サイトで同じ。
  - `q`(検索語)・`from` / `to` / `d`(期間。`YYYY` / `YYYY-MM` / `YYYY-MM-DD` のどれでもよい)・`order`・`act`
  - 人の選択: `m`(人の番号、カンマ区切り)。インスタ・TikTok は、アカウント指定の `a`(ユーザー名)も受ける。両方あれば、どちらかに当たればよい
  - TikTok の曲: `music`
- 一度に選べるのは100まで(`m`・`a` それぞれ)。超えたら、HTTP 400 と `{"error":"toomany","max":100}`。
- 一覧は30件ずつ。
- 公開の `/api/accounts` は、画面に要るものだけ返す(`username` / `name` / `section` / `active` / `member_no` / `groups` / 件数・期間)。取得の状態などは、合言葉つきの `GET /api/crawl/accounts` だけ。

## 3. 表記・作り

- 表記は「X」(「Twitter」と書かない)。
- 本文は、書かれたとおりに持つ。全文は、サイトでは出さない(公式の埋め込みだけ)。
- CSS は、`public/style.css` の12の節(1 配色 〜 12 サイト固有)を同じ順に保つ。色などの違いは、`:root` の `--accent` などだけ。
- リンク集(`/links`)は、各サイトのスクリプトで作る(インスタ・アメブロ: `crawler/make_links.py`、TikTok: `collect/make_links.py`)。手で書き換えない。

## 4. これからの予定

- グループ・公式アカウント・見出しなどを、いまの SNS一覧とは別の1枚のスプシ(縦持ち: 番号・名前・かな・サービス・account)に置いて、3サイトがそこから読む形にする。
  そうなったら、1. の定数は、スプシに移る。
