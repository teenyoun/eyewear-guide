# -*- coding: utf-8 -*-
# Reading 分类轮换（2026-12-02）：新增 2 款，按 added_date 最早替换，保持每类 3 款
# 数据来源：2026-12-02 浏览器渲染 amazon.com/s?k=blue+light+blocking+reading+glasses + 两款 /dp/ 详情页 DOM
# 图片直链取 #landingImage 的 data-old-hires（已是 SL1500 形式）
# Usage: python refresh_picks_reading_20261202.py
import json, pathlib

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
CAT = 'Reading'
TARGET = 3
TODAY = '2026-12-02'

NEW = [
    {
        "category": CAT,
        "name": "THL SLEEP Blue Light Blocking Reading Glasses for Better Sleep, Orange Lens Migraine Glasses for Women & Men, Acetate Frame (+1.50)",
        "asin": "B07CXTZ3Y8",
        "price": 49.90,
        "img_url": "https://m.media-amazon.com/images/I/71r6qnKwmrL._AC_SL1500_.jpg",
        "link_url": "https://www.amazon.com/dp/B07CXTZ3Y8?tag=eyewearguide-20",
        "source": "landingImage-hires",
        "blurb": "An Amazon's Choice amber-lens reader at $49.90 rated 4.4 stars from 155 ratings with 200-plus bought in the past month and a #177 rank in Amazon's Computer Blue Light Blocking Glasses chart; the listing pairs a hand-polished 27 g acetate frame and spring hinges with seven-layer CR-39 orange lenses it says block 99.5 percent of blue light plus 100 percent of UVA and UVB, sized at 55 mm lenses on a 17 mm bridge with 145 mm temples and a 141 mm frame width, in +1.50 magnification with a case and microfiber cloth included.",
        "added_date": TODAY,
        "img_ok": None,
        "link_ok": None,
        "last_checked": "",
    },
    {
        "category": CAT,
        "name": "5PCS Reading Glasses Men 2.00 Blue Light Blocking Readers, Metal Half Frame Spring Hinge Eyeglasses with UV400 HD Lens (+2.00)",
        "asin": "B0D5GNLY47",
        "price": 21.99,
        "img_url": "https://m.media-amazon.com/images/I/71fUIS4fm2L._AC_SL1500_.jpg",
        "link_url": "https://www.amazon.com/dp/B0D5GNLY47?tag=eyewearguide-20",
        "source": "landingImage-hires",
        "blurb": "A five-pack of men's +2.00 readers at $21.99 (about $4.40 a pair) rated 4.6 stars from 909 ratings and ranked #33 in Amazon's Reading Glasses chart; the listing puts thin metal half-frame fronts on spring hinges with allergy-friendly silicone nose pads, and the HD lenses carry UV400 protection plus anti-glare, anti-fog and scratch-resistant coatings, arriving as five pairs in five colours.",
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
