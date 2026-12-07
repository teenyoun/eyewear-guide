import json, pathlib

ROOT = pathlib.Path(__file__).parent
P = ROOT / 'picks.json'
data = json.loads(P.read_text(encoding='utf-8'))

# 本轮 Blue Light 轮换：保留 AOMASTE（12-06，#16/2K+ 月销，信号最强），
# 移出 added_date 最早的 TIJN（11-30）与信号较弱的 MEETSUN（12-06，#74/500+）。
DROP = {'B0GYNHV54F', 'B087THJC2C'}
data = [p for p in data if p['asin'] not in DROP]

new = [
    {
        "category": "Blue Light",
        "name": "ORANZI 98.6% Blue Light Blocking Glasses for Computer Gaming Anti Eyestrain",
        "asin": "B0DFMBLS6K",
        "price": 8.98,
        "img_url": "https://m.media-amazon.com/images/I/817Mo5Im12L._AC_SL1500_.jpg",
        "link_url": "https://www.amazon.com/dp/B0DFMBLS6K?tag=eyewearguide-20",
        "source": "landingImage-hires",
        "blurb": "A two-pack at $8.98 (10 percent off the $9.99 typical price, so $4.49 a pair) rated 4.5 stars from 455 ratings with 1K-plus bought in the past month and a #59 rank in Amazon's Computer Blue Light Blocking Glasses chart; ORANZI builds it on a 19.87 g TR90 frame with polycarbonate amber lenses it rates at 98.6 percent blue-light blocking under UV400, in a square full-rim shape sized at 52 mm lenses by 42 mm high on a 14 mm bridge with 140 mm arms and a 140 mm frame width, and the box adds a case, anti-fog cloth and screen protector.",
        "added_date": "2026-12-07",
        "img_ok": True,
        "link_ok": True,
        "last_checked": "2026-12-07 16:45"
    },
    {
        "category": "Blue Light",
        "name": "Horus X Amber Blue Light Glasses Men Women, Gaming & Computer Glasses",
        "asin": "B077QDGWX8",
        "price": 36.90,
        "img_url": "https://m.media-amazon.com/images/I/51SS2heiMNL._AC_SL1500_.jpg",
        "link_url": "https://www.amazon.com/dp/B077QDGWX8?tag=eyewearguide-20",
        "source": "landingImage-hires",
        "blurb": "A $36.90 amber-lens pair rated 4.5 stars from 16,455 ratings and ranked #49 in Amazon's Computer Blue Light Blocking Glasses chart; Horus X specifies a 27 g polycarbonate rectangular full-rim frame with anti-reflective lenses it says filter 100 percent of blue light between 380 and 400 nm and 86 percent across 380-450 nm under UV400 protection, sized at 58 mm lenses by 44 mm high on a 15 mm bridge with 141 mm arms and a 143 mm frame width, with soft nose pads and a slim profile that sits under a gaming headset, plus a case in the box.",
        "added_date": "2026-12-07",
        "img_ok": True,
        "link_ok": True,
        "last_checked": "2026-12-07 16:45"
    },
]

data.extend(new)
P.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')

cats = {}
for p in data:
    cats.setdefault(p['category'], []).append((p['asin'], p['added_date']))
print('total=%d' % len(data))
for c in sorted(cats):
    print(c, len(cats[c]), sorted(cats[c], key=lambda x: x[1]))
