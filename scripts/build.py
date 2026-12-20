#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 data.json + scripts/map_tpl.html + scripts/land.txt 组装成 index.html。

用法：python3 scripts/build.py
图片按 md5(中文菜名)[:8].webp 存放在 map_assets/，已在仓库中提交，无需重新下载。
"""
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGIONS = ['东亚', '东南亚', '南亚', '中东', '欧洲', '非洲', '北美', '南美', '大洋洲']
LANGS = ['zh', 'en', 'ja', 'es']


def trim(t, n=190):
    if not t:
        return ''
    t = re.sub(r'\s+', ' ', t).strip()
    if len(t) <= n:
        return t
    cut = t[:n]
    for p in ['。', '；', '，', '. ', '; ', ', ']:
        k = cut.rfind(p)
        if k > n * 0.55:
            return cut[:k + len(p)].strip()
    return cut + '…'


def regions_for(it):
    out = {l: it['region'] for l in LANGS}
    out['en'] = it.get('region_en') or it['region']
    out['ja'] = it.get('region_ja') or it['region']
    out['es'] = it.get('region_es') or it['region']
    return out


def main():
    items = json.load(open(os.path.join(ROOT, 'data.json')))
    tpl = open(os.path.join(ROOT, 'scripts', 'map_tpl.html')).read()
    land_raw = open(os.path.join(ROOT, 'scripts', 'land.txt')).read().strip()

    keep = []
    for ring in land_raw.split('|'):
        pts = [tuple(map(float, p.split(','))) for p in ring.split() if p]
        if not pts:
            continue
        if max(p[1] for p in pts) < -58:  # 去掉南极
            continue
        keep.append(ring)
    land = '|'.join(keep)

    data = []
    for it in items:
        h = hashlib.md5(it['zh'].encode()).hexdigest()[:8]
        names = {'zh': it['zh'], 'en': it.get('en') or it['zh']}
        cities = {'zh': it['city']}
        descs = {'zh': trim(it['desc'])}
        for l in ('ja', 'es'):
            names[l] = it.get(l) or names['en']
            cities[l] = it.get('city_' + l) or it['city']
            descs[l] = trim(it.get('desc_' + l)) or descs['zh']
        cities['en'] = it.get('city_en') or it['city']
        descs['en'] = trim(it.get('desc_en')) or descs['zh']
        data.append(dict(
            names=names, cities=cities, descs=descs, regions=regions_for(it),
            region=it['region'], lon=it['lon'], lat=it['lat'],
            fb=it.get('fb') or [],
            img='map_assets/%s.webp' % h,
            pv=it['pv'], pvw=it['pvw'], trend=it['trend'],
            lic=it['img']['lic'], author=(it['img']['author'] or '').strip(),
            page=it['img']['page'], src=it.get('src', {}),
            origin=it.get('desc_origin', ''), note=it.get('note', '')))
    data.sort(key=lambda x: -x['pv'])

    legend = ''.join(f'<button class="lg" data-region="{r}"><i></i><span>{r}</span></button>'
                     for r in REGIONS)

    html = (tpl.replace('__N__', str(len(data)))
               .replace('__LEGEND__', legend)
               .replace('__ROWS__', '')
               .replace('__DATA__', json.dumps(data, ensure_ascii=False))
               .replace('__LAND__', land)
               .replace('__REGIONS__', json.dumps(REGIONS, ensure_ascii=False))
               .replace('__FIRSTIMG__', data[0]['img'] if data else ''))
    out = os.path.join(ROOT, 'index.html')
    open(out, 'w', encoding='utf-8').write(html)
    print('written', out, len(html), 'bytes,', len(data), 'places')


if __name__ == '__main__':
    main()
