# QuakeRevisions 复核笔记

[返回图文故事](../README.md) · [程序](../verify.py) · [19 次分项跨档](../data/mortality.csv)

## 先查一个版本

打开[青海事件的六版对照表](../data/qinghai.csv)，比较末两行。每一行的 source 都指向一份 USGS 原始文件。读取其中的 `fatality.level` 和 `economic.level`，按绿、黄、橙、红的次序取较高者。两份报告都得到橙色。只有前一份的死亡人数估计为黄色。

要在本地找到对应文件，请在 [versions.csv](../data/versions.csv) 按同一 URL 查 key，再到 [products.zip](../data/products.zip) 读取 `alerts/<key>.json`。时间为 UTC，hours 由产品更新时间减去当前首选震时得到。版本间可能发生震级修订，队列按快照日首选震级选入。

## 样本如何形成

1. 用 [USGS 地震目录](https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&starttime=2020-01-01&endtime=2026-01-01&minmagnitude=7&eventtype=earthquake&orderby=time-asc)选取 2020 年初至 2026 年初之前全部震级不低于 7.0 的地震，保留无综合颜色变化者。对应[目录快照](../data/catalog.json)有 84 场。目录和版本时间会随补录而改变。
2. 按事件编号检索完整产品历史，例如[青海南部地震的 ComCat 记录](https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us7000e54r&includesuperseded=true)。保留 `losspager` 的历史版本。以产品 `updateTime` 定序，不能用它推断手机通知的送达时间。可参阅[产品版本规则](https://earthquake.usgs.gov/data/catalog/products.php)。
3. 714 条产品记录中，取震后 0 至 168 小时内来自 us、状态为 UPDATE 的 470 条。除去 18 条 pending 后，剩下 452 份有颜色的产品。只在一次地震内部比较连续的着色版本。四场只有一份，故 452 − 84 = 368 对。期间出现的 pending 不形成新颜色。
4. 逐一核验 452 份文件的 SHA-256，再从两个分项独立重算综合等级。另查 28 次综合变化涉及的 52 份不同版本的 event.json，比较震级字段。程序读取三期的压缩包，不解压到用户目录，不访问网络。
5. 主结果是跨档次数。一次更新可能有两个分项同时跨档。综合等级的变化每对最多计一次。分项图按两行分别计数，两个分项同时变化的 10 对在两行均出现。多次更新存在相关性，不把这些比较看作独立试验。

## 我们何时改变了问题

- [最初的笔记](notes/plan.txt)在四次试查后写下，先问首周综合颜色是否改变。试查包含主队列内的三个事件，剔除后 81 场中有 19 场改色。单独排除涉及多个事件编号的一场后为 19/83。
- [跨期方向检查](notes/older_plan.txt)形成于读过首批 53 场后。早期样本中曾改色的事件看起来都在净上调。补完主队列后出现两场净下调和一场来回变化。只看初色为黄色或橙色的 22 场，净上调 7 场、下调 2 场。初色为绿色没有下调空间，红色同理没有上调空间。不能假设两种方向等概率。
- [震级问题](notes/magnitude_plan.txt)和[分项问题](notes/components_plan.txt)来自主分析后的追问。将待定版本也纳入震级对照后，20 场综合改色事件里，所有版本震级始终相同的场数从 15 降到 14。
- [2026 年检查](notes/recent_plan.txt)只取 1–11 月。净上调和下调各两场。这个时间段和 2014–2019 年都只复核首尾与综合改色相邻的产品文件，不用于估计全周分项变化率。

这些是本地笔记。首版后的时间和震时后的时间不同，本文统计采用震时起算。时间窗和敏感性分析的实际实现以代码与随附表格为准。快照没有独立的预注册时间戳。

## 数字在哪里

| 文件 | 用法 |
|---|---|
| [events.csv](../data/events.csv) | 事件标识、首选震时与震级、原始响应摘要和事件页 |
| [versions.csv](../data/versions.csv) | 包括待定和窗口外版本的产品元数据。key 标识具体版本 |
| [check.csv](../data/check.csv) 与 [eventcheck.csv](../data/eventcheck.csv) | 分项和震级文件、摘要、原件地址或对应的 key |
| [all_steps.csv](../data/all_steps.csv) | 每一对相邻着色版本的时间、等级和源链接。mortality_change = 1 且 display_change = 0 对应正文的 9 次 |
| [paths.csv](../data/paths.csv) 与 [status.csv](../data/status.csv) | 路径记为“等级@震后分钟”。前者的 up、down 是是否曾越过初值，后者的 net 才是首末档位之差 |
| [transitions.csv](../data/transitions.csv) 与 [components.csv](../data/components.csv) | 仅 28 次综合改色，不能从这两张表得出分项漏计数 |
| [hidden.csv](../data/hidden.csv) | 按事件统计每一项首周是否发生变化 |
| [older](../data/older) 与 [recent](../data/recent) | 两个对照时段各自的档案、目录和统计表 |

旧期 [Ridgecrest 事件](../data/older/missing.json)的历史版本请求多次返回 HTTP 502。仍保留目录条目，未以当前产品代替时序。另 80 场核过 188 份关键 XML 文件。阿拉斯加一份元数据的震级为 6.79，XML 为 6.8，该条没有综合变色。两条缺少等级字段的墨西哥地震产品另查了 XML，皆为红色，与前一版本相同，未加入有色版本分母。2026 年核查 35 份关键分项文件。

## 运行与出处

在仓库根目录直接运行 `python3 verify.py`，需要 Python 3.10 或更新版本。脚本核对固定快照和主结论，不能替代从外部独立采集。原始出处是美国地质调查局，取数日期为 2026 年 12 月 20 日 UTC。详见 [PAGER 机制](https://earthquake.usgs.gov/data/pager/onepager.php)、[常见问题](https://earthquake.usgs.gov/data/pager/faq.php)及[关于高等级产品复核的说明](https://seismosoc.secure-platform.com/a/gallery/rounds/47/details/14792)。本项目与 USGS 无隶属关系。

运行 `python3 case.py` 可重建青海表格。重绘需要 Matplotlib 和中文字体，Linux 上可通过 CJK_FONT 指定本地字体文件的绝对路径。运行 `python3 draw.py` 与 `python3 draw_history.py`。不同字体的排版略有差异。
