# QuakeRevisions · When the headline stays orange

[中文图文全文](README.md) · [All 19 revisions](data/mortality.csv) · [Six reports from Qinghai](data/qinghai.csv) · [Methods in Chinese](docs/methods.md)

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
