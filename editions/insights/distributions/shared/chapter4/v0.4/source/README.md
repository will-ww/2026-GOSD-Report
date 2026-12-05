# 《2026 全球开源发展报告》第四章排版源包

**中文评审稿 v0.4，2026 年 12 月 5 日。** 可打印分册在 `output/`，书页为第 59—94 页。底稿为 COSSI 中文 v1.7，章节文字与图版承接第四章 v0.3。各节采用系列 16—21 及 4.1 完整样张的冻结数据。章末第五章预告取自系列 22—24。

## 怎样改一页

1. 在 `evidence/页码与来源.csv` 按书页或图号查题名、主期与期后窗口、历史页码、图件、底表和原始链接。PDF 页首的图号可点击。PDF 附件 `chapter4-sources.csv` 与此索引内容相同。
2. 在 `editorial/chapter.tsv` 编辑 34 个图页的图号、页题和导语。在 `editorial/图文对照.tsv` 依次编辑该页每个圈号的图内定位、解读标题和解读正文。各页按实际图文分为一至四组。两处圈号采用相同号码和颜色。标题或位置改变时同步检查链接。
3. `art/` 保存 5 幅 TikZ 图版与 29 幅 SVG，包括 PostgreSQL 原图。第 70 页的发布账户表由 `atlas.py` 对读账户表与模型仓底表生成。第 74 页的 23 行榜见 `art/chart-34.svg`，类别汇总与原始主仓数据均随包提供。第 80 页依两份冻结的 CSV 在 `atlas.py` 重排为原生表。`pairing.py` 管理图的位置、正文换行后的分栏高度及圈号位置。`navigation.py` 管理第 59 页和第 94 页。`editorial/全景简称.csv` 管理 6 个全景简称和各节页段。
4. 各节数据在 `data/`。4.1 使用 `data/4.1-pilot/landscape157.csv`。4.4 的校准输入与项目索引、4.6 的六仓数据，以及第五章三个预告图的依据随包提供。`evidence/图版尺寸复核.csv` 记录全部书页的排版处理。所列主图宽高从 v0.3 和 v0.4 两份成品 PDF 实测。第 70 页上方地域图与下方账户表可分开修改。

## 重建与核验

需要 Linux、Python 3（PyMuPDF 1.26 或以上、Pillow、fontTools、NumPy、lxml）、Inkscape、XeLaTeX、TikZ、fontspec、Noto Sans/Serif CJK 简体中文和 Liberation Sans。材料齐备后可离线生成。

```bash
python build.py
python verify.py --out evidence/校验结果.json
```

`native/` 含全部 36 页可编辑的 XeLaTeX 排版。重建会刷新逐页版心、书签、来源附件及跳转。构建程序默认从系统的思源字体集合提取简体字面。已有独立字面的环境可用 `GOSD_FONT_DIR` 指定 NotoSansCJKsc-Regular、NotoSansCJKsc-Bold 及对应 Serif 的四个 OTF 文件。`verify.py` 可直接核对随包 PDF 和冻结数据。

章扉上部取自 COSSI v1.7 的第 83 个物理页，可用 `python make_header.py 原书路径` 重新提取。各节待核项目、评审问题和合卷页码见《评审说明》。

[权威工作仓库](https://github.com/will-ww/2026-GOSD-Report)
