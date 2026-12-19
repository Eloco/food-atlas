# Global Food Atlas · 全球美食地图

一个零依赖的单页「美食地图」：在世界地图上标出 103 道代表性菜品，位置用其最著名的城市，
圆点（极小）大小表示近 30 天的全球关注度，琥珀色表示热度正在上升。
界面支持 **中文 / English / 日本語 / Español** 四种语言，菜名、城市、简介随语言切换。

**在线演示**：https://eloco.github.io/food-atlas/

## 特性

- 单文件前端：`index.html` 内联全部 CSS / JS，Canvas 2D 手绘世界地图（Natural Earth 1:110m 简化轮廓）
- 温和配色：暗蓝海面 + 低饱和陆地，小圆点 + 极轻呼吸扩散环
- 交互：滚轮缩放、拖拽平移、双击复位、按 9 大区域筛选、悬停显示菜品缩略图、点击看详情
- 详情卡：实拍图、菜品简介、日均浏览量、7 日环比、图片作者与 CC 许可、原图页面链接
- 四语切换：右上角 中文 / EN / 日本語 / ES，选择记在 localStorage

## 数据来源

| 字段 | 来源 |
| --- | --- |
| 菜品简介 | 各语言维基百科条目摘要（中文 `variant=zh-cn` / 英文 / 日文 / 西班牙文），条目链接记在 `src`；某语言确无对应条目时**不回退原文当本地化**，由本项目据英文条目自行整理或译写，并在卡片注明 |
| 菜名 / 城市名的多语写法 | 维基数据（Wikidata）各语言标签，按对应语言维基条目校验 |
| 未本地化条目 | 见 `fb` 字段：该语言维基确无条目，简介由本项目译写，卡片显示「本プロジェクトが訳出 / descripción traducida por este proyecto」 |
| 热度（近 30 天浏览量、7 日环比） | Wikimedia Pageviews API，`en.wikipedia` all-access，2025-12-03 ~ 2026-01-02 |
| 图片 | Wikimedia Commons（逐张记录文件名、作者、许可，见 `data.json` 与 `CREDITS.md`） |
| 底图 | Natural Earth 1:110m land（公有领域），经 Douglas-Peucker 简化 |

坐标取该菜最常被关联的城市，只用于地图落点，不代表“只有这里才有”。

## 目录

```
index.html            # 构建产物，直接打开即可
data.json             # 103 条菜品原始数据（含图片原标题、作者、许可、页面链接）
map_assets/*.webp     # 图片，按 md5(菜名)[:8].webp 命名，WebP q68 / 最长边 760
scripts/build.py      # data.json + 模板 + 陆地轮廓 → index.html
scripts/map_tpl.html  # 前端模板（含全部 CSS/JS）
scripts/land.txt      # 简化后的陆地轮廓（ring 用 | 分隔，点用 "lon,lat"）
CREDITS.md            # 全部图片的作者与许可清单
scripts/validate.py   # 结构规则校验（id/列/URL/判真字段）
scripts/check_links.py# 外链巡检，产出 data/links.csv
.github/workflows/    # CI：校验 index.html 与 data.json 是否同步、图片是否齐备
```

## 数据纪律（照 repo-playbook 执行）

- `id` 永不复用（`f001`…`f103`），新增条目只追加在末尾；
- 每条简介必须能点到对应语言的维基条目（`src.zh/en/ja/es`）；没有同名条目就留空，并在 `note` 写明原因，**不编 URL、不猜近义标题**；
- 判真字段 `desc_origin ∈ {wiki, edited}`：`wiki` 表示四语简介全部来自各自条目摘要；`edited` 表示有语言维基无条目、由本项目据英文整理（卡片里会标出）；
- `fb` 记录哪几种语言维基无条目、简介由本项目译写，界面上同步提示；
- 校验与巡检分离：`validate.py` 每次提交跑（结构/URL/词表），`check_links.py` 每周跑（只出报告，不阻断）。

```bash
python3 scripts/validate.py          # 规则，0 通过 / 1 有问题
python3 scripts/check_links.py       # 巡检，产出 data/links.csv（已 gitignore）
```

## 本地构建

```bash
python3 scripts/build.py     # 只依赖标准库
open index.html
```

修改 `data.json` 后重跑即可；图片按菜名哈希命名，增删条目不会打乱已有图片。

## 许可

- 代码（`scripts/`、`index.html` 中的 JS/CSS）：MIT，见 `LICENSE`
- 数据整理（`data.json` 的结构与字段）：CC0
- **图片**：各自遵循维基共享资源上的原始许可（多数为 CC BY-SA 2.0/3.0/4.0、CC BY、CC0、公有领域），
  逐张的作者与许可见 `CREDITS.md`。二次使用请遵守对应许可（署名 / 相同方式共享）。
- 菜品简介文字来自维基百科，遵循 CC BY-SA 4.0，转载同样需要署名与相同方式共享。

## 巡检记录

- 2026-12-18 中文来源复检：68 条 `src.zh` 逐条探活，全部可达（新增 12 条为人工指定条目后核实存在）。
- 2026-12-18 全量：427 条外链 → **ok 424 / warn 0 / fail 0**（另有 3 条页面超时，经维基 API 复核条目存在，判为代理抖动）。
- 明细表 `data/links.csv` 不入库（派生物），由 `scripts/check_links.py` 重建。
