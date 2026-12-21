# 同一场地震，地图上的时间早了六小时

**缅甸曼德勒地震　·　公开文档核验　·　2026 年 12 月 21 日**

2025 年 3 月 28 日，缅甸发生 7.7 级地震。三天后，联合国儿童基金会和联合国人口基金分别发布灾情报告。两份报告的正文都把地震写在当地中午 12:50 左右，但第二页所附美国地质调查局（USGS）烈度图都将发震时间标为 00:20:52 UTC，换算到缅甸是早上 06:50:52。

两份报告用了**同一张第 13 版 ShakeMap**。它们记录了一个源头在两处出现。没有证据表明两家机构各自算错了时间。

![两种产品的48条更新记录。三角标记第13、15版地图。](timeline.png)

## 先核对三份原件

| 文件与位置 | 原页能读到的内容 |
|---|---|
| [联合国儿童基金会，第 2 期快报，第 2 页左图](https://myanmar.un.org/sites/default/files/2025-04/UNICEF%20Myanmar%20Earthquake%20Flash%20Update%20No.2%20-31%20March%202025.pdf.pdf#page=2) | 正文在第 1 页写当地 12:50。第 2 页左图为第 13 版，图头写 00:20:52 UTC。右侧另一张地图写当地 12:50:54。 |
| [联合国人口基金，第 1 期灾情报告，第 2 页](https://www.unfpa.org/sites/default/files/resource-pdf/Myanmar%20Earthquake%20SitRep%201%20%28final%29.pdf#page=2) | 左侧正文写当地约 12:50，右侧第 13 版地图标 00:20:52 UTC。 |
| [西班牙卡斯蒂利亚－拉曼恰大学，地质与环境科学入学考试材料，第 3 页](https://biblioteca.uclm.es/-/media/Files/A04-Gestion-Academica/PDFEstudiantes/PDFEvAU/ModelosPruebas2425/GEOLOGIA-Y-CIENCIAS-AMBIENTALES.ashx?la=en#page=3) | 第 2 页题干按分钟写 06:21 GMT。第 3 页的第 15 版地图仍标 00:20:52 UTC。第 17、18 题问的是断层与板块。 |

## 用同一事件编号追踪源头

[USGS 完整产品记录](https://earthquake.usgs.gov/fdsnws/event/1/query?format=geojson&eventid=us7000pn9s&includesuperseded=true) 中，事件 us7000pn9s 的首选震时为 **06:20:52.715 UTC**。[德国 GFZ 的 GEOFON 目录](https://geofon.gfz.de/eqinfo/event.php?id=gfz2025gbpv) 列为 06:20:54.1 UTC，相差不到 1.4 秒。两个目录可能共享观测，均支持当地中午发震。缅甸时区取 Asia/Yangon，当日为 UTC+06:30。

| USGS 烈度图 | 图头所印震时（UTC） | 图脚处理时间（UTC） |
|---|---|---|
| [第 11 版](https://earthquake.usgs.gov/product/shakemap/us7000pn9s/us/1743276106124/download/intensity.pdf) | 06:20:52 | 3 月 29 日 19:19:31 |
| [第 12 版](https://earthquake.usgs.gov/product/shakemap/us7000pn9s/us/1743358304063/download/intensity.pdf) | 00:20:52 | 3 月 30 日 18:09:28 |
| [第 13 版](https://earthquake.usgs.gov/product/shakemap/us7000pn9s/us/1743393840844/download/intensity.pdf) | 00:20:52 | 3 月 31 日 04:01:33 |
| [第 15 版](https://earthquake.usgs.gov/product/shakemap/us7000pn9s/us/1743552571144/download/intensity.pdf) | 00:20:52 | 4 月 2 日 00:06:47 |
| [第 20 版](https://earthquake.usgs.gov/product/shakemap/us7000pn9s/us/1744179371937/download/intensity.pdf) | 06:20:52 | 4 月 9 日 06:12:43 |
| [第 23 版](https://earthquake.usgs.gov/product/shakemap/us7000pn9s/us/1749216983926/download/intensity.pdf) | 06:20:52 | 6 月 6 日 13:33:34 |

图脚的处理时间与图头的地震发生时间是两个字段。图头所印震时在第 11 版一度正确，第 12 版再次出现偏差。在第 20 版及以后又与目录一致。只查看最新地图无法复原两份快报发出时读者看到的页面。

## 怎样确认引用了哪一版

我从三份 PDF 提取了嵌入的 JPEG，先读事件编号、版本号与精确到秒的图脚处理时间。两份联合国报告的图脚都是 3 月 31 日 04:01:33Z。大学材料的图脚是 4 月 2 日 00:06:47Z。各自都与上表原图吻合。

我又取到并逐一核验 24 条 USGS ShakeMap 存档的原始 JPEG。前 4 张尺寸不同，其余 20 张与转载图同为 749 × 1001 像素。将同尺寸图片按原位置比较 RGB 通道的平均绝对差，数值越小越近。

| 转载图 | 差异最小 | 第二接近 |
|---|---|---|
| 儿童基金会 | 第 13 版，0.847 | 第 14 版，1.294 |
| 人口基金 | 第 13 版，1.159 | 第 14 版，1.588 |
| 大学材料 | 第 15 版，0.859 | 第 17 版，1.669 |

转载图片与原图的字节存在差异。像素排名只作辅助，识别版本主要依赖原图上可直接阅读的标记。

## 这条线索能支持什么

**可以核实的是，一份历史地图上的错误发震时间随图进入灾情报告和教育材料，源站后续更正后，旧报告仍保留旧图。** 在这场地震的 24 条 ShakeMap 更新记录中，15 条的外层震时字段约早 6 小时（容差 5 秒）。第 17 版有两条更新，因此记录数与版本号数不同。另有 24 条 PAGER 更新，其中 16 条带类似偏移。这两组产品相关，不能加总为独立事件。外层字段计数与逐页核对是两种证据。

尚未确定偏移的技术原因、有关机构是否早已知情、媒体此前是否已报道。对救援速度、伤亡估计、震动分布或考试评分的影响均未得到证实。这里也没有证据能把 2025 年图上的偏差和另一研究中 2026 年的时差归为同一故障。

[三份文件及图片的摘要值](sources.json)　·　[更新记录](versions.csv)　·　[原图地址与摘要值](maps.csv)　·　[60 组图像比对](distances.csv)　·　[复核脚本](verify.py)

核验脚本需要 Python、Pillow、NumPy 和 Poppler 的 pdfimages。它读取原件目录，也可通过 --fetch 重新获取公开文件。资料仅供核验，未代表任何一家机构发表意见。
