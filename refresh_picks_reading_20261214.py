# -*- coding: utf-8 -*-
# Picks refresh 2026-12-14 : Reading rotation
# 轮换判据：各类目最新 added_date —— Reading 2026-12-08 / Sunglasses 2026-12-10 / Blue Light 2026-12-12
# -> 最久未更新的是 Reading，故本轮走 Reading（任务书里的 "当前应轮 Blue Light" 已过期）。
# 新增：WEIMELTOY B0C3QYFYNL (Amazon's Choice) + AIMISUV B0G4M72F43
# 剔除：B07CXTZ3Y8（该分类 added_date 最早 2026-12-02）
#      B085RFBQ7W（12-08 并列，与新入两款 3 副装定位重复，保留 GUNNAR 单副高价带）
# 保持每类 3 款
import json, pathlib, datetime

ROOT = pathlib.Path(__file__).parent
PICKS = ROOT / 'picks.json'
TAG = 'eyewearguide-20'
TODAY = datetime.date.today().isoformat()

DROP = {'B07CXTZ3Y8', 'B085RFBQ7W'}

NEW = [
    {
        'category': 'Reading',
        'name': ("Blue Light Blocking Reading Glasses ,Men Half Frame Metal Computer Readers 1.5 "
                 "Black/Grey/Brown 3 Pack Stylish Spring Hinge Eyeglasses for men Blue Light Filter "
                 "Anti Eyestrain/Glare/UV,reading"),
        'asin': 'B0C3QYFYNL',
        'price': 11.99,
        'img_url': 'https://m.media-amazon.com/images/I/61Xwigxjo7L._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0C3QYFYNL?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': ("An Amazon's Choice three-pack at $11.99 ($4.00 a pair) rated 4.6 stars from 849 global "
                  "ratings with 600-plus bought in the past month and a #52 rank in Amazon's Reading Glasses "
                  'chart; WEIMELTOY pairs a metal half-frame with spring hinges and polycarbonate lenses '
                  'carrying an anti-reflective and UV-protection coating under a UV400 rating, claiming more '
                  'than 98 percent harmful blue light blocked without quoting a wavelength, and specs 50 mm '
                  'lenses on a 17 mm bridge with 145 mm arms in black, grey and brown at +1.50.'),
        'added_date': TODAY,
        'img_ok': True,
        'link_ok': True,
        'last_checked': TODAY + ' 09:45',
    },
    {
        'category': 'Reading',
        'name': ("Reading Glasses for Men, Spring Hinge Readers with Blue Light Blocking "
                 "Lightweight Comfortable"),
        'asin': 'B0G4M72F43',
        'price': 9.99,
        'img_url': 'https://m.media-amazon.com/images/I/71iMe8Vz5ZL._AC_SL1500_.jpg',
        'link_url': 'https://www.amazon.com/dp/B0G4M72F43?tag=' + TAG,
        'source': 'landingImage-hires',
        'blurb': ("The cheapest entry on this page at $9.99 (17 percent off the $11.99 list price) rated 4.4 "
                  "stars from 909 ratings with 800-plus bought in the past month and a #21 rank in Amazon's "
                  'Reading Glasses chart; AIMISUV builds a semi-rimless TR90 plastic frame with flexible spring '
                  'hinges around cellulose triacetate lenses it describes only as "blue light filter" - no '
                  'blocking percentage and no UV400 rating are quoted - sized at 50 mm lenses by 30 mm high on '
                  'a 20 mm bridge with 135 mm arms and a 140 mm frame width, sold as three pairs in Light '
                  'Black at the +2.0X strength shown.'),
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
