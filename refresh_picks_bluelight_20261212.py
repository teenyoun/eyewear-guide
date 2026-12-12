# -*- coding: utf-8 -*-
# Picks refresh 2026-12-12 : Blue Light rotation
# - add TIJN B0GYNHV54F + ANYLUV B0D8VZ1395
# - drop AOMASTE B07Z8PHTSS (oldest, 2026-12-06) and ORANZI B0DFMBLS6K
#   (tie 12-07, weaker signal: 455 ratings vs 16,455 on Horus X)
# keeps 3 items per category
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B07Z8PHTSS', 'B0DFMBLS6K'}

NEW = [
    {
        'category': 'Blue Light',
        'name': "TIJN Sleep Glasses with Blue Green Light Blocking, Red Light Lens for Computer Gaming, Screen Fatigue & UV Protection",
        'asin': 'B0GYNHV54F',
        'price': 17.99,
        'img_url': 'https://m.media-amazon.com/images/I/51qM2k2dRsL._SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0GYNHV54F?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "The cheapest way into heavy filtering: $17.99 (40 percent off the $29.99 list on a limited-time "
            "deal) rated 4.4 stars from 53,277 ratings with 600-plus bought in the past month and a #8 rank in "
            "Amazon's Computer Blue Light Blocking Glasses chart, carrying an Amazon's Choice badge. TIJN builds "
            'a medium unisex square frame in plastic weighing 1.41 oz with red-tinted plastic lenses aimed at the '
            'blue and blue-green output of screens for evening use, sized at 5.3 cm lenses by 42 mm high on an '
            '18 mm bridge with 14 cm temples across a 13.5 cm frame width. The listing quotes no blocking '
            'percentage and claims UV protection without a UV400 rating, and TIJN notes the tint shifts screen '
            'colour - fine for streaming and email, not for colour-critical work.'),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:40',
    },
    {
        'category': 'Blue Light',
        'name': "ANYLUV Blue Light Glasses Men, Metal Computer Gaming Glasses, Blue Light Blocking Clear Lens, 22.6g Al-Mg Metal Frame, Gift-Ready Kit Black/Clear",
        'asin': 'B0D8VZ1395',
        'price': 20.69,
        'img_url': 'https://m.media-amazon.com/images/I/611in39BilL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0D8VZ1395?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            "A clear-lens pair that does not colour-shift the screen: $20.69 (14 percent off the $23.99 typical "
            'price on a limited-time deal) rated 4.4 stars from 1,455 ratings with 6K-plus bought in the past '
            "month and a #4 rank in Amazon's Computer Blue Light Blocking Glasses chart. ANYLUV sets a 22.6 g "
            'aluminium-magnesium metal frame with spring hinges and adjustable nose pads around polycarbonate '
            'lenses it says filter up to 45 percent of high-energy blue-violet light under a UV400 rating, sized '
            'at 5.8 cm lenses by 45 mm high on an 18 mm bridge with 14 cm temples across a 14.8 cm frame width, '
            'and the gift box adds a foldable hard case, dust pouch and microfiber cloth.'),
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
