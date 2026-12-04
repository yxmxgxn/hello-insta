"""アカウント一覧(public/links.html)を、SNS一覧スプシから作り直す。

    python crawler/make_links.py            # public/links.html の中身を書き換える
    python crawler/make_links.py --check    # 書き換えずに、いまの内容と同じかだけ見る(違えば終了コード 1)

表示名・見出し・並びは fetch.py の load_targets() のまま(複数アカウントの人は、名前に（@ユーザー名）が付く)。
名前を押すと、Instagram のプロフィールに移る。
"""
import argparse
import html
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fetch  # noqa: E402

LINKS_HTML = Path(__file__).resolve().parent.parent / "public" / "links.html"


def render(targets, today):
    esc = lambda s: html.escape(s, quote=True)  # noqa: E731
    secs = {}
    for t in targets:   # load_targets は、見出しごとにまとまった順で返す
        secs.setdefault(t["section"], []).append(t)
    out = ['<main class="doc">', '  <p class="doc-lead">',
           f"    このサイトが収録している Instagram アカウントの一覧です。名前を押すと、Instagram のプロフィールに移ります（{len(targets)} アカウント）。", "  </p>"]
    for sec, ts in secs.items():
        out += ["", f"  <h2>{esc(sec)}</h2>", '  <ul class="acc">']
        for t in ts:
            u = t["username"]
            out.append(f'    <li><a href="https://www.instagram.com/{esc(u)}/" target="_blank" rel="noopener noreferrer">{esc(t["name"])}</a> <span class="at">@{esc(u)}</span></li>')
        out.append("  </ul>")
    out += ["", f'  <p class="note">この一覧は、SNS一覧のスプシから作っています（crawler/make_links.py）。最終更新：{today.year}年{today.month}月{today.day}日</p>', "</main>"]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    new = render(fetch.load_targets(), datetime.now(timezone(timedelta(hours=9))))
    page = LINKS_HTML.read_text(encoding="utf-8")
    body = re.sub(r'<main class="doc">.*?</main>', lambda _: new, page, count=1, flags=re.S)
    strip = lambda s: re.sub(r"最終更新：\d+年\d+月\d+日", "", s)  # noqa: E731
    same = strip(body) == strip(page)
    if args.check:
        print("同じ" if same else "違う(make_links.py を実行して、links.html を作り直してください)")
        sys.exit(0 if same else 1)
    if same:
        print("変更なし")
        return
    LINKS_HTML.write_text(body, encoding="utf-8")
    print("書いた:", LINKS_HTML)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
