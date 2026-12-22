# -*- coding: utf-8 -*-
# Picks refresh 2026-12-22 : Reading rotation
# 轮换判据（picks.json 各类目最新 added_date）: Blue Light 2026-12-20 / Reading 2026-12-14 / Sunglasses 2026-12-18
# -> 最久未更新的是 Reading，本轮走 Reading（12-20 刚做过 Blue Light）。
# 新增：JJWELL B0CC5S7WFJ (Amazon's Choice, 4.6/404, 1K+ bought, #21) + Boost Eyewear B07RYP78XQ (4.5/38,911, 500+ bought, #62)
# 剔除：B01N0TPHAE GUNNAR（该分类 added_date 最早 2026-12-08）
#       B0G4M72F43 AIMISUV（12-14 并列；与 B0C3QYFYNL 并列时后者带 Amazon's Choice 且 4.6 星，信号更强）
# 保持每类 3 款
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B01N0TPHAE', 'B0G4M72F43'}

NEW = [
    {
        'category': 'Reading',
        'name': "JJWELL 3 Pack Reading Glasses for Men Blue Light Blocking with Spring Hinge | Anti Eyestrain Dryness UV, Large Wide Square Readers for Men, Two Tone Computer Reader Glasses (1.5)",
        'asin': 'B0CC5S7WFJ',
        'price': 21.99,
        'img_url': 'https://m.media-amazon.com/images/I/61e+wxWmXBL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0CC5S7WFJ?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "An Amazon's Choice three-pack at $21.99 with no listed discount, rated 4.6 stars from 404 ratings "
            "with 1K-plus bought in the past month and a #21 rank in Amazon's Reading Glasses chart (#5,590 in "
            "Health & Household); JJWELL builds a large wide square full-rim frame it calls acetate fibre with "
            "spring hinges and clear acrylic lenses, quoting 100 percent anti-blue-light plus UV400 UVA/UVB "
            "protection without a wavelength or a blocking curve, sized at 2.1 inch lenses on a 0.75 inch bridge "
            "with 5.7 inch arms in a two-tone finish at the +1.50 shown, with strengths running 1.00 to 4.00 "
            "diopters and returns open through January 31, 2027. The listing states no warranty period, its "
            "4.6 oz item-weight field reads like a shipping weight rather than a frame weight, and the spec "
            "table lists lens type as glass where the bullets say acrylic."),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:45',
    },
    {
        'category': 'Reading',
        'name': 'Boost Eyewear Reading Glasses, 6 Pairs with Spring Hinges in Black, Tortoise, Blue, Red - For Men, Women (+1.50)',
        'asin': 'B07RYP78XQ',
        'price': 12.99,
        'img_url': 'https://m.media-amazon.com/images/I/71v8Er-oGYL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B07RYP78XQ?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "A six-pair value pack at $12.99 ($2.17 a pair) rated 4.5 stars from 38,911 ratings with 500-plus "
            "bought in the past month and a #62 rank in Amazon's Reading Glasses chart (#11,538 in Health & "
            "Household), carrying a Small Business badge but no Amazon's Choice; Boost Eyewear supplies six "
            "rectangular satin-finish polycarbonate readers in black, tortoise, blue and red at one strength "
            "with two microfiber cloths, on spring-loaded temple hinges with lenses and frames it says were "
            "tested for shatter resistance, sized at 55 mm lenses on a 16 mm bridge with 105 mm arms across a "
            "133 mm frame width at the +1.50 shown, with 5 percent off two items and free refund or "
            "replacement until January 31, 2027. The listing makes no blue-light blocking claim and quotes no "
            "UV400 rating - only an ultra violet protection coating - and its 5.6 oz item weight again reads "
            "as a shipping figure."),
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
