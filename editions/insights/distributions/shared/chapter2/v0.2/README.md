# 第二章　全球开源生态地图 · COSSI 中文 v0.2

作者于 2026 年 12 月 4 日通过本分册评审。全章 22 页，书页 13—34，承接[封面至第一章](../../front-chapter1/v0.3/README.md)。[批准记录](../../../../reviews/2026-12-04-chapter2-cossi-print.md) · [成品指纹](manifest.json)

| 内容 | 编辑入口 |
| --- | --- |
| 六类地图、图文解读、30 项主期项目标签及 11 月月榜 | [绘图与排版](source/atlas.py)、[逐页文字](source/data/prose.json)、[数据目录](source/data/) |
| 21 幅可编辑矢量图、标识与地图轮廓 | [SVG](source/figures/)、[素材](source/assets/)、[图源索引](source/evidence/figure-sources.csv) |
| 排版、印前核验与标准条文 | [XeLaTeX 源](source/section.tex)、[印前复核](source/evidence/print-verification.json)、[标准核对](source/evidence/standards-verification-v0.2.md) |

## 本地重建

使用 Python 3.11+、PyMuPDF 1.26.6、Pillow、fontTools、NumPy、Inkscape、XeLaTeX（含 TikZ、fontspec）与思源/Noto 简体中文字体。可用环境变量 `GOSD_FONT_DIR` 指定四个独立的 Noto Sans / Serif CJK SC Regular / Bold 字体文件。外部输入使用已交付的 COSSI 中文全文 v1.7 或获批分章源包内的 22 页底稿。

```bash
python rebuild.py --base /path/to/GOSD_2026_Essential_COSSI_zh-CN_v1.7.pdf --output /path/to/local-proof
```

重建在临时目录中执行，生成评审 PDF 和印前核验 JSON。输入和原评审成品的 SHA-256 见版本清单。
