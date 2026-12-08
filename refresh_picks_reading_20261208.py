# -*- coding: utf-8 -*-
# Reading 分类轮换（2026-12-08）：新增 2 款，按 added_date 最早替换，保持每类 3 款
# 数据来源：2026-12-08 浏览器渲染 amazon.com/s?k=blue+light+blocking+reading+glasses + /dp/ 详情页 DOM
# 图片直链取 #landingImage 的 data-old-hires（Henotin 原生 SL1000，归一为 _AC_SL1500_ 后实测同图 964x958）
# Usage: python refresh_picks_reading_20261208.py
import json, pathlib

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
CAT = 'Reading'
TARGET = 3
TODAY = '2026-12-08'

NEW = [
    {
        "category": CAT,
        "name": "5-Pack Reading Glasses Blue Light Blocking Anti Eyestrain Computer Reading Glasses for Women and Men Readers (5 Pack Mix Color, 1.50, Diopters)",
        "asin": "B085RFBQ7W",
        "price": 14.99,
        "img_url": "https://m.media-amazon.com/images/I/61xxVlvfDTL._AC_SL1500_.jpg",
        "link_url": "https://www.amazon.com/dp/B085RFBQ7W?tag=eyewearguide-20",
        "source": "landingImage-hires",
        "blurb": "A five-pack of +1.50 mixed-colour readers at $14.99 ($3.00 a pair) rated 4.5 stars from 1,558 ratings with 100-plus bought in the past month and a #43 rank in Amazon's Computer Blue Light Blocking Glasses chart; the listing specs PC lenses with a slight blue tint under an anti-scratch finish and UV400 protection on spring hinges, quotes no blocking percentage and no frame dimensions, and ships five pairs with a soft pouch and a microfiber cloth.",
        "added_date": TODAY,
        "img_ok": None,
        "link_ok": None,
        "last_checked": "",
    },
    {
        "category": CAT,
        "name": "GUNNAR - Blue Light Reading Glasses - Blocks 65% Blue Light - Vertex",
        "asin": "B01N0TPHAE",
        "price": 49.99,
        "img_url": "https://m.media-amazon.com/images/I/51pV7gvtw7L._AC_SL1500_.jpg",
        "link_url": "https://www.amazon.com/dp/B01N0TPHAE?tag=eyewearguide-20",
        "source": "landingImage-hires",
        "blurb": "A $49.99 single pair from a gaming-lens specialist, rated 4.4 stars from 753 ratings with 100-plus bought in the past month and a #84 rank in Amazon's Computer Blue Light Blocking Glasses chart; GUNNAR rates the amber-tinted Vertex at 65 percent blue-light blocking at the 450 nm peak under its Blue Light Protection Factor, in a 21 g precision-engineered polymer frame with advanced polycarbonate lenses and a Shield hard coat, sized at 55 mm lenses on a 16 mm bridge with 133 mm temples in Onyx at +1.50, with a microfiber pouch and cloth, a 30-day return and a one-year warranty - it claims UV blocking without quoting a UV400 rating.",
        "added_date": TODAY,
        "img_ok": None,
        "link_ok": None,
        "last_checked": "",
    },
]

# 12-02 两条并列最早，保留形态差异更大的 THL 琥珀镜，替换掉与新 5 支装重复的 5PCS
DROP_ASIN = {'B091Q3477J', 'B0D5GNLY47'}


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

    drop = [p for p in existing if p.get('asin') in DROP_ASIN]
    if len(drop) != overflow:
        drop = ordered[:overflow] if overflow > 0 else []
        print('WARN: DROP_ASIN mismatch, fell back to oldest-by-date')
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
