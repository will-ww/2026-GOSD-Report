# 第三章　全球开源影响力排行榜
2026 年 12 月 5 日通过分册评审。全章 23 页，书页 35—57，接[第二章生态地图](../../chapter2/v0.2/README.md)。

| 书页 | 内容 |
| --- | --- |
| 35—39 | 读榜方法、行政区划与地域归属 |
| 40—46 | 企业和基金会 |
| 47—50 | 全球与中国项目、协作案例和社区标签申请 |
| 51—56 | 新势力及模型榜 |
| 57 | 本章回望与第四章六项技术全景 |

[批准记录](../../../../reviews/2026-12-05-chapter3-cossi-print.md) · [成品指纹](manifest.json) · [排版与证据](source/README.md) · [22 幅 SVG](source/figures/) · [印前核验](source/evidence/print-verification.json)

## 本地重建
安装 Python 3.11+、PyMuPDF 1.26.6、Pillow、NumPy、fontTools、ReportLab、Inkscape、XeLaTeX（含 fontspec、TikZ）、Noto CJK SC 及 libzbar。可用 `GOSD_FONT_DIR` 指定字体。两个参数均接受清单登记的完整文件或各自的分章摘页。

```bash
python rebuild.py --base /path/to/GOSD_2026_Essential_COSSI_zh-CN_v1.7.pdf --pilot /path/to/GOSD_2026_3.4与4.1_完整小节评审稿_v0.3.pdf --output /path/to/local-proof
```

主统计期为 2025-07-01 至 2026-06-30。第 47、48 页采用 OpenShare 2026 年度项目榜，更新时间为 2026-12-01 22:23（北京时间）。第 49 页 11 月月榜和第 54—56 页 6 月模型榜使用各自窗口。
