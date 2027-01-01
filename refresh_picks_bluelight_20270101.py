# -*- coding: utf-8 -*-
# Picks refresh 2027-01-01 : Blue Light rotation
# 轮换判据（picks.json 各类目最新 added_date）: Blue Light 2026-12-26 / Reading 2026-12-28 / Sunglasses 2026-12-30
# -> 最久未更新的是 Blue Light，故本轮走 Blue Light。
# 新增：Gaoye  B0D9HRSR11 ($9.99, list $15.99 -38%, #1 Best Seller in Men's Eyewear Frames, 4.4/7,068, 20K+ bought, TR90 frame)
#       livho  B0GX7VNBFF ($16.99, list $23.99 -29%, Amazon's Choice, #21 Computer Blue Light Blocking Glasses, 4.3/48, 3K+ bought, stainless steel)
# 剔除：B07RGHSMGF ANYLUV（12-20 入列，最早）+ B0B2R4NR2F Oilway（12-26 入列，$8.99 预算位已被 Gaoye $9.99 取代）；
#       并列 12-26 的 GUNNAR B07BSSX9Z6 保留为新页面唯一的琥珀色/高价技术锚点（450nm 65%），价格阶梯 $9.99 / $16.99 / $49.99，每类 3 款。
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B07RGHSMGF', 'B0B2R4NR2F'}

NEW = [
    {
        'category': 'Blue Light',
        'name': 'Gaoye Blue Light Blocking Glasses',
        'asin': 'B0D9HRSR11',
        'price': 9.99,
        'img_url': 'https://m.media-amazon.com/images/I/71jUwSeG4XL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0D9HRSR11?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "The budget volume leader at $9.99 with 38 percent off the $15.99 list, rated 4.4 stars from 7,068 "
            "ratings with 20K-plus bought in the past month, carrying a #1 Best Seller badge in Men's Eyewear "
            "Frames and ranked #347 in Clothing, Shoes & Jewelry overall; Gaoye builds a full-rim square frame "
            "in TR90 with polycarbonate lenses it calls HD and anti-reflective, quoting UV400 protection and "
            "high-transmittance clear lenses rather than any blocking percentage or wavelength, sized at 5.2 cm "
            "lenses 41 mm high on a 15 mm bridge in a black-and-transparent colourway, first listed on June 15, "
            "2026. The listing states no warranty period, only a worry-free support promise, quotes no blocking "
            "curve, its 2.82 oz item-weight field reads like a shipping figure rather than a frame weight, and "
            "the variant data disagrees on pack count, with the colour label reading 1 Pack while the style "
            "number and Number of Items both say 2 pack."
        ),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:45',
    },
    {
        'category': 'Blue Light',
        'name': 'livho TrueSteel Blue Light Blocking Glasses for Men -Light & Sturdy Metal',
        'asin': 'B0GX7VNBFF',
        'price': 16.99,
        'img_url': 'https://m.media-amazon.com/images/I/81f2WPyMXQL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0GX7VNBFF?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "The metal-frame mid option at $16.99 with 29 percent off the $23.99 list, rated 4.3 stars from 48 "
            "ratings with 3K-plus bought in the past month, carrying an Amazon's Choice badge and a #21 rank in "
            "Amazon's Computer Blue Light Blocking Glasses chart (#1,080 in Electronics); livho's TrueSteel "
            "quotes 0.81 oz in a slim rectangular stainless steel frame with adjustable nose pads and soft "
            "silicone temple tips, opens each rim with a single screw so the polycarbonate lenses can be "
            "swapped without replacing the frame, and ships with a foldable hard case and cleaning cloth, "
            "sized at 45 mm lenses on a 14 mm bridge with 14 cm arms in black, first listed on August 9, 2026. "
            "Its bullets claim only that the lenses filter blue light, reduce glare and filter UV rays, with no "
            "blocking percentage, no wavelength and no UV400 rating, the 5.3 oz item-weight field contradicts "
            "the 0.81 oz claim and reads as a shipping figure, and the page states no warranty period beyond "
            "Amazon's free returns."
        ),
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
