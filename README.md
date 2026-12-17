# Healthcare data analysis

Six months of simulated clinic data (January to June 2026) from five Nairobi-area clinics: Central Clinic, Westlands Health Centre, Kasarani Clinic, Embakasi Medical Centre and Ruiru Health Centre. Each of the 120 rows is one clinic, month and ailment (malaria, respiratory infection, diarrhoeal disease, typhoid) with patient attendance, medication demand, supplied, dispensed and closing stock.

## Scripts

| Script | What it does |
| --- | --- |
| `main.py` | Generates the dataset (fixed seed) and reduces the five measures with PCA, keeping 90% of the variance |
| `olap_analysis.py` | Slice, dice, drill-down and roll-up on the PCA-reduced cube; medication supply against seasonal demand |
| `anonymisation.py` | Simulates the 9,050 patient visits behind the totals and anonymises them (removal, pseudonymisation, generalisation, k-anonymity with k = 5) |
| `visualization.py` | Charts in `outputs/figures/` |

## Results

PCA keeps two components and 96.7% of the variance. PC1 (77.8%) weighs attendance, demand, supply and dispensing almost equally, so it measures patient load; PC2 (18.9%) is almost entirely closing stock, so it measures surplus medication.

Seasons cover different numbers of months, so they are compared as averages per clinic per month:

| Ailment | Peak season | Rise against the Dry Season |
| --- | --- | --- |
| Diarrhoeal disease | Long Rains | +57% |
| Respiratory infection | Cool Season | +42% |
| Typhoid | Cool Season | +27% |
| Malaria | Long Rains | +26% |

Medication supply tracks each month's demand but does not build stock ahead of a seasonal peak. Supply fell below demand in 65% of Cool Season clinic-ailment months (13 of 20), against 42% in the Dry Season and 33% in the Long Rains. Typhoid medication was short at all five clinics in June.

The drill-down from season to month on the reduced cube shows April dipping (PC1 -0.59) between peaks in March (1.06) and May (0.95), which the Long Rains average (0.48) hides.

Anonymisation: 1,342 of the 9,050 visits (14.8%) fell in groups of fewer than 5 people. Widening their age band fixed most of them; 277 visits were removed. The released file `outputs/visits_anonymised.csv` has 8,773 visits, and every combination of age band, sex, sub-county, month and ailment covers at least 5 people.
