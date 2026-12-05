# 第五章　全球开源大模型发展洞察

COSSI 中文精要版第五章 v0.3 于 2026 年 12 月 5 日通过评审。15 页 A4 竖排，接续[第四章](../../chapter4/v0.4/README.md)的第 94 页。

| 书页 | 内容 |
| --- | --- |
| 95 | 章扉与阅读路径 |
| 96–99 | 5.1　供给与贡献 |
| 100–103 | 5.2　网络与影响力 |
| 104–108 | 5.3　开源开放与分级体系 |
| 109 | 第五章回望与第六章预告 |

[评审记录](../../../../reviews/2026-12-05-chapter5-cossi-print.md) · [成品指纹](manifest.json) · [逐页正文](source/pages.json) · [可编辑图件](source/charts) · [图表来源](source/data/source-links.json) · [核验结果](source/evidence/validation.json)

## 从归档重建

在本目录的 `source/` 中，用登记的 COSSI 中文 v1.7 全文恢复章扉背景，再从 14 幅可编辑图件排出全章。完整交付包内另有 15 幅整页 SVG，可用同一排版命令重新生成。

```bash
python prepare_inputs.py /path/to/GOSD_2026_Essential_COSSI_zh-CN_v1.7.pdf
python build.py 第五章_v0.3.pdf --work 排版输出
```

如需从数据重绘全部图件，另给 `prepare_inputs.py` 加上 `--approved-bundle` 和批准源包路径，恢复三个品牌标识。两张网络明细以未压缩 CSV 入库。源稿使用方式与依赖见[排版说明](source/README.md)。本次入库登记中文 COSSI 分册，全文与其他发行版保有独立版本记录。
