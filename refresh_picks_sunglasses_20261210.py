# -*- coding: utf-8 -*-
# Picks refresh 2026-12-10 : Sunglasses rotation
# - add Maui Jim B002FU6UDO + WMP B0BCHLK2R6
# - drop ZENOTTIC B07FGVCGVF (oldest, 2026-11-24) and LUENX B01N4M5U1W (tie 12-04, weaker signal than FEIDUSUN #1 Best Seller)
# keeps 3 items per category
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B07FGVCGVF', 'B01N4M5U1W'}

NEW = [
    {
        'category': 'Sunglasses',
        'name': "Maui Jim Polarized Men's and Women's Hookipa Rectangular Sunglasses",
        'asin': 'B002FU6UDO',
        'price': 179.00,
        'img_url': 'https://m.media-amazon.com/images/I/51Crdpfs0XL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B002FU6UDO?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            'A $179 PolarizedPlus2 pair (22 percent off the $229 list) rated 4.5 stars from 2,459 '
            'ratings with 300-plus bought in the past month and a #205 rank in '
            "Amazon's Men's Sunglasses chart; the Hookipa builds a medium-fit injected-nylon "
            'rectangular frame weighing 18.42 g around Neutral Grey lenses that Maui Jim rates at '
            '100 percent UVA and UVB protection while it says they cut glare and blue light, sized '
            'at 64 mm lenses on a 14 mm bridge.'),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:40',
    },
    {
        'category': 'Sunglasses',
        'name': "WMP Nick Men's Polarized Sunglasses, Square Frame, UV400",
        'asin': 'B0BCHLK2R6',
        'price': 49.00,
        'img_url': 'https://m.media-amazon.com/images/I/61UFAZx360L._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0BCHLK2R6?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            'A $49 square acetate frame rated 4.4 stars from 1,623 ratings with 1K-plus bought in '
            "the past month and a #13 rank in Amazon's Men's Sunglasses chart; WMP specs a TAC "
            'polarized lens under a UV400 rating it says blocks 100 percent of UVA and UVB, an '
            'acetate-and-TR90 frame with a metal core and five-barrel hinges, sized at 51 mm lenses '
            'by 44 mm high on a 21 mm bridge with 141 mm temples across a 132 mm hinge-to-hinge '
            'frame width.'),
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
