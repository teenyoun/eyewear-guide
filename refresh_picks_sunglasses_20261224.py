# -*- coding: utf-8 -*-
# Picks refresh 2026-12-24 : Sunglasses rotation
# 轮换判据（picks.json 各类目最新 added_date）: Sunglasses 2026-12-18 / Blue Light 2026-12-20 / Reading 2026-12-22
# -> 最久未更新的是 Sunglasses，故本轮走 Sunglasses（任务书里的"当前应轮 Blue Light"是 12-20 那轮的说法，已过期）。
# 新增：LUENX  B08R5DZKY9 ($16.99, 4.5/8,900, 9K+ bought, BSR #2 Men's Sunglasses)
#       ZENOTTIC B07FGVCGVF ($33.99, 4.4/21,977, 3K+ bought, BSR #11 Men's Sunglasses)
# 剔除：B0H9KR6S12 TURBOPEP + B07MW4R1X3 KALIYADI（均为 12-18 批次；两款新入品同为偏光 TAC 单副，
#       已覆盖 $17-$34 单副带，沿用 12-18 的先例保留 Maui Jim 作为页面唯一 PolariedPlus2 高价技术锚点）
# 保持每类 3 款
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B0H9KR6S12', 'B07MW4R1X3'}

NEW = [
    {
        'category': 'Sunglasses',
        'name': 'LUENX Aviator Polarized Sunglasses for Men: Square UV400 Driving',
        'asin': 'B08R5DZKY9',
        'price': 16.99,
        'img_url': 'https://m.media-amazon.com/images/I/71mEt6+29uL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B08R5DZKY9?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "$16.99 with no listed discount, rated 4.5 stars from 8,900 ratings with 9K-plus bought in the "
            "past month and a #2 rank in Amazon's Men's Sunglasses chart (#1,253 in Clothing, Shoes & Jewelry) "
            "- the strongest sales signal of the three picks here, though the listing carries no Amazon's "
            "Choice badge. LUENX builds an oversized square aviator in TAC polarized lenses under a "
            "UV-protection coating it quotes as UV400, on a matte striped frame with one-piece plastic "
            "temples, reinforced metal hinges and adjustable silicone nose pads, sized at 61 mm lenses on a "
            "15 mm bridge with 145 mm arms across a 148 mm frame width, boxed with a soft cloth, pouch, "
            "carton and polarized test card. The spec table lists the frame material as metal where the "
            "bullets describe plastic temples, no warranty period is stated, and the 3.17 oz item weight "
            "reads like a shipping figure rather than a frame weight."
        ),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:50',
    },
    {
        'category': 'Sunglasses',
        'name': 'ZENOTTIC Polarized Sunglasses for Men Lightweight TR90 Frame UV400 Protection Square Sun Glasses',
        'asin': 'B07FGVCGVF',
        'price': 33.99,
        'img_url': 'https://m.media-amazon.com/images/I/71fLXt38SsL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B07FGVCGVF?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "$33.99 with no listed discount, rated 4.4 stars from 21,977 ratings with 3K-plus bought in the "
            "past month and a #11 rank in Amazon's Men's Sunglasses chart (#5,924 in Clothing, Shoes & "
            "Jewelry), carrying no Amazon's Choice badge. ZENOTTIC sets TAC polarized lenses in a square "
            "TR90 frame with flex hinges and non-slip nose pads, quoting UV400 protection that blocks UVA, "
            "UVB and UVC up to 400 nm, sized at 60 mm lenses by 48 mm high on an 18 mm bridge with 135 mm "
            "temples across a 140 mm frame length, and ships it with a microfiber pouch, polarized test "
            "card and glasses case. The listing photo shows the temple marked CAT.3 Polarised, no warranty "
            "period is stated, the 3.17 oz item weight again reads like a shipping figure, and Amazon "
            "lists two other sellers offering it new or used from $32.29."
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
