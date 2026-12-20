# -*- coding: utf-8 -*-
# Picks refresh 2026-12-20 : Blue Light rotation
# 轮换判据（picks.json 各类目最新 added_date）: Blue Light 2026-12-12 / Reading 2026-12-14 / Sunglasses 2026-12-18
# -> 最久未更新的是 Blue Light，本轮走 Blue Light。
# 新增：ANRRI B07GRPXNX4 (Amazon's Choice, 34,412 ratings) + ANYLUV B07RGHSMGF (4K+ bought, #23)
# 剔除：B077QDGWX8 Horus X（该分类 added_date 最早 2026-12-07）
#       B0D8VZ1395 ANYLUV（12-12 并列，评论 1,455 最弱；且与新品 B07RGHSMGF 同为 Al-Mg 金属+清透镜片，重复）
# 保持每类 3 款
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B077QDGWX8', 'B0D8VZ1395'}

NEW = [
    {
        'category': 'Blue Light',
        'name': 'Blue Light Glasses for Men Women, Lightweight Computer Glasses',
        'asin': 'B07GRPXNX4',
        'price': 25.95,
        'img_url': 'https://m.media-amazon.com/images/I/51xx2lqShfL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B07GRPXNX4?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "An Amazon's Choice clear-lens pair at $25.95 with no listed discount or coupon, rated 4.5 stars "
            "from 34,412 ratings with 1K-plus bought in the past month and a #51 rank in Amazon's Computer "
            "Blue Light Blocking Glasses chart (#14,274 in Health & Household); ANRRI sets a full-rim "
            "rectangular TR90 frame with polycarbonate lenses it says filter blue light and reduce screen "
            "glare without the yellow tint of amber pairs, sized at 52 mm lenses by 44 mm high on a 19 mm "
            "bridge with 145 mm arms across a 143 mm frame width. The listing markets an 18 g flexible "
            "'Areolite' build while the item-weight field reads 0.635 oz, and it claims UV protection plus "
            "anti-glare and scratch-resistant coatings without quoting a UV400 rating or a blocking "
            "percentage - the box adds a blue-light test card, case and cleaning cloth, backed by a lifetime "
            "warranty and free returns through January 31, 2027."),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:40',
    },
    {
        'category': 'Blue Light',
        'name': 'Blue Light Blocking Glasses Men Computer Gaming Glasses Lightweight Al-Mg Metal Anti Eyestrain Eye Protection',
        'asin': 'B07RGHSMGF',
        'price': 24.99,
        'img_url': 'https://m.media-amazon.com/images/I/71bJg5w-gAL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B07RGHSMGF?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "The metal-frame option at $24.99 with no listed discount, rated 4.4 stars from 14,835 ratings "
            "with 4K-plus bought in the past month and a #23 rank in Amazon's Computer Blue Light Blocking "
            "Glasses chart (#8,559 in Health & Household) - the listing carries no Amazon's Choice badge. "
            "ANYLUV quotes an overall 45 percent blue-block rate on a low-colour-distortion polycarbonate "
            "lens, the trade-off that keeps screen colour close to normal where a red-tinted pair does not, "
            "in a full-rim square Al-Mg metal frame with clear lenses sized at 56 mm lenses by 48 mm high on "
            "a 17 mm bridge with 135 mm arms. It quotes no UV400 rating, the 6.8 oz item-weight field looks "
            "like a shipping weight rather than a frame weight, and the box is a folding triangular gift "
            "case backed by brand after-sales service rather than a stated warranty period."),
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
