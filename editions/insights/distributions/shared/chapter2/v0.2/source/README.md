# 《2026 全球开源发展报告》第二章　全球开源生态地图

**作者评审稿 v0.2　｜　2026 年 12 月 4 日　｜　A4，22 页**

打开包内同名评审 PDF 即可阅读。书页为第 13—34 页。章首有可点击的读图指南和六节导航，第 14 页四个模块可跳往相应地图，第 34 页的地图缩览可点回各节。

| 书页 | 读什么 |
| --- | --- |
| 13、14 | 章节入口。第 14 页与第一张数据地图相对，将活跃度、贡献度、项目影响力、人才放在一张方法图中。 |
| 15—17 | 2.1 活跃地图。GitHub 活跃账号与含国内平台的约 370 万跨平台估计分别标明。 |
| 18—21 | 2.2 贡献地图。第 21 页从有方向的一笔贡献读到整组项目，再比较开发者来源。 |
| 22—24 | 2.3 项目影响地图。第 24 页先读主期项目榜与五年变化，接读 11 月中国月榜。 |
| 25、26 | 2.4 人才地图。七月期后快照、报告年度序列及固定十城各按自身范围比较。 |
| 27—30 | 2.5 资产地图。地图同时呈现代码仓库底色及模型、数据集数量标注，右表比较数量份额。 |
| 31—33 | 2.6 行业地图。第 33 页按面积看数量、按条形方向看份额差、沿热图的一行读不同创建组。 |
| 34 | 回看六张地图，以六类排行和按类别着色的方格预告第三章。 |

## 源文件

| 路径 | 用途 |
| --- | --- |
| `评审说明.md` | 本轮修改、证据边界与建议评审位置。 |
| `figures/` | 19 幅编号图板、章首方法指南和章末转场，共 21 份 SVG。文字与绝大多数图形可单独选择，项目标识保留原素材形式。 |
| `data/prose.json` | 常规数据页的标题、导语、时间窗口、解读与图注。 |
| `atlas.py` | 指南、跨境协作、中国项目、地图标注校正、章节转场及中文页面排版。 |
| `data/` | 地区、项目、人才、资产、行业资料与海报转场数据。第 21 页的两组前十贡献来源另附中文 CSV。 |
| `map_assets.py`、`data/world-code-geometries.json` | 沿用海报的世界矢量路径和 Equal Earth 投影，重绘白底缩览及贡献方向图。 |
| `inputs/`、`prepare_figures.py` | COSSI 中文 v1.7 第二章原始分章及图板抽取规则。 |
| `assets/` | 本版使用的矢量素材、项目和机构标识、嵌入图板。 |
| `evidence/` | 逐图来源、输入文件指纹、标准条文链接、标识来源、海报核对记录与印前验证。 |
| `section.tex`、`native/`、`preamble.tex` | 可读的 XeLaTeX 页面排版。生成器会据数据与排版脚本更新这些文件。 |

## 本地重建

使用 XeLaTeX、TikZ、Inkscape、Python、PyMuPDF 1.26.6、Pillow、fontTools 与 numpy。需安装 Noto Sans CJK SC、Noto Serif CJK SC 的 Regular、Bold 字重。Debian 的 Noto CJK 字体集可自动识别。其他系统可用 `GOSD_FONT_DIR` 指向包含 `NotoSansCJKsc-Regular.otf`、`NotoSansCJKsc-Bold.otf`、`NotoSerifCJKsc-Regular.otf`、`NotoSerifCJKsc-Bold.otf` 的目录。

在本说明所在目录运行

```sh
python build.py
python verify.py output/*.pdf --out evidence/print-verification.json
python export_figures.py output/*.pdf
```

印刷 PDF 写入 `output/`。修改可复用配图时，可编辑 `figures/` 中的 SVG。需要使改动进入下一次整章重建时，修改对应数据、排版脚本或原始图件。精确对应关系见 `evidence/figure-sources.csv`。
