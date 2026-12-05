# 《2026 全球开源发展报告》第五章正文评审稿 v0.3

**全球开源大模型发展洞察**  
2026 年 12 月 5 日。书页 95–109，接续第四章第 94 页。

本稿以 COSSI 中文精要版 v1.7 和第五章正文评审稿 v0.2 为底稿。第 105–108 页以浅底地图、各阶段带宽与版本数成比例的色带、逐版本点阵和带模型标识的训练流程呈现 5.3 的证据。第 109 页沿用第四章入库稿的章末阅读顺序，上半回看本章，下半用图解预告下一章。

## 直接改图、改字

- 交付源包中的 `整页可编辑SVG/` 收录 15 页自包含的 A4 画版。仓库可用下方命令重建这些画版。用 Inkscape 等矢量编辑器打开，就可以调整标题、数值、图形、注释或版面。
- `charts/` 收录 13 幅正文图及 1 幅章末转场图。它们可单独用于演示和排版。
- `pages.json` 保存各图页的标题、导语、图注、图下解读及来源键。章扉和书页框架由 `build.py` 排版。
- `data/` 收录采用的快照、网络节点与连线、跨国流向、榜单、分级证据以及第六章底稿。PDF 各页底部的“数据与依据”可以打开相应来源。章末的三张回望卡可以跳回相应的本章书页。

| 书页 | 图件 | 独立 SVG |
| --- | --- | --- |
| 96 | HF 资源与全球供给地图 | supply.svg |
| 97 | 年度新增与周度变化 | growth.svg |
| 98 | 中美发布者与增长 | publisher.svg |
| 99 | 中国的供给区域与团队 | china-supply.svg |
| 100 | 模型派生网络与三代模型 | network.svg |
| 101 | 跨国派生桑基图 | flows.svg |
| 102 | 两个千问版本的 ModelRank | scoring.svg |
| 103 | 榜单深度与时间变化 | rank-trends.svg |
| 104 | 材料阶梯与许可矩阵 | levels.svg |
| 105 | 许可高开放版本地图与发布主体 | rating-map.svg |
| 106 | 中国全球份额、各地组内比例与全球等级矩阵 | rating-world.svg |
| 107 | 中国双高版本的团队点阵、等级矩阵与任务分布 | rating-china.svg |
| 108 | Open R1 的训练路径，千问格式转换与直接派生 | cases.svg |
| 109 | 第五章回望与第六章预告 | chapter-transition.svg |

## 口径与底表

报告主统计期为 2025 年 7 月 1 日至 2026 年 6 月 30 日。第 96 页的地域样本、第 100 页的局部网络、第 101 页的跨国关系和第 105–107 页的分级各使用图面标明的快照。

第 105–107 页统一使用 2026 年 11 月 11 日的 889 个模型版本。高开放指 O2–O4，高完整指 L3–L5，双高须同时满足两项条件。全球高开放 617 个，高完整 175 个，双高 117 个。中国入样 415 个，高开放 354 个，高完整 68 个，双高 56 个。

全球份额逐层采用 889、617、117 作分母。地区表各以本组入样版本作分母。欧洲 82 条包含地区字段为 Europe 且能确认具体国家的记录。仅知来自欧洲的 2 条保留在全球汇总中。地图用单独的色块区分无入样记录和入样但无高开放版本。`data/开放分级_地区与发布团队复算表.csv` 可用于核对国家、地区、发布者类型和团队的小计。

第 108 页上半依据 Open R1 项目记录、原版 DeepSeek-R1 模型卡、公开数据卡和结果模型卡。90.6% 是团队在 500 道测试题上的自报成绩。底部两图的 HF 来源与统计时间单独列出。第 109 页的十二项洞察、十大前瞻和十大战略建议依据 `data/chapter6-outline.json`。目录底稿、附录目录和其他逐页来源见 `data/source-links.json`。

图件沿用原稿的地图几何和报告标识。DeepSeek 标志来自项目官方仓库，千问符号和 Hugging Face 账号头像沿用报告资料中的品牌资源。[DeepSeek 标志](https://github.com/deepseek-ai/DeepSeek-V2/blob/ec98ee3cbffc32104cd55dba8af884b3d772602a/figures/logo.svg) · [千问符号](https://api.github.com/repos/lobehub/lobe-icons/git/blobs/93d3311ac9caa6ab8d1887921922e0883daeec1c)

## 重新导出 PDF

排版使用 Python 3、PyMuPDF、Pillow、lxml、Inkscape、Noto Sans CJK SC、Noto Serif CJK SC、Liberation Sans 和 Liberation Serif。默认字体路径对应 Debian 或 Ubuntu 的 fonts-noto-cjk 和 fonts-liberation2 软件包。

按[分册说明](../README.md)准备章扉底图和网络 CSV，再在本目录运行下列命令，会使用当前独立图件导出全章 PDF，同时在“排版输出”写出逐页 SVG、PDF 和版面校对记录。

```bash
python build.py 第五章_v0.3.pdf --work 排版输出
```

若已改动数据，可先用以下命令更新相应图件，然后再执行排版命令。第一条生成 5.1–5.3 中前六幅重绘图，第二条生成第 105–109 页的图件和分级复算表。直接改过 SVG 时，可跳过这一步，以保留手工修改。

```bash
python make_charts.py
python make_review_charts.py
```
