# 3サイトで、同じにしておくもの

インスタ検索(hello-insta)・TikTok検索(hello-tiktok)・アメブロ検索(hello-ameblo)は、別々のサイトだが、
次のものは同じにしておく(あとでポータルが3サイトを並べるため)。食い違っていないかは、`tools/check_shared.py` で見る。

```
python tools/check_shared.py     # となりに ../hello-tiktok ../hello-ameblo がある前提。--tiktok / --ameblo でパスを渡してもよい
```

## 1. グループ用シートと、定数

グループ・グループ公式・「その他」の見出しは、**3サイトとも同じ「グループ用シート」**(公開CSV。縦持ち)から読む。
URLは、各サイトの読み込み(`crawler/fetch.py` の `GROUPS_CSV` ほか)に書いてある。

| 列 | 中身 |
|---|---|
| 番号 | 1つの対象(グループ・ファンクラブなど)のキー。番号の順が、そのまま並び順 |
| 名前 | 表示名 |
| かな | あいうえお順に使う(対象ごとに、最初の行だけでよい) |
| サービス | `グループ` / `見出し` / `instagram` / `tiktok` |
| account | サービスごとの値 |

- `グループ`: account は、所属の識別名(スプシ SNS一覧の affiliation と同じ。`morningmusume` など)。この行がある対象が、現役グループ。
- `見出し`: account が、一覧の見出しの文字。**すべての対象に要る**(無いと読み込みが止まる)。
- `instagram` / `tiktok`: 現役グループなら、グループ公式アカウント。それ以外(グループ行なし)なら、その見出しの下に並ぶアカウント(名前は「名前」列)。
- サービスの行は、そのサイトで使う分だけ読む(インスタは instagram、TikTok は tiktok、アメブロは見出しの順番だけ)。

### シートに無い定数(変えるときは、3か所を直して、チェックを回す)

| 何 | インスタ(`crawler/fetch.py`) | TikTok(`collect/accounts.py`) | アメブロ(`crawler/`) |
|---|---|---|---|
| OG の見出しの順 | `OG_SECTIONS` | `OG_SECTIONS` | `make_links.py` の `OG_SECTIONS` |
| J.P ROOM・UP-FRONT CREATE の人と順番 | `OG_ORDER` | `OG_ORDER` | `crawl.py` の `OG_GROUPS`(101・102) |
| 現役グループの番号(スプシの GroupNo) | `GROUP_NAMES` | `GROUP_NAMES` | `crawl.py` の `GROUPNO`(同じ番号の分) |

- 人の表示名は、スプシ(SNS一覧)の名前をそのまま使う。複数アカウントの人は、名前に `（@ユーザー名）` を付ける(インスタ・TikTok)。
- 人の番号(スプシの1列目)は、アメブロの `m`、インスタ・TikTok の `member_no` と同じ。
- `tools/check_shared.py` が、上の定数と、各サイトの読み込みの結果が食い違っていないかを見る(シートを読むので、ネットワークが要る)。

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
