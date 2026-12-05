# OpenShare 年度项目榜 · 2026 年 12 月 1 日快照

两份原始 JSON 均来自 OpenShare 排行榜所用的公开数据端点。12 月 5 日直接读取全球和中国项目年度表，并以平台元数据时间戳 1796135032765 对齐版本。该时间戳对应 2026-12-01 22:23:52（北京时间）。截至本次核验，两个端点分别返回全球前 300 行和中国 287 行。原表含名次、项目标签 ID、分值和参与账号。平台仅披露年度筛选与更新时间，本稿没有推定具体统计起止日。

| 文件 | 用途 |
| --- | --- |
| raw/global.json、raw/china.json、raw/meta.json | 原始响应及平台版本。字节数、哈希与响应元数据见 provenance.json |
| global-top100.csv、china-top100.csv | 两张完整的百强数据表。openrank 保留原值到两位小数，score_display 是用于纸面的四舍五入一位小数。参与账号按本期项目原表读取 |
| china-top20-in-global.csv | 中国前 20 名的项目 ID、同版全球名次、标识和项目链接 |
| global-seat-matrix.csv、summary.json | 按组织国别标签汇总的 100 席、分段占比和中国榜组织分布。各分段独立四舍五入到一位小数 |
| entity-evidence.csv、labels/ | 各项目的组织、国别标签及出处。标签仓库锁定在本次平台更新时间之前的最后一次提交 ef550a4e4ef236e5e588aa8878814dc79917b23d |
| logos.json | 本次在两页上使用的项目标识。记录文件、来源与指纹 |

两榜通过相同项目 ID 对照。中国前十的全球位次依次是 1、2、4、6、29、30、36、43、67、87。中国第 11—20 的全球位次依次是 101、118、133、135、143、147、149、152、154、155。

组织映射优先沿用 COSSI 已登记的发起或托管组织。缺项在同一标签版本下追至项目所属机构，Apache SkyWalking 使用 Apache 项目信息。国别优先沿用 GOSD 已有项目国别，缺项查 OpenDigger 的项目或所属组织地域标签。没有对应标签的项目列入“未识别”。此列描述项目组织标签，参与者可以来自世界各地。用实体表可复算中国榜 40 家组织、31 家单项目组织及 10 个中国标签的全球席位。

openUBMC 的项目 ID 为 :companies/huawei/openubmc，开源九问为 :companies/huawei/openjiuwen。两项标签变更收于 OpenDigger 第 1808 号合并记录，北京时间 11 月 30 日 11:13 合并。此日期用于追溯标签维护。榜内分值、名次与参与账号直接读取 12 月 1 日年度表。

[全球年度榜](https://open-share.com/insight/open-leaderboard?scope=Global&unit=Project&timeType=year&time=2026) · [中国年度榜](https://open-share.com/insight/open-leaderboard?scope=China&unit=Project&timeType=year&time=2026) · [标签合并记录](https://github.com/X-lab2017/open-digger/pull/1808) · [项目归属与分类数据](entity-evidence.csv)
