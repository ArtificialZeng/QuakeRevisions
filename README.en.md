# QuakeRevisions · What changed between earthquake reports?

[中文](README.md) · [Mandalay source documents](studies/mandalay/) · [Probability and timestamp replay](studies/pager/) · [First-week changes](#when-the-headline-stays-orange)

A corrected earthquake map can coexist with a widely circulated earlier edition. A headline can also remain orange through a change in the estimated fatality category. We track individual updates to make both patterns visible.

## Research index

The order reflects public relevance, directness of evidence and reproducibility. Some studies share events.

| Rank | Study | Finding | Evidence |
|---:|---|---|---|
| 1 | [Mandalay earthquake map](studies/mandalay/) | Two UN reports used ShakeMap 13. A Spanish university used map 15 in exam material. Both maps showed an origin time six hours early. Surrounding text was broadly correct. | Printed version stamps and 60 image comparisons |
| 2 | [Loss probability reversals](studies/pager/) | A discontinuity in the historical formula at USD 990 explains nine reversals across seven earthquakes. | Derivation and replay of 833 products |
| 3 | [The missing first hour](studies/pager/tables/selection.csv) | A hypothetical filter removed all 98 events with first-hour records in a group of 108. | Two selection rules applied to the same update histories |
| 4 | [Fatality estimate changes](#when-the-headline-stays-orange) | Nine of 19 changes in the fatality category left the overall color unchanged. | 452 first-week reports with assigned colors |
| 5 | [Revisions across periods](docs/methods.md) | Net increases outnumbered decreases 17 to 2 in 2020–25. The count was 2 to 2 in January–November 2026. | Three descriptive cohorts |

![Mandalay updates. Markers identify two editions reused in other documents.](studies/mandalay/timeline.png)

The [UNFPA report, page 2](https://www.unfpa.org/sites/default/files/resource-pdf/Myanmar%20Earthquake%20SitRep%201%20%28final%29.pdf#page=2) gives the local time as 12:50 pm. Its map shows 00:20:52 UTC. [USGS edition 13](https://earthquake.usgs.gov/product/shakemap/us7000pn9s/us/1743393840844/download/intensity.pdf) has the same timestamp. [Edition 20](https://earthquake.usgs.gov/product/shakemap/us7000pn9s/us/1744179371937/download/intensity.pdf) shows 06:20:52 UTC. The rows above are ordered independently. We found no evidence of an effect on rescue work.

In Alaska the economic model total rose from USD 723 to 1,099. The sum of the six bins starting at USD 1 million fell from 34.70% to 0.0056%. The [crossing table](studies/pager/tables/crossings.csv) also includes two crossings without a reversal. The output describes a model distribution. Its accuracy requires separate ground truth.

The timestamp replay changes only which update is retained. The median elapsed time to the first retained product changes from about 25 minutes to 24 hours. We have no evidence of an operational delay. After downloading the repository, open [the interactive replay](studies/pager/index.html) in a browser. The detailed reports and interactive pages are in Chinese.

## When the headline stays orange

[All 19 revisions](data/mortality.csv) · [Six reports from Qinghai](data/qinghai.csv) · [Methods in Chinese](docs/methods.md)

About a day after the May 2021 earthquake in southern Qinghai, the US Geological Survey's PAGER summary was orange. Four days after the quake it was still orange. Side by side, the [earlier file](https://earthquake.usgs.gov/product/losspager/us7000e54r/us/1621707414441/json/alerts.json) and the [next one](https://earthquake.usgs.gov/product/losspager/us7000e54r/us/1621966053146/json/alerts.json) tell a more detailed story. The estimated fatality category moved from yellow to orange. The economic estimate was already orange.

![Six Qinghai updates at 0.78, 0.93, 1.26, 2.21, 24.21 and 96.06 hours. The bottom row changes from yellow to orange in the last column.](figures/qinghai.png)

*Read down each column for the overall, economic and fatality categories. Columns are successive editions. The numbers give hours after the quake.*

**Across 84 earthquakes of magnitude 7.0 or greater worldwide in 2020–2025, we counted 19 first-week changes in the estimated fatality category. In nine of them the overall color stayed the same.** Those nine revisions span eight earthquakes. Seven moved up and two moved down. These are model updates. They cannot establish actual deaths, alert delivery or response times.

## How the question changed

Our [initial question](docs/notes/plan.txt) was about the headline. How often did it change in the first week? The [USGS catalog](https://earthquake.usgs.gov/fdsnws/event/1/) retains superseded editions. We included events by magnitude, keeping those with a stable headline in the sample. In 20 of 84 earthquakes the headline changed at least once.

![First seven days of the 20 earthquakes with a headline revision, one event per row, on a logarithmic time scale.](figures/first-week.png)

*Read each line from the first colored version to day seven. The ticks mark 15 minutes, 1 hour, 6 hours, 1 day, 3 days and 7 days. The two marked rows are Noto and Kamchatka.*

Off Kamchatka in September 2025 the reported magnitude stayed at 7.4 as the summary went [yellow](https://earthquake.usgs.gov/product/losspager/us7000qvw5/us/1757732571731/json/alerts.json), [orange](https://earthquake.usgs.gov/product/losspager/us7000qvw5/us/1757744475339/json/alerts.json), [red](https://earthquake.usgs.gov/product/losspager/us7000qvw5/us/1757819046086/json/alerts.json), then [green](https://earthquake.usgs.gov/product/losspager/us7000qvw5/us/1758232909795/json/alerts.json). Comparing the first and last versions alone would miss both increases.

Of 28 headline revisions across the 20 earthquakes, 26 came with unchanged reported magnitude. All 28 coincided with a change in the economic category. In 18, the fatality category held steady.

That suggested a different question. [USGS displays the higher of the two categories](https://earthquake.usgs.gov/data/pager/onepager.php). If we kept selecting only reports whose headline changed, how many updates like Qinghai would we miss?

## Reading all 452 reports

Comparing consecutive colored versions within each earthquake gave [368 comparisons](data/all_steps.csv). We independently rebuilt each overall color from the two source fields.

| Categories that changed | Overall changed | Overall unchanged |
|---|---:|---:|
| Fatalities alone | 0 | **9** |
| Economic losses alone | 18 | 1 |
| Both | 10 | 0 |
| Neither | 0 | 330 |

The 19 fatality revisions occurred across 15 earthquakes. Even a stable category can hide changes in the underlying probability distribution. Four events have only one colored report in the first week.

## What did not carry over

| Period | Usable events | Any headline change | Higher at week end | Lower | Returned to start |
|---|---:|---:|---:|---:|---:|
| 2014–2019 | 80 of 81 | 18 | 12 | 2 | 4 |
| 2020–2025 | 84 of 84 | 20 | 17 | 2 | 1 |
| Jan–Nov 2026 | 14 of 14 | 5 | 2 | 2 | 1 |

The excess of upward revisions did not persist in the last window. One historical archive request failed. In both comparison periods we inspected source files only for endpoints and headline transitions. Neither comparison period tests the 9-of-19 finding.

## Reproduce

Run `python3 verify.py` at the repository root with Python 3.10 or later. The offline verifier checks archived file digests, rebuilds the categories, and reconciles the list of 19 revisions. [Version metadata](data/versions.csv) and [case links](data/mortality.csv) allow manual checks.

Data snapshot 20 December 2026 UTC. Independent descriptive analysis of USGS records. The component analysis was exploratory, with no external preregistration or peer review. The [original PAGER method](https://pubs.usgs.gov/fs/2010/3036/) is established. This project measures how much of the revision history a one-color summary retains.

## Reproduce all studies

Use Python 3.10+ and the IANA time zone database. The first three commands run offline. The last requires Pillow, NumPy and the Poppler program `pdfimages`. It fetches the public PDFs and USGS images. Omit `--fetch` to run on a previously populated cache.

```sh
python3 verify.py
python3 -I -S studies/pager/verify.py
python3 -I -S studies/pager/regression.py
python3 studies/mandalay/verify.py studies/mandalay/cache --fetch
```

See [sources and reproducibility notes](docs/replay.md) and the [original report manifest](studies/mandalay/sources.json). The analyses have not been independently peer reviewed.
