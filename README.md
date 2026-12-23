Nearly half of people in the EU used a generative AI tool such as ChatGPT in 2026, up from a third a year earlier. In Norway it was seven in ten; in Italy, three in ten. This dataset gives the share of people who use these tools in 35 European countries, by age, sex, education, work and area, along with what they use them for and why others don't. Eurostat's yearly survey first asked about generative AI in 2025.

Updated annually, soon after Eurostat's release in mid-December (see Upkeep).

## What stands out

- **Use went up everywhere.** It rose in all 30 countries with figures for both years. In 2025 no EU country had reached half of its people; in 2026, 22 of the 27 had.
- **Romania more than doubled, and Bulgaria doubled.** Romania went from 18% to 40%, Bulgaria from 23% to 45%. Czechia had the biggest jump in points, from 35% to 63%.
- **Germany is behind.** Its 42% is below the EU average of 48% and well below France, at 55%. Among 16 to 24 year olds, Germany and Italy are the lowest in the EU, at 60%. In six EU countries, led by Slovakia, Latvia and Czechia, it is more than 90%.
- **The young use it most, but the middle-aged are catching up.** In the EU, 75% of 16 to 24 year olds use generative AI, against 15% of people aged 65 to 74. The biggest rise was among people aged 35 to 54, up 19 points in a year. For 16 to 24 year olds it was 11.
- **Private use comes first.** Across the EU, 41% used it for private purposes, 23% for work and 12% for school or university. Many did more than one.

## Data

`data/use.csv` has one row per year, country and group of people:

- `year`, `country`, `country_code`: `EU average` (code `EU`) is Eurostat's own figure for all 27 members, so leave it out when averaging countries.
- `breakdown`, `group`: how people are split, for example `Age` and `25 to 34`. `Everyone` is the total for ages 16 to 74.
- `any_use`: used a generative AI tool in the last three months, % of everyone in the group.
- `private`, `work`, `study`: what they used it for, also as % of everyone in the group.
- `low_reliability`, `purposes_low_reliability`: Eurostat's warning that fewer than 50 people were behind the figure.
- `doubtful`: our own warning (see Caveats).

`data/reasons.csv` has the same groups, with the reasons given by internet users who had not used generative AI.

`data/latest.csv` has one row per country: the newest figure, the year before, the change, and use by age.

## Caveats

- **The shares are of everyone, not just internet users.** People who had not been online in the last three months were not asked about AI and count as not using it. Most countries ask in spring, so the 2026 figures describe early 2026.
- **Finland's 2026 private and work figures look swapped.** They say 35% of Finns who are retired or not working used AI for work and only 7% privately, the reverse of 2025. We kept Eurostat's numbers and marked them `doubtful`. Finland's total is not affected, and the effect on the EU average is about 0.1 points.
- **Don't compare reasons between years.** In 2025 the answers add up to about 100%, as if people gave one reason. In 2026 they could tick several, and Eurostat marks a break.
- **Some reasons look swapped too.** Two-thirds of Spanish students who don't use AI are recorded in 2026 as never having heard of it. Spain and Finland in 2026, and possibly Bosnia in 2025, are marked `doubtful`. Spain and Finland also feed into the EU average, where the top reason was having no need (60%). If we are right about the swap, the true figure is higher, about 66% by our estimate.
- **Some countries have one year only.** Switzerland, Albania, Bosnia and Herzegovina and North Macedonia have 2025 but not 2026, and Montenegro has figures on use only for 2026. Countries without 2026 figures are not in the first chart. Eurostat also has figures for Kosovo, left out here because its terms don't cover commercial reuse of them.
- **The 75 to 89 group is optional.** Only about half of the countries ask it, and Germany doesn't, so its EU average is not comparable with the other ages.

## Source and licence

Source: Eurostat, survey on the use of ICT in households and by individuals, tables [isoc_ai_iaiu](https://ec.europa.eu/eurostat/databrowser/view/isoc_ai_iaiu/default/table?lang=en) (use) and [isoc_ai_iaiuxr](https://ec.europa.eu/eurostat/databrowser/view/isoc_ai_iaiuxr/default/table?lang=en) (reasons), both updated 17 December 2026 and retrieved 23 December 2026. About 171,000 people in the EU took part in 2026 ([how the survey works](https://ec.europa.eu/eurostat/cache/metadata/en/isoc_i_esms.htm), [questionnaire](https://ec.europa.eu/eurostat/cache/metadata/Annexes/isoc_i_esms_an_ICT_Survey_Model_Questionnaire.pdf)). The files as downloaded, without Kosovo, are in [`archive/`](https://github.com/datasets/generative-ai-use-europe/tree/main/archive).

Licence: free to reuse with credit. [Eurostat's notice](https://ec.europa.eu/eurostat/help/copyright-notice) says: "Reuse of statistical data, metadata, publications, and other dissemination tools published on this website for commercial or non-commercial purposes is authorised provided the source is acknowledged." The percentages are exactly as published. We chose the groups, renamed them and added the change and `doubtful` columns; Eurostat is not responsible for this version. DataHub's own work is offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/generative-ai-use-europe/blob/main/.github/workflows/update.yml) downloads both tables on the 21st of December, January, March and June, which also picks up corrections. The build stops if the columns or groups change, an EU country is missing, or a total doesn't fit its parts. The `doubtful` marks go by themselves if Eurostat fixes the figures. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
