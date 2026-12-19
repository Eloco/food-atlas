#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""data.json 规范校验器（照 repo-playbook 的五条硬规则改造为 JSON 版）。

规则：
1. id 唯一且非空，格式 fNNN；
2. 每条记录的键集合恒定（不许某条多一列/少一列）；
3. src.* 只能是 http(s):// 或空串；
4. src 任一语言为空时，note 必须写原因；
5. desc_origin ∈ {wiki, edited}（判真字段，离散）；
6. img.page 必须是 http(s) 链接，lic 非空。

用法：python3 scripts/validate.py   → 0 全绿 / 1 有问题
CI 里和 build.py 之前都会跑。
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, 'data.json')

KEY_SET = {
    'id', 'zh', 'en', 'ja', 'es', 'city', 'city_en', 'city_ja', 'city_es',
    'lon', 'lat', 'region', 'desc', 'desc_en', 'desc_ja', 'desc_es',
    'file', 'img', 'pv', 'pvw', 'trend', 'src', 'desc_origin', 'note', 'fb', 'title_zh',
}
SRC_LANGS = ('zh', 'en', 'ja', 'es')
ORIGIN = {'wiki', 'edited'}

problems = []


def bad(msg):
    problems.append(msg)


def main():
    items = json.load(open(DATA, encoding='utf-8'))
    ids = []

    for i, it in enumerate(items, start=1):
        keys = set(it.keys())
        if keys != KEY_SET:
            extra = sorted(keys - KEY_SET)
            missing = sorted(KEY_SET - keys)
            bad(f'第 {i} 条 {it.get("zh")}: 列不一致 多={extra} 缺={missing}')
            continue

        rid = it['id']
        if not re.match(r'^f\d{3}$', rid):
            bad(f'第 {i} 条 id 不合规：{rid!r}')
        ids.append(rid)

        src = it['src']
        if set(src.keys()) != set(SRC_LANGS):
            bad(f'{rid} src 键应为 {SRC_LANGS}，实为 {sorted(src.keys())}')
        empty = []
        for lang in SRC_LANGS:
            u = (src.get(lang) or '').strip()
            if u and not re.match(r'^https?://', u):
                bad(f'{rid} src.{lang} 不是 http(s) 链接：{u[:60]}')
            if not u:
                empty.append(lang)
        if empty and not (it.get('note') or '').strip():
            bad(f'{rid} src 缺 {empty} 且 note 未写原因')

        if not (it.get('title_zh') or '').strip() and it['src']['zh']:
            bad(f'{rid} 有中文来源但未记 title_zh')

        if it['desc_origin'] not in ORIGIN:
            bad(f'{rid} desc_origin 不在词表：{it["desc_origin"]!r}')

        page = (it['img'].get('page') or '').strip()
        if not re.match(r'^https?://', page):
            bad(f'{rid} img.page 不是链接：{page[:60]}')
        if not (it['img'].get('lic') or '').strip():
            bad(f'{rid} img.lic 为空')

        for lang in SRC_LANGS:
            if not (it.get('desc' if lang == 'zh' else 'desc_' + lang) or '').strip():
                bad(f'{rid} 缺 {lang} 简介')
        if not (it['zh'] and it['en']):
            bad(f'{rid} 缺中/英菜名')

    dup = {x for x in ids if ids.count(x) > 1}
    if dup:
        bad(f'id 重复：{sorted(dup)[:5]}')

    print(f'data.json {len(items)} 条  {len(KEY_SET)} 键')
    if problems:
        print(f'\n发现 {len(problems)} 个问题：')
        for p in problems[:60]:
            print(' -', p)
        return 1
    print('\n全部通过')
    return 0


if __name__ == '__main__':
    sys.exit(main())
