# -*- coding: utf-8 -*-
# Picks refresh 2026-12-18 : Sunglasses rotation
# 轮换判据（picks.json 各类目最新 added_date）: Reading 2026-12-14 / Blue Light 2026-12-12 / Sunglasses 2026-12-10
# -> 最久未更新的是 Sunglasses，故本轮走 Sunglasses（任务书里的"当前应轮 Blue Light"已过期）。
# 新增：TURBOPEP B0H9KR6S12 (Amazon's Choice Overall Pick) + KALIYADI B07MW4R1X3
# 剔除：B0BKSKCYX7 FEIDUSUN（该分类 added_date 最早 2026-12-04）
#       B0BCHLK2R6 WMP（12-10 并列；两款新入品已覆盖 $15-17 偏光平价带，保留 Maui Jim 作为页面上唯一的高价单副/PolariedPlus2 技术带）
# 保持每类 3 款
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B0BKSKCYX7', 'B0BCHLK2R6'}

NEW = [
    {
        'category': 'Sunglasses',
        'name': 'TURBOPEP Polarized Sunglasses Men and Women Sun Glasses UV Protection For Fishing',
        'asin': 'B0H9KR6S12',
        'price': 16.99,
        'img_url': 'https://m.media-amazon.com/images/I/71kHUXKF7aL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0H9KR6S12?tag=' + TAG,
        'source': 'search-card-img',
        'blurb': (
            "A five-pair value pack at $16.99 (43 percent off the $29.99 list on a limited-time deal) "
            "rated 4.7 stars from 378 ratings with 2K-plus bought in the past month, a #18 rank in "
            "Amazon's Men's Sunglasses chart and an Amazon's Choice Overall Pick badge; TURBOPEP sets "
            "polarized triacetate-cellulose lenses with a UV-protection coating in a plastic rectangular "
            "frame sized at 60 mm lenses on a 15 mm bridge with 145 mm arms, supplied in five colourways "
            "(black/grey, black/ice blue, black/red, black/dark blue and brown) - the listing claims UV "
            "protection without quoting a UV400 rating."),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:50',
    },
    {
        'category': 'Sunglasses',
        'name': "KALIYADI Polarized Sunglasses for Men and Women Semi-Rimless Frame Driving Sun glasses UV Blocking",
        'asin': 'B07MW4R1X3',
        'price': 15.98,
        'img_url': 'https://m.media-amazon.com/images/I/61KQXq71FJL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B07MW4R1X3?tag=' + TAG,
        'source': 'search-card-img',
        'blurb': (
            "A two-pair pack at $15.98 (11 percent off the $17.99 list on a limited-time deal) rated 4.5 "
            "stars from 43,479 ratings with 5K-plus bought in the past month and a #6 rank in Amazon's "
            "Men's Sunglasses chart plus #9 in Women's; KALIYADI pairs one full-rim matte black square "
            "frame with one semi-rimless silver-rim frame, both carrying polycarbonate polarized lenses "
            "under a UV-protection coating in 51 mm lenses on a 21 mm bridge with 144 mm arms at a listed "
            "0.8 oz, with two microfiber pouches and cloths in the box and a Global Recycled Standard "
            "claim of at least 50 percent recycled material."),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:50',
    },
]


def main():
    data = json.loads(PICKS.read_text(encoding='utf-8'))
    kept = [p for p in data if p.get('asin') not in DROP]
    removed = [p['asin'] for p in data if p.get('asin') in DROP]

    existing = {p.get('asin') for p in kept}
    added = []
    for item in NEW:
        if item['asin'] in existing:
            continue
        kept.append(item)
        added.append(item['asin'])

    final, dropped_over = [], []
    cats = {}
    for p in kept:
        cats.setdefault(p.get('category'), []).append(p)
    for cat in cats:
        items = cats[cat]
        if len(items) > 3:
            items = sorted(items, key=lambda x: x.get('added_date', ''), reverse=True)[:3]
            for p in cats[cat]:
                if p not in items:
                    dropped_over.append(p['asin'])
        final.extend(sorted(items, key=lambda x: x.get('added_date', '')))

    PICKS.write_text(json.dumps(final, ensure_ascii=False, indent=2), encoding='utf-8')

    counts = {}
    for p in final:
        counts[p.get('category')] = counts.get(p.get('category'), 0) + 1
    print('total:', len(final), '| before:', len(data))
    print('added:', added)
    print('removed:', removed, '| overflow-dropped:', dropped_over)
    print('per-category:', counts)
    for p in final:
        print('  ', p['category'], p['asin'], p['price'], p['added_date'], p['name'][:55])


if __name__ == '__main__':
    main()
