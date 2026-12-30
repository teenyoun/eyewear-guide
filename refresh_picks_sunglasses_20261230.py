# -*- coding: utf-8 -*-
# Picks refresh 2026-12-30 : Sunglasses rotation
# 轮换判据（picks.json 各类目最新 added_date）: Blue Light 2026-12-26 / Reading 2026-12-28 / Sunglasses 2026-12-24
# -> 最久未更新的是 Sunglasses，故本轮走 Sunglasses（任务书写的"当前应轮 Blue Light"是 12-26 那轮的说法，已过期）。
# 新增：Lamicall B0DYV736NT ($21.99, list $25.99 -15%, AC + Best Seller in Powersports Sunglasses #1, 4.4/2,148, 4K+ bought)
#       SUNGAIT  B01LYQK0YX ($16.99, AC, 4.5/27,254, 1K+ bought, #25 Men's Sunglasses, Al-Mg alloy frame)
# 剔除：B08R5DZKY9 LUENX + B07FGVCGVF ZENOTTIC（12-24 同批入列）；沿用 12-24 先例保留 Maui Jim B002FU6UDO
#       作为页面唯一 PolarizedPlus2 高价技术锚点（$179），保持每类 3 款、价格阶梯 $16.99 / $21.99 / $179。
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B08R5DZKY9', 'B07FGVCGVF'}

NEW = [
    {
        'category': 'Sunglasses',
        'name': 'Lamicall 24g Polarized Sports Sunglasses for Men Women - UV400 Protection Sun Glasses for Baseball Running Cycling Fishing',
        'asin': 'B0DYV736NT',
        'price': 21.99,
        'img_url': 'https://m.media-amazon.com/images/I/51QRgSdOm4L._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0DYV736NT?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "The wrap-frame option at $21.99 with 15 percent off the $25.99 list, rated 4.4 stars from 2,148 ratings "
            "with 4K-plus bought in the past month, carrying an Amazon's Choice badge and a Best Seller label as the "
            "#1 in Powersports Sunglasses (#279 in Automotive overall); Lamicall builds a semi-rimless TR90 frame it "
            "quotes at 24 g around one cylindrical TAC polarized lens that it rates at 99.9 percent UV400 protection, "
            "with air holes at both lens edges to keep the shield from fogging, three-level adjustable nose pads, "
            "silicone temples, and a hardshell clip case with microfiber cloth, pouch, manual and polarized test "
            "paper in the box. The listing quotes no lens width, bridge or temple measurement, its 6 oz item-weight "
            "field reads like a shipping figure against the 24 g claim, and the 2-year warranty is stated in the "
            "spec table rather than the bullets."
        ),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:50',
    },
    {
        'category': 'Sunglasses',
        'name': 'SUNGAIT Ultra Lightweight Rectangular Polarized Sunglasses Men UV400 Protection',
        'asin': 'B01LYQK0YX',
        'price': 16.99,
        'img_url': 'https://m.media-amazon.com/images/I/51BDws-WvKL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B01LYQK0YX?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "The metal-frame value pick at $16.99 with no listed discount, rated 4.5 stars from 27,254 ratings with "
            "1K-plus bought in the past month and a #25 rank in Amazon's Men's Sunglasses chart (#11,911 in Clothing, "
            "Shoes & Jewelry), carrying an Amazon's Choice badge; SUNGAIT builds a full-rim rectangular frame in "
            "Al-Mg alloy with composite UV400 polarized lenses under a UV protection coating, sized at 62 mm lenses "
            "42 mm high on a 16 mm bridge with 135 mm temples in a gunmetal frame with grey lenses, first listed on "
            "October 5, 2016. The listing quotes no warranty period and names the lens only as composite-UV400 "
            "without a polymer, its 2.82 oz item-weight field reads like a shipping figure rather than a frame "
            "weight, and the page offers free refund or replacement through January 31, 2027."
        ),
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
