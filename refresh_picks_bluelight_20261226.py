# -*- coding: utf-8 -*-
# Picks refresh 2026-12-26 : Blue Light rotation
# 轮换判据（picks.json 各类目最新 added_date）: Blue Light 2026-12-20 / Reading 2026-12-22 / Sunglasses 2026-12-24
# -> 最久未更新的是 Blue Light，本轮走 Blue Light。
# 新增：Oilway B0B2R4NR2F (Amazon's Choice, 6,908 ratings, 4K+ bought/mo, #12) + GUNNAR Riot B07BSSX9Z6 (4.5*, 3,724 ratings, amber 65% @450nm)
# 剔除：B0GYNHV54F TIJN（该分类 added_date 最早 2026-12-12）
#       B07GRPXNX4 ANRRI（12-20 并列；与新品 Oilway 同为 composite/塑料全框清透镜片，价格却是 2.9 倍，重复）
# 保持每类 3 款
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B0GYNHV54F', 'B07GRPXNX4'}

NEW = [
    {
        'category': 'Blue Light',
        'name': 'Blue-Light Blocking Glasses Computer/Gaming/TV/Phones Glasses Anti Eyestrain Glasses for Women Men',
        'asin': 'B0B2R4NR2F',
        'price': 8.99,
        'img_url': 'https://m.media-amazon.com/images/I/61dmpT4OwnL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0B2R4NR2F?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "The budget pick at $8.99 with no listed discount or coupon, rated 4.5 stars from 6,908 ratings "
            "with 4K-plus bought in the past month and a #12 rank in Amazon's Computer Blue Light Blocking "
            "Glasses chart (#7,724 in Health & Household), carrying an Amazon's Choice badge; Oilway sets a "
            "full-rim square composite frame in black-and-transparent with polycarbonate clear lenses it says "
            "block harmful blue light from screens while keeping high light transmittance and no chromatic "
            "aberration, sized at 52 mm lenses on a 14 mm bridge with 140 mm arms. The listing quotes no "
            "blocking percentage, no wavelength and no UV400 or UV-protection claim at all, the 3.52 oz item "
            "weight sits on the package dimensions and reads as a shipping figure, and the bullet calling the "
            "frame PC material sits beside a spec table that lists it as composite; the box adds a protective "
            "case, backed by a lifetime breakage warranty and returns open through January 31, 2027."),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:45',
    },
    {
        'category': 'Blue Light',
        'name': 'GUNNAR - Premium Gaming and Computer Glasses - Blocks Blue Light - Riot',
        'asin': 'B07BSSX9Z6',
        'price': 49.99,
        'img_url': 'https://m.media-amazon.com/images/I/51L6sdVYSpL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B07BSSX9Z6?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "The premium amber option at $49.99 with no listed discount, rated 4.5 stars from 3,724 ratings "
            "with 500-plus bought in the past month and a #108 rank in Amazon's Computer Blue Light Blocking "
            "Glasses chart (#33,010 in Health & Household) - the listing carries no Amazon's Choice badge; "
            "GUNNAR's Riot pairs an amber-tinted polycarbonate lens with a wide rectangular polycarbonate "
            "full-rim frame, and the manufacturer's own tint chart puts the amber filter at 65 percent of blue "
            "light blocked at 450 nm, though the bullets and description quote no figure themselves and no "
            "UV400 claim appears anywhere on the page. The Measurements block contradicts itself - lens width "
            "reads 58 mm in the field and bullet but 57 mm in the embedded size string, temple length appears "
            "as 140 mm, 143 mm and 14.9 cm in three places, and one collapsed detail block lists a different "
            "ASIN (B0B35G66JM) than the B07BSSX9Z6 the URL and item details identify; weight is 0.917 oz, "
            "matching the 26 g in the description, and the box adds a microfiber pouch and cleaning cloth "
            "under a one-year warranty and 30-day return policy."),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:45',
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
