# Healthcare data analysis

Six months of simulated clinic data (January to June 2026) from five Nairobi-area clinics: Central Clinic, Westlands Health Centre, Kasarani Clinic, Embakasi Medical Centre and Ruiru Health Centre. Each of the 120 rows is one clinic, month and ailment (malaria, respiratory infection, diarrhoeal disease, typhoid) with patient attendance, medication demand, supplied, dispensed and closing stock.

## Scripts

| Script | What it does |
| --- | --- |
| `main.py` | Generates the dataset (fixed seed) and reduces the five measures with PCA, keeping 90% of the variance |
| `olap_analysis.py` | Slice, dice, drill-down and roll-up on the clinic data; an OLAP cube on the PCA output; medication supply against seasonal demand |
| `anonymisation.py` | Simulates the 9,050 patient visits behind the totals and anonymises them (removal, pseudonymisation, generalisation, k-anonymity with k = 5) |
| `visualization.py` | Charts in `outputs/figures/` |

```bash
pip install -r requirements.txt
python main.py
python olap_analysis.py
python anonymisation.py
python visualization.py
```

Set `PSEUDONYM_SALT` in the environment before running `anonymisation.py`; the default is for testing only. The simulated identifiable file it writes is excluded from the repository by `.gitignore`.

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

Anonymisation: 1,342 of the 9,050 visits (14.8%) fell in groups of fewer than 5 people. Widening their age band fixed most of them; 277 visits were removed. The released file `outputs/visits_anonymised.csv` has 8,773 visits, and every combination of age band, sex, sub-county, month and ailment covers at least 5 people.
