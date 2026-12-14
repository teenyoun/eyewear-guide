# -*- coding: utf-8 -*-
import urllib.request, re, json

UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/126.0 Safari/537.36')
cookie = 'i18n-prefs=USD; lc-main=en_US'
hdrs = {'User-Agent': UA, 'Accept-Language': 'en-US,en;q=0.9', 'Cookie': cookie}


def grab(asin):
    url = 'https://www.amazon.com/dp/%s?language=en_US&currency=USD' % asin
    req = urllib.request.Request(url, headers=hdrs)
    return urllib.request.urlopen(req, timeout=45).read().decode('utf-8', 'ignore')


for asin in ['B0C3QYFYNL', 'B0G4M72F43']:
    html = grab(asin)
    path = '_tmp_%s.html' % asin
    open(path, 'w', encoding='utf-8').write(html)
    print('=====', asin, 'len', len(html))
    for k, p in {
        'price': r'"displayPrice":"([^"]+)"',
        'bought': r'([0-9Kk,+.]+)\s*bought in past month',
        'ratings_anchor': r'([0-9,]+)\s*ratings',
        'global': r'([0-9,]+)\s*global ratings',
        'landing_old': r'data-old-hires="([^"]+)"',
    }.items():
        m = re.findall(p, html)
        print('  ', k, '->', m[:3] if m else 'NONE')
