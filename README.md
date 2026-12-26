The US imported 683,000 barrels of crude oil a day from Venezuela in September 2026, against 7,000 in July 2025. That makes Venezuela the second-biggest source again, for the first time since 2012. Canada is far ahead, with 62% of the total. This dataset has US crude oil imports by country for every month since 1973.

## What stands out

- **Venezuela came back fast.** The EIA lists no Venezuelan crude from June 2019 to December 2022. In 1997, the peak year, the US took 1.4 million barrels a day.
- **Canada sent 63% of US crude imports in 2025**, the highest share of any year since 1973. In 2005 it sent 16%.
- **Oil from the Persian Gulf dried up in summer 2026.** Imports fell from 775,000 barrels a day in February to none in July, then came back to 454,000 in September. In 2005 they were over 2 million.
- **The US buys less foreign crude than it did**: 6.4 million barrels a day in September 2026, against a peak of 10.8 million in June 2005.

## Data

- `data/monthly.csv`: one row per month: the total, four main countries, OPEC and the Persian Gulf, in thousand barrels a day.
- `data/by-country.csv`: one row per country and month. A month with none has no row.

## Caveats

- **This is crude oil only.** Petrol, diesel and other products are not included.
- **Before 1995 the countries do not add up to the total.** The EIA's table names no country for 1% to 16% of the oil in most of those months. Since 1995 the difference is under 1%.
- **Monthly figures jump about.** One tanker can carry up to 2 million barrels, which is 67,000 barrels a day for a month.
- **The country is where the oil was produced or loaded, as importers report it.**
- **Imports are not the same as dependence.** The US also exports crude and produces far more than it imports; see [US oil production](https://datahub.io/core/us-oil-production-weekly).

## Source and licence

US Energy Information Administration, [U.S. Imports by Country of Origin](https://www.eia.gov/dnav/pet/pet_move_impcus_a2_nus_epc0_im0_mbblpd_m.htm), release of 30 November 2026, retrieved 26 December 2026. US government work in the [public domain](https://www.eia.gov/about/copyrights_reuse.php). We gave the columns plain names, dropped empty months and added country codes.

## Upkeep

Updated monthly: the EIA publishes at the end of each month, with figures for two months earlier, and a job fetches and checks them. Figures quoted here and in the chart text are as of the November 2026 release.
