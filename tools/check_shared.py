#!/usr/bin/env python3
"""3つのサイト(インスタ・TikTok・アメブロ)で、同じにしておく定数が食い違っていないかを見る。

    python tools/check_shared.py                                  # となりに ../hello-tiktok ../hello-ameblo がある前提
    python tools/check_shared.py --tiktok <パス> --ameblo <パス>

食い違いがあれば、どこがどう違うかを出して、終了コード 1 で終わる。何も書き換えない。
何を同じにするかは docs/shared.md。グループ用シート(公開CSV)を読むので、ネットワークが要る。
"""
import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name, path, libdir):
    sys.path.insert(0, str(libdir))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    sys.path.pop(0)
    return mod


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tiktok", default=str(ROOT.parent / "hello-tiktok"))
    ap.add_argument("--ameblo", default=str(ROOT.parent / "hello-ameblo"))
    args = ap.parse_args()
    tk, ab = Path(args.tiktok), Path(args.ameblo)

    ig = load("ig_fetch", ROOT / "crawler" / "fetch.py", ROOT / "crawler")
    tt = load("tt_accounts", tk / "collect" / "accounts.py", tk / "collect")
    am = load("ab_crawl", ab / "crawler" / "crawl.py", ab / "crawler")
    ml = load("ab_make_links", ab / "crawler" / "make_links.py", ab / "crawler")

    # 読み込んだ側が標準出力を差し替えることがあるので、自分用に開き直す
    sys.stdout = open(1, "w", encoding="utf-8", closefd=False)
    problems = []

    def same(label, base, others):
        for who, value in others.items():
            if value != base:
                problems.append(f"{label}: インスタと {who} が違う\n    インスタ: {base}\n    {who}: {value}")

    # グループ・公式アカウント・その他は、3サイトとも「グループ用シート」から読む(同じシートを、各サイトの読み込みで読んで比べる)
    gi, oi, _ = ig.load_groups("instagram")
    gt, ot, _ = tt.load_groups("tiktok")
    ga, _, _ = ml.load_groups("ameblo")
    same("現役グループの見出しと順番(グループ用シート)", gi, {"TikTok": gt, "アメブロ(make_links.py)": ga})
    same("OG の見出しの順(OG_SECTIONS)", ig.OG_SECTIONS, {"TikTok": tt.OG_SECTIONS, "アメブロ(make_links.py)": ml.OG_SECTIONS})
    same("J.P ROOM・UP-FRONT CREATE の人と順番(OG_ORDER)", ig.OG_ORDER, {
        "TikTok": tt.OG_ORDER,
        "アメブロ(OG_GROUPS)": {"J.P ROOM": am.OG_GROUPS[101], "UP-FRONT CREATE": am.OG_GROUPS[102]},
    })
    same("現役グループの番号(GROUP_NAMES)", ig.GROUP_NAMES, {
        "TikTok": tt.GROUP_NAMES,
        "アメブロ(GROUPNO の同じ番号)": {k: am.GROUPNO.get(k) for k in ig.GROUP_NAMES},
    })
    # グループ公式は、現役グループごとに、インスタ・TikTok のアカウントが1つずつ要る
    same("グループ公式のあるグループ(インスタ)", list(gi), {"シートの instagram 行": list(oi)})
    same("グループ公式のあるグループ(TikTok)", list(gi), {"シートの tiktok 行": list(ot)})
    # 公式アカウント名そのものは、サービスごとに違うので比べない

    if problems:
        print("\n\n".join(problems))
        print(f"\n{len(problems)} か所が食い違っています(docs/shared.md を見て、そろえてください)")
        return 1
    print("そろっています")
    return 0


if __name__ == "__main__":
    sys.exit(main())
