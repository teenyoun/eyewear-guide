# -*- coding: utf-8 -*-
# Picks refresh 2026-12-04 : Sunglasses rotation
# - add FEIDUSUN B0BKSKCYX7 + LUENX B01N4M5U1W
# - drop B01LYQK0YX (oldest, added 2026-10-27) and B08R5DZKY9 (brand duplication with new LUENX aviator)
# keeps 3 items per category
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B01LYQK0YX', 'B08R5DZKY9'}

NEW = [
    {
        'category': 'Sunglasses',
        'name': 'FEIDUSUN Sunglasses Men Polarized Sunglasses for Mens and Womens, Black Retro Sun Glasses Driving Fishing UV Protection',
        'asin': 'B0BKSKCYX7',
        'price': 9.99,
        'img_url': 'https://m.media-amazon.com/images/I/51ABDkq99LL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0BKSKCYX7?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            'A $9.99 pair (38 percent off the $15.99 list) holding the #1 Best Seller spot in '
            "Amazon's Men's Sunglasses chart, rated 4.4 stars from 5,408 ratings with 10K-plus bought "
            'in the past month; the listing pairs a matte black plastic retro square frame weighing '
            '1.06 oz with polarized TAC lenses it says block UVA and UVB rays, sized at 52 mm lenses '
            'on a 15 mm bridge with 143 mm arms.'),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:40',
    },
    {
        'category': 'Sunglasses',
        'name': 'LUENX Aviator Polarized Sunglasses Men Women Classic UV400 Driving',
        'asin': 'B01N4M5U1W',
        'price': 14.99,
        'img_url': 'https://m.media-amazon.com/images/I/81nAy8PPj6L._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B01N4M5U1W?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            'A $14.99 stainless-steel aviator rated 4.6 stars from 15,579 ratings with 400-plus bought '
            "in the past month and a #144 rank in Amazon's Men's Sunglasses chart; the listing specs a "
            '0.95 oz metal frame with adjustable silicone nose pads, TAC polarized lenses it says filter '
            '99 percent of glare under UV400 protection, 60 mm lenses on a 15 mm bridge with 145 mm '
            'temples, and a gift box with pouch, cloth, polarization test card and warranty card.'),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:40',
    },
]


def main():
    data = json.loads(PICKS.read_text(encoding='utf-8'))
    before = {(p['category'], p['asin']): p.get('added_date') for p in data}

    kept = [p for p in data if p.get('asin') not in DROP]
    removed = [p['asin'] for p in data if p.get('asin') in DROP]

    existing = {p.get('asin') for p in kept}
    added = []
    for item in NEW:
        if item['asin'] in existing:
            continue
        kept.append(item)
        added.append(item['asin'])

    # enforce 3 per category, newest kept
    final, dropped_over = [], []
    cats = {}
    for p in kept:
        cats.setdefault(p.get('category'), []).append(p)
    for cat, items in cats.items():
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
        if p['asin'] in added:
            print('NEW ->', p['asin'], p['price'], p['name'][:70])


if __name__ == '__main__':
    main()
