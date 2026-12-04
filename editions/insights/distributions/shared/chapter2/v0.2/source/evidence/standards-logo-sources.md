# 标准机构标识资产来源（2026-11-18）

## CESI
- v0.4海报采用 `cesi-white.svg`（透明白色，别名 `cesi-symbol-white.svg`）。PNG为当前矢量导出。
- **本轮依据**：作者新提供的 `upload/image(20261118-004125).png`。按附件中C环与ESI的相对比例校正既有可编辑矢量，C内外半径比约0.719，字母相对放大。
- 这是一份经作者要求的参考比例校正版，不声称四条路径均与官方原稿完全相同。C轮廓按照参考重构；ESI保留旧素材字形路径、调整缩放与位置。去除蓝色底形与外框，机构全名仍由海报原生文字展示。
- `cesi-symbol-source.svg`保留v0.3追溯原素材的色版，供历史核对，**不是v0.4当前白标的直接同形色版**。
- v0.3原材料：CESI署名《数字化转型标准一体化服务“导览图”》公开PDF镜像：
  https://13115299.s21i.faiusr.com/61/1/ABUIABA9GAAguISPpgYo6uK0igM.pdf
- v0.3提取其第1页绘图对象114—117（C/E/S/I），当时内外径比例约0.50；本次以作者新附件为视觉依据。
- 本轮校正与预览记录见 `evidence/logo-refinement-v0.4.md`。

## IEEE
- 资产：`ieee-white.svg`（透明白色官方版）；PNG 为矢量导出。
- 原始 IEEE 页面：Transparent IEEE Master Brand Image Files
  https://web.archive.org/web/20060831165648/http://www.ieee.org/web/publications/rights/trans_images.html
- 原始白色透明 EPS（该页面 White — transparent background 链接，官方历史版）：
  https://web.archive.org/web/20060923100152id_/http://www.ieee.org/portal/cms_docs_iportals/iportals/publications/rights/MBwhite_trans.eps
- EPS 经 Ghostscript 转 PDF、PyMuPDF 导出 SVG，保留白色原矢量，不增加背景、阴影、描边或重绘。
- SVG 458.94 × 163.26；建议宽约230、高约82。

## 使用语境
两机构标志用于识别标准相关机构，配合标准名称与当前状态。它们本身不构成对报告、指标实现或数据的机构认证或授权背书声明。

## 质量记录
- 白色透明版都已检查透明 alpha，SVG 无背景面板。
- 两次图像生成去背景结果含噪点，均弃用，没有放入成品资产。
- 大体积 PDF、EPS 和中间提取物仅保留在 qa/logo-research，不进入最终交付 assets。
