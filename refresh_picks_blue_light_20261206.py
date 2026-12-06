# -*- coding: utf-8 -*-
# Picks refresh 2026-12-06 : Blue Light rotation
# - add MEETSUN B087THJC2C + AOMASTE B07Z8PHTSS
# - drop B0DGPBRHSW (oldest, added 2026-11-26) and B07GRPXNX4 (same-day tie with
#   B0GYNHV54F, weaker rank #65 vs #5 and fewer ratings) -> keeps 3 per category
# Data source: 2026-12-06 browser DOM on amazon.com/s?k=blue+light+blocking+glasses
#   + detail pages (price / ratings / rank cross-checked via web_fetch of /dp/ pages).
# Image URL = #landingImage data-old-hires, normalised to /images/I/XXX._AC_SL1500_.jpg
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
CAT = 'Blue Light'
TARGET = 3
NOW = datetime.datetime.now()
TODAY = NOW.strftime('%Y-%m-%d')
STAMP = NOW.strftime('%Y-%m-%d %H:%M')

NEW = [
    {
        'category': CAT,
        'name': 'MEETSUN Blue Light Blocking Glasses, Anti Eye Strain Headache (Sleep Better), Computer Reading Glasses UV400 Transparent Lens (Black+Leopard+Tortoise, 53)',
        'asin': 'B087THJC2C',
        'price': 14.98,
        'img_url': 'https://m.media-amazon.com/images/I/71elCVUx43L._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B087THJC2C?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            'A $14.98 three-pack of Black, Leopard and Tortoise frames (about $4.99 a pair) rated 4.4 '
            "stars from 46,866 ratings with 500-plus bought in the past month and a #74 rank in Amazon's "
            'Computer Blue Light Blocking Glasses chart; the listing specs a lightweight plastic full-rim '
            'square frame sized at 53 mm lenses by 42 mm high on a 13 mm bridge with 140 mm temples and a '
            '140 mm frame width, and transparent low-colour-shift lenses it calls shock resistant and '
            'non-fragile behind UV400 protection, though it never quotes a blue-light blocking percentage.'),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': STAMP,
    },
    {
        'category': CAT,
        'name': 'AOMASTE Blue Light Blocking Glasses Anti Eyestrain Computer Gaming Glasses, Vintage Half Frame UV Clear Lens for Women Men',
        'asin': 'B07Z8PHTSS',
        'price': 9.99,
        'img_url': 'https://m.media-amazon.com/images/I/61-0EpsPCGL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B07Z8PHTSS?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': (
            'A $9.99 semi-rimless pair (44 percent off the $17.99 list; $12.99 without Prime) rated 4.4 '
            "stars from 19,473 ratings with 2K-plus bought in the past month and a #16 rank in Amazon's "
            'Computer Blue Light Blocking Glasses chart; the listing pairs a matte black-and-silver plastic '
            'half-frame in a rounded vintage shape weighing 1.58 oz with clear polycarbonate lenses, sized '
            'at 51 mm lenses by 46 mm high on a 21 mm bridge with 140 mm temples and a 144 mm frame width, '
            'and ships with a lens wipe, pouch and paper box - it claims blue-light filtering and a UV clear '
            'lens without quoting a blocking percentage or a UV400 rating.'),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': STAMP,
    },
]

DROP = {'B0DGPBRHSW', 'B07GRPXNX4'}


def main():
    data = json.loads(PICKS.read_text(encoding='utf-8'))
    before = len(data)

    kept = [p for p in data if p.get('asin') not in DROP]
    removed = [(p['asin'], p.get('added_date')) for p in data if p.get('asin') in DROP]

    known = {p.get('asin') for p in kept}
    added = []
    for item in NEW:
        if item['asin'] in known:
            continue
        kept.append(item)
        added.append(item['asin'])

    # safety net: enforce 3 per category, newest kept
    final, over = [], []
    cats = {}
    for p in kept:
        cats.setdefault(p.get('category'), []).append(p)
    for cat, items in cats.items():
        if len(items) > TARGET:
            keep = sorted(items, key=lambda x: x.get('added_date', ''), reverse=True)[:TARGET]
            for p in items:
                if p not in keep:
                    over.append(p['asin'])
            items = keep
        final.extend(sorted(items, key=lambda x: x.get('added_date', '')))

    PICKS.write_text(json.dumps(final, ensure_ascii=False, indent=1), encoding='utf-8')

    print('picks.json: %d -> %d' % (before, len(final)))
    print('added:', added)
    print('removed:', removed, '| overflow:', over)
    for c in ('Blue Light', 'Reading', 'Sunglasses'):
        items = [p for p in final if p.get('category') == c]
        print('  [%s] %d: ' % (c, len(items)) + ', '.join('%s(%s)' % (p['asin'], p.get('added_date')) for p in items))
    if len(final) != 9:
        print('WARN: expected 9 items total')


if __name__ == '__main__':
    main()