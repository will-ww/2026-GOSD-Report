# 系列06 v0.2：OpenRank 标准化基础核验

核验日期：2026-11-18。范围为海报解释与来源标注，不替代标准符合性审计。

## 核对结论

1. 用户提到的原报告 xi/xii，在现行 COSSI 中文 v1.7 中已移至 **xv/xvi（PDF物理17/18页）**。新增前置专题导致页码变化，标准内容仍需沿现行页码引用。两页文本已保存本目录。
2. **T/CESA 1270.3—2023《信息技术 开源治理 第3部分：社区治理框架》**，附录C（资料性）为影响力指标计算示例，直接列有全域OpenRank（Global OpenRank，GOR）。这是本期解释OpenRank项目影响力最直接的国内标准依据。
3. **T/CESA 1270.5—2023《信息技术 开源治理 第5部分：开源贡献者评估模型》**，§8.3.2为贡献度网络评估规则，附录C为计算示例。可作为OpenRank贡献度方法的国内标准依据。
4. **T/CESA 1270.4—2023《信息技术 开源治理 第4部分：项目评估模型》**确实存在，包含健康度、影响力和成熟度；其项目影响部分覆盖关注、使用、传播和应用链等评估项。不能因为名称含“项目评估”而替换第3部分为全域OpenRank的算法直接出处。
5. 上述为**团体标准**。第3、第5部分由中国电子工业标准化技术协会于2023-09-28发布实施。中国电子技术标准化研究院为提出、共同归口和起草单位之一；研究院是工业和信息化部直属事业单位。可在CESI旁标“工信部直属事业单位 / 标准起草单位之一”，不能称“工信部发布的国家标准”。
6. **IEEE P4209**正式项目名为 Recommended Practice for Open Source Governance–Project Evaluation Model；**IEEE P4210**为 Recommended Practice for Open Source Governance–Open Source Contributor Assessment Model。两项均于2026-09-25获批立项，核验时状态 **Active PAR**。P4209面向项目评价，P4210面向贡献者评估，应并列展示为相关国际研制进展。
7. IEEE网页不能证明所有当前OpenRank实现、参数和报告年度数据均被IEEE正式采纳。因此不使用“OpenRank已经成为国际标准”“IEEE认证算法”“现有算法正原样转为国际标准”。可写“国内方法已有标准依据，相关评价规范正推进国际研制”。

## 两段可直接用于海报的短文

**国内标准依据**：OpenRank影响力与贡献度分别有《信息技术 开源治理》第3部分“社区治理框架”和第5部分“开源贡献者评估模型”作为方法参照。中国电子技术标准化研究院参与研制，中国电子工业标准化技术协会发布。

**国际标准研制**：IEEE P4209“项目评价模型”与P4210“开源贡献者评估模型”已获批立项，相关评价规范正推进国际共建。两项均为Active PAR，在研状态不等同于已发布标准。

适合海报的更短标签：

- CESI：中国电子技术标准化研究院｜工信部直属事业单位｜标准起草单位之一。
- T/CESA 1270.3—2023｜社区治理框架｜附录C：全域影响力计算示例。
- T/CESA 1270.5—2023｜开源贡献者评估模型｜§8.3.2：贡献度网络评估。
- 国内两项：团体标准 · 2023.09.28 发布实施。
- IEEE P4209 · Project Evaluation / IEEE P4210 · Contributor Assessment。
- 国际两项：2026.09.25 立项 · Active PAR；主统计期后的研制进展。

## 主要证据

| 主来源 | 证明内容 | 访问方式与范围 |
| --- | --- | --- |
| https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3QsMTAxNjk5 | 第3部分前言、目录及附录C，直接提及Global OpenRank | 官方PDF被搜索引擎索引的具体段落已读；直接打开返回资源不存在。未声称取得完整PDF字节。|
| https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3QsMTAxNzA0 | 第5部分前言、§8.3.1/8.3.2及附录C目录 | 官方索引指定段落已读；直接打开资源不存在|
| https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3QsODY2MjA%28eq%29 | 第4部分第7章的项目影响评估项 | 官方搜索索引已读|
| https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3RuLDEwMTY5OQ%28eq%29%28eq%29 | 中电标〔2023〕027号发布主体、日期 | 官方公告索引已读|
| https://www.ttbz.org.cn/Home/PdfFileStreamGet/c3RuLDEwMTY5Nw%28eq%29%28eq%29?t=1705301651 | 公告附件中第3/5部分编号、全名、实施日期 | 官方公告索引已读|
| https://www.cesi.cn/images/editor/20240410/20240410170156395.pdf | CESI是工信部直属事业单位 | 院方预算文件概况索引已读|
| https://standards.ieee.org/ieee/4209/12744/ | P4209完整题名、范围、Active PAR、批准日 | 已直接读取官方网页|
| https://standards.ieee.org/ieee/4210/12745/ | P4210完整题名、范围、Active PAR、批准日 | 已直接读取官方网页|
| https://open-digger.cn/blog/2025-08-09-openrank-introduction | 算法作者说明影响力与贡献度分别对应第3、第5部分 | 已直接读取官方项目网页|
| https://open-digger.cn/docs/user-docs/metrics/openrank | OpenRank为系列标准网络评估模型开源实现；有全域与社区两个子算法 | 已直接读取官方项目文档|

注意：OpenDigger文章中的两条团体标准外链有编号跳转不一致现象，直接打开也被防火墙拦截；因此正式编号/名称/条款以官方平台PDF索引的文件内编号为准，不按博客链接的末尾数字推断标准身份。

## 保留边界

- 国内标准只取得官方索引相关段落，未取得完整PDF字节，不作全部条文符合性声明。
- 第3部分附录C为资料性计算示例，不把它写成对唯一算法、全部参数和年度生产实现的强制规定。
- 本报告开发者地域贡献汇总是标准基础之上的报告统计实现，仍须另说明项目内份额归一化、跨项目加总和部分Activity份额回退。
- IEEE的立项状态不证明具体算法全部采纳，也不预测正式发布日期。
- CESI、IEEE Logo表示标准研制关系，不能代替报告数据或计算结果的符合性认证。
