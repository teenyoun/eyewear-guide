# -*- coding: utf-8 -*-
# Blue Light 分类轮换（2026-11-30）：新增 2 款，按 added_date 最早替换，保持每类 3 款
# 数据来源：2026-11-30 浏览器渲染 amazon.com/s?k=blue+light+blocking+glasses + 详情页 DOM，
#           并用 web_fetch 抓取详情页正文交叉核对价格/评分/排名/规格
# 图片直链取 #landingImage 的 data-old-hires（含 CDN 重写前缀），规范化为 /images/I/XXX._AC_SL1500_.jpg
# Usage: python refresh_picks_blue_light_20261130.py
import json, pathlib

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
CAT = 'Blue Light'
TARGET = 3
TODAY = '2026-11-30'

NEW = [
    {
        "category": CAT,
        "name": "TIJN Sleep Glasses with Blue Green Light Blocking, Red Light Lens for Computer Gaming, Screen Fatigue & UV Protection",
        "asin": "B0GYNHV54F",
        "price": 16.99,
        "img_url": "https://m.media-amazon.com/images/I/51qM2k2dRsL._AC_SL1500_.jpg",
        "link_url": "https://www.amazon.com/dp/B0GYNHV54F?tag=eyewearguide-20",
        "source": "landingImage-hires",
        "blurb": "An Amazon's Choice TIJN pair at $16.99 (43 percent off the $29.99 list) rated 4.4 stars from 53,256 ratings with 200-plus bought in the past month and a #5 rank in Amazon's Computer Blue Light Blocking Glasses chart; the listing uses deliberately red-tinted lenses to cut a wider band of blue and blue-green light for late-night screen sessions, mounted in a lightweight plastic unisex square frame sized at 53 mm lenses by 42 mm high on an 18 mm bridge with 140 mm arms and a 135 mm frame width, and it is candid that the warm colour shift makes these a poor fit for colour-critical work, photo editing or driving.",
        "added_date": TODAY,
        "img_ok": None,
        "link_ok": None,
        "last_checked": "",
    },
    {
        "category": CAT,
        "name": "ANRRI Blue Light Glasses for Men Women, Lightweight Computer Glasses | Square Black Frame, Anti-Glare Lens, Comfortable for Everyday Screens",
        "asin": "B07GRPXNX4",
        "price": 25.95,
        "img_url": "https://m.media-amazon.com/images/I/51xx2lqShfL._AC_SL1500_.jpg",
        "link_url": "https://www.amazon.com/dp/B07GRPXNX4?tag=eyewearguide-20",
        "source": "landingImage-hires",
        "blurb": "An Amazon's Choice ANRRI pair at $25.95 rated 4.5 stars from 34,363 ratings with 1K-plus bought in the past month and a #65 rank in Amazon's Computer Blue Light Blocking Glasses chart; the listing specifies an 18 g flexible TR90 frame with a 143 mm width and 145 mm arms around polycarbonate lenses measuring 52 mm wide by 44 mm high on a 19 mm bridge, clear blue-light-filtering lenses it says reduce glare without a yellow tint, and a box that adds a case, cleaning cloth and blue light test card, backed by a lifetime warranty.",
        "added_date": TODAY,
        "img_ok": None,
        "link_ok": None,
        "last_checked": "",
    },
]


def main():
    data = json.loads(PICKS.read_text(encoding='utf-8'))
    before = len(data)

    known = {p.get('asin') for p in data}
    new_items = [n for n in NEW if n['asin'] not in known]
    skipped = [n['asin'] for n in NEW if n['asin'] in known]
    if not new_items:
        print('NO_NEW_ITEMS')
        return

    pos = {id(p): i for i, p in enumerate(data)}
    existing = [p for p in data if p.get('category') == CAT]
    ordered = sorted(existing, key=lambda p: (p.get('added_date', ''), pos[id(p)]))
    overflow = len(existing) + len(new_items) - TARGET
    drop = ordered[:overflow] if overflow > 0 else []
    drop_ids = {id(p) for p in drop}

    out = [p for p in data if id(p) not in drop_ids] + new_items
    PICKS.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')

    print('picks.json total=%d -> %d | added=%d | dropped=%d' % (before, len(out), len(new_items), len(drop)))
    for n in new_items:
        print('  + ', CAT, '|', n['asin'], '| $', n['price'], '|', n['name'][:55])
    for d in drop:
        print('  - ', d.get('category'), '|', d.get('asin'), '| added', d.get('added_date'), '|', d.get('name', '')[:50])
    if skipped:
        print('  skipped:', ', '.join(skipped))
    for c in ('Blue Light', 'Reading', 'Sunglasses'):
        items = [p for p in out if p.get('category') == c]
        print('  [%s] %d: ' % (c, len(items)) + ', '.join('%s(%s)' % (p['asin'], p.get('added_date')) for p in items))


if __name__ == '__main__':
    main()
