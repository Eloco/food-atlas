#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""巡检 data.json 里所有外链（维基条目 / 图片原页），产出 data/links.csv。

原则（repo-playbook 04）：
- 死链不是事故，分档处理；本脚本只负责"探活并记录状态"，不改数据。
- soft-fail：本网络恒不可达 / 反爬站点记 warn，不记 fail。
- 本机地址、代理示例一律跳过（避免自己的文档被当成待检链接）。

用法：
    python3 scripts/check_links.py                 # 直连
    HTTPS_PROXY=... python3 scripts/check_links.py # 走代理
    python3 scripts/check_links.py --only fail     # 只看 fail
"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'data', 'links.csv')
UA = 'food-atlas-linkcheck/1.0 (https://github.com/Eloco/food-atlas)'

# 该网络经常到不了、但国际可达的站点；超时算 warn
SOFT_HOSTS = {
    'commons.wikimedia.org', 'upload.wikimedia.org', 'wikimedia.org',
    'wikipedia.org', 'en.wikipedia.org', 'ja.wikipedia.org', 'es.wikipedia.org',
    'zh.wikipedia.org',
}


def host_of(u):
    m = re.match(r'https?://([^/]+)/?', u)
    return m.group(1) if m else ''


def probe(u):
    """只取状态；4xx 一律当 soft（反爬/需登录），5xx 与 000 逐档区分。"""
    if re.search(r'(127\.0\.0\.1|localhost)', u):
        return 'skip', '本机地址'
    p = subprocess.run(['curl', '-sSL', '-o', '/dev/null', '--max-time', '10', '-A', UA,
                        '-w', '%{http_code} %{url_effective}', u], capture_output=True)
    out = p.stdout.decode(errors='replace').strip()
    code = out.split(' ')[0] if out else '000'
    if code == '000':
        return ('warn' if host_of(u) in SOFT_HOSTS else 'fail'), 'no response'
    n = int(code)
    if 200 <= n < 400:
        return 'ok', code
    if 400 <= n < 500:
        return 'warn', code + '(反爬/需登录)'
    return 'fail', code


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', choices=['fail', 'warn'], help='只打印某档')
    ap.add_argument('--jobs', type=int, default=12)
    a = ap.parse_args()

    items = json.load(open(os.path.join(ROOT, 'data.json'), encoding='utf-8'))
    targets = []  # (id, 角色, url)
    for it in items:
        for lang, u in (it.get('src') or {}).items():
            if u:
                targets.append((it['id'], 'src.' + lang, u))
        if it['img'].get('page'):
            targets.append((it['id'], 'img.page', it['img']['page']))

    with ThreadPoolExecutor(max_workers=a.jobs) as ex:
        results = list(ex.map(lambda t: (t, probe(t[2])), targets))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    rows, tally = [], {'ok': 0, 'warn': 0, 'fail': 0, 'skip': 0}
    for (rid, role, u), (state, detail) in results:
        tally[state] = tally.get(state, 0) + 1
        rows.append(dict(id=rid, role=role, url=u, state=state, detail=detail))
    with open(OUT, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['id', 'role', 'url', 'state', 'detail'], quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)

    print(f'{len(targets)} 条链接 → ' + ' / '.join(f'{k} {v}' for k, v in tally.items()))
    print('明细:', os.path.relpath(OUT, ROOT))
    worst = 'fail' if tally['fail'] else ('warn' if tally['warn'] else 'ok')
    if a.only:
        for r in rows:
            if r['state'] == a.only:
                print(f"  {r['state']:4} {r['id']} {r['role']:9} {r['detail']:14} {r['url']}")
    return 0 if worst != 'fail' else 1


if __name__ == '__main__':
    sys.exit(main())
