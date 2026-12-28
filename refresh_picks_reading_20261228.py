# -*- coding: utf-8 -*-
# Picks refresh 2026-12-28 : Reading rotation
# 轮换判据（picks.json 各类目最新 added_date）: Blue Light 2026-12-26 / Sunglasses 2026-12-24 / Reading 2026-12-22
# -> 最久未更新的是 Reading，本轮走 Reading（12-26 刚做过 Blue Light）。
# 新增：NORPERWIS B0FQNK79XP (Amazon's Choice, 4.7/1,827, 2K+ bought, #2 Reading Glasses, 5 pairs $8.99)
#       CCVOO B08CR9GRM1 (Amazon's Choice, 4.5/4,217, 3K+ bought, #3 Reading Glasses, women 5-pack $13.99)
# 剔除：B0C3QYFYNL WEIMELTOY（该分类 added_date 最早 2026-12-14）
#       B07RYP78XQ Boost Eyewear（12-22 并列；与新品 NORPERWIS 同为无蓝光宣称的黑色平价多副装，重复；
#                                 保留 JJWELL 以维持 UV400/蓝光 与 $21.99 价位段）
# 保持每类 3 款
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B0C3QYFYNL', 'B07RYP78XQ'}

NEW = [
    {
        'category': 'Reading',
        'name': 'Reading Glasses 5 Pairs Quality Readers Spring Hinge Glasses for Reading for Men and Women (5BLACK, 2.00)',
        'asin': 'B0FQNK79XP',
        'price': 8.99,
        'img_url': 'https://m.media-amazon.com/images/I/61tDbKnD7UL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0FQNK79XP?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "The budget five-pack at $8.99 in a limited-time deal (10 percent off the $9.99 typical price, "
            "$1.80 a pair), rated 4.7 stars from 1,827 ratings with 2K-plus bought in the past month and a #2 "
            "rank in Amazon's Reading Glasses chart (#1,175 in Health & Household), carrying an Amazon's "
            "Choice badge; NORPERWIS builds a full-rim rectangular reader in a PC frame with AC lenses and "
            "spring hinges for narrow-to-medium head sizes, sized at 5.2 cm lenses on an 18 mm bridge with "
            "14 cm arms, and ships five black pairs at the +2.00 strength shown with a cleaning cloth in the "
            "box. The listing makes no blue-light blocking claim, quotes no UV400 rating and states no "
            "warranty period, and its 6.7 oz item weight reads like a shipping figure rather than a frame weight."),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:40',
    },
    {
        'category': 'Reading',
        'name': 'Reading Glasses for Women with Blue Light Filter | Eye Glasses, Blue Light Blocking, Cheaters',
        'asin': 'B08CR9GRM1',
        'price': 13.99,
        'img_url': 'https://m.media-amazon.com/images/I/81Jph1HFmkL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B08CR9GRM1?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "The women's five-pack at $13.99 regular, with a $9.99 Prime-member price listed as 29 percent "
            "off, rated 4.5 stars from 4,217 ratings with 3K-plus bought in the past month and a #3 rank in "
            "Amazon's Reading Glasses chart (#1,484 in Health & Household), carrying an Amazon's Choice "
            "badge; CCVOO (model 801) sets polycarbonate lenses with a blue light filter coating in a "
            "full-rim rectangular polycarbonate frame with spring hinges, in five mixed colourways at the "
            "+1.50 strength shown, sized at 50 mm lenses on a 14 mm bridge with 133 mm arms and a 133 mm "
            "frame width, first listed on November 27, 2026. Its bullets are generic copy that quotes no "
            "blocking percentage, no wavelength and no UV400 rating, the 5.6 oz item weight sits on a 6.1 x "
            "2.56 x 2.56 inch package and reads as a shipping figure, and returns run through January 31, 2027."),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:40',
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
