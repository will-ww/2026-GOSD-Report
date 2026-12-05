# 第四章　全球开源技术全景洞察

2026 年 12 月 5 日通过 COSSI 中文分册评审。本章共 36 页（书页 59—94），承接[第三章](../../chapter3/v0.3/README.md)。第三章结束于书页 57；合卷时第 58 页留白，下一章从第 95 页接排。这里仅存放经批准的源稿、图件、数据和核验记录，不含 PDF。

| 小节 | 主题 |
| --- | --- |
| 4.1 | 智能体 |
| 4.2 | 开源模型 |
| 4.3 | 云基础设施 |
| 4.4 | 数据库 |
| 4.5 | RISC-V |
| 4.6 | PyTorch |

[批准与变更记录](../../../../reviews/2026-12-05-chapter4-cossi-print.md) · [成品指纹](manifest.json) · [排版与证据](source/README.md) · [逐页来源](source/evidence/页码与来源.csv) · [交付包核验记录](source/evidence/校验结果.json)

## 本地重建

安装[源包说明](source/README.md)列出的 Python、XeLaTeX、Inkscape 与字体依赖。用清单登记的外部 COSSI 中文 v1.7 PDF 在本地重建卷首图层，再生成本章分册：

```bash
cd source
python make_header.py /path/to/GOSD_2026_Essential_COSSI_zh-CN_v1.7.pdf
python build.py
python verify.py --out evidence/本地校验结果.json
```

`source/SHA256SUMS.txt` 只校验入库源文件。原始交付包 PDF、构建用章扉片段及两者指纹见清单。主统计期为 2025-07-01 至 2026-06-30，个别快照和期后资料各按页标注。登记本分册不替换 COSSI v1.7 既有全文，也不更改网站、英文版或社区版。
