# 封面、前置与第一章 · COSSI 中文清洁印刷版 v0.3

作者于 2026 年 12 月 4 日通过本分册评审。批准范围为 36 个 A4 页面，含封面、全部前置页和正文第 1—12 页。第二章从正文第 13 页接续。此次修订的父版本为 COSSI 中文全文 v1.7。[批准记录](../../../../reviews/2026-12-04-front-chapter1-clean-print.md) · [版本与成品指纹](manifest.json)

| 编辑对象 | 文件 |
| --- | --- |
| 审读分册的逐页文字、二级目录与正文论述点 | [36 页文字快照](source/content/pages.json)、[六章 27 节目录](source/content/toc.json)、[论述点](source/content/reading-notes.json) |
| 目录、执行摘要、方法页与阅读路径 | [前置排版](source/front.py)、[底稿局部修订](source/patches.py) |
| 第一章的图解、公共能力与模型复用 | [正文与图件](source/chapter.py)、[中国开放模型的两种复用途径](source/model_reuse.py)、[可持续发展目标与数字公共品标准](source/content/goals.json)、[29 项候选指标](source/content/indicators.json) |
| 印刷版式、图文对应关系与页面导航 | [XeLaTeX 前导模板](source/preamble.tex)、[TikZ 排版](source/typeset.py)、[字形测量](source/optics.py)、[印前处理](source/print_finish.py)、[分册与全书装配](source/build.py) |
| 数据、出处与复核 | [底稿和海报来源](source/evidence/inputs.json)、[图表数据及口径](source/evidence/chart-data.json)、[引用清单](source/evidence/section-refs.csv)、[模型卡固定版本](source/evidence/5.2_千问与英伟达_固定模型卡.csv)、[本轮修订记录](source/evidence/revision-v03.json)、[成品检验记录](source/evidence/validation.json) |

分册沿用的原始 TikZ 图件及 SVG 统一维护在[第一章既有图件目录](../../../../chapters/01/v0.5/figures/)，十维图标沿用[OSDGs 标识源](../../../../../../brand/osdgs/identity/v0.1/README.md)。

## 在本地重建

环境使用 Python 3.11 以上、PyMuPDF 1.26.6、Pillow、NumPy、fontTools、Inkscape，以及含 TikZ 和 fontspec 的 XeLaTeX。文字使用 Noto Sans CJK SC 与 Noto Serif CJK SC 的常规和粗体。系统安装 Noto CJK 的 Linux 环境可从 TTC 取出简体字型，也可设置 `GOSD_FONT_DIR` 指向四个已拆分的 SC 字体。

在本目录运行以下命令。将 `INPUT` 指向已交付源包解压后的根目录。所需底稿和两张海报原图以 SHA-256 核对；十维图标使用仓库内已批准的 SVG。分册逐页文字快照用于检索与对校，排版修改使用上表对应的源文件。

```bash
INPUT="/path/to/unpacked-source"
python rebuild.py \
  --base "$INPUT/重建底稿/GOSD_2026_Essential_COSSI_zh-CN_v1.7.pdf" \
  --media-dir "$INPUT/可编辑源稿/assets" \
  --pilot "$INPUT/重建底稿/GOSD_2026_3.4与4.1_完整小节评审稿_v0.3.pdf" \
  --output ./output
```

只需 36 页分册和两页校样时，可省略 `--pilot`。提供两节样张时，还会生成 145 页合并本，并复核链接、目录、中文字体、原底稿保留页和 300 dpi 灰度圆标，结果写入 `output/validation.json`。所有印刷文件都在本地生成。指纹登记对应作者实际评阅的交付文件，重建版的页面可与交付文件逐页对照。
