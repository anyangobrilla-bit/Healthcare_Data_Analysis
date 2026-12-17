# ============================================================
# HEALTHCARE DATA ANALYSIS PROJECT
# ANONYMISING PATIENT-LEVEL VISIT RECORDS
# ============================================================
# The clinic totals in data/healthcare_data.csv come from individual
# patient visits. This script simulates those visit records (one row per
# visit, matching the attendance totals) and then anonymises them before
# they are shared with county analysts.
import hashlib
import os

import numpy as np
import pandas as pd

np.random.seed(7)
os.makedirs("outputs", exist_ok=True)

SALT = os.environ.get("PSEUDONYM_SALT", "change-me")   # kept outside the data
K = 5                                                   # minimum group size

clinic_wards = {
    "Central Clinic": ["Nairobi Central", "Pangani", "Ngara"],
    "Westlands Health Centre": ["Parklands", "Kangemi", "Mountain View"],
    "Kasarani Clinic": ["Kasarani", "Mwiki", "Clay City"],
    "Embakasi Medical Centre": ["Embakasi", "Utawala", "Mihango"],
    "Ruiru Health Centre": ["Ruiru", "Gitothua", "Biashara"],
}
sub_county = {
    "Central Clinic": "Starehe", "Westlands Health Centre": "Westlands",
    "Kasarani Clinic": "Kasarani", "Embakasi Medical Centre": "Embakasi East",
    "Ruiru Health Centre": "Ruiru",
}
first_names = ["Wanjiku", "Otieno", "Achieng", "Kamau", "Mwangi", "Njeri", "Kiprop",
               "Chebet", "Mutua", "Wambui", "Omondi", "Atieno", "Kariuki", "Nekesa"]
last_names = ["Mwangi", "Odhiambo", "Kiptoo", "Njoroge", "Wafula", "Mutiso",
              "Onyango", "Kamau", "Chege", "Barasa", "Ochieng", "Kilonzo"]

# 1. Simulate one visit record per patient attendance
totals = pd.read_csv("data/healthcare_data.csv")
rows = []
for _, t in totals.iterrows():
    for _ in range(int(t["Patient_Attendance"])):
        age = int(np.clip(np.random.gamma(2.0, 14), 0, 95))
        day = np.random.randint(1, 29)
        rows.append({
            "patient_name": f"{np.random.choice(first_names)} {np.random.choice(last_names)}",
            "national_id": str(np.random.randint(20_000_000, 39_999_999)),
            "phone": f"+2547{np.random.randint(10_000_000, 99_999_999)}",
            "date_of_birth": f"{2026 - age}-{np.random.randint(1, 13):02d}-{np.random.randint(1, 29):02d}",
            "age": age,
            "sex": np.random.choice(["F", "M"]),
            "ward": np.random.choice(clinic_wards[t["Clinic"]]),
            "clinic": t["Clinic"],
            "visit_date": f"2026-{int(t['Month_Number']):02d}-{day:02d}",
            "ailment": t["Ailment"],
        })
visits = pd.DataFrame(rows)
visits.to_csv("outputs/visits_identifiable_SIMULATED.csv", index=False)
print(f"Simulated visit records: {len(visits)}")


# 2. Anonymise
def pseudonymise(national_id):
    """Salted one-way hash: the same patient always gets the same token,
    but the token cannot be turned back into the ID without the salt."""
    return hashlib.sha256((SALT + national_id).encode()).hexdigest()[:12]


def age_band(age):
    for upper, label in [(4, "0-4"), (14, "5-14"), (24, "15-24"),
                         (44, "25-44"), (64, "45-64")]:
        if age <= upper:
            return label
    return "65+"


anon = pd.DataFrame({
    "patient_token": visits["national_id"].map(pseudonymise),   # pseudonymise
    "age_band": visits["age"].map(age_band),                   # generalise
    "sex": visits["sex"],
    "sub_county": visits["clinic"].map(sub_county),            # ward -> sub-county
    "clinic": visits["clinic"],
    "visit_month": visits["visit_date"].str[:7],               # date -> month
    "ailment": visits["ailment"],
})
# Names, phone numbers, dates of birth and wards are dropped entirely.

# 3. k-anonymity check on the quasi-identifiers
quasi = ["age_band", "sex", "sub_county", "visit_month", "ailment"]
group_size = anon.groupby(quasi)["patient_token"].transform("count")
small = group_size < K
print(f"Rows in groups smaller than k={K}: {small.sum()} "
      f"({small.mean() * 100:.1f}%)")

# Suppress rare combinations: widen the age band to 'all ages' for those rows
anon.loc[small, "age_band"] = "all ages"
group_size = anon.groupby(quasi)["patient_token"].transform("count")
still_small = group_size < K
anon = anon[~still_small]
print(f"Rows removed after generalising (still below k): {still_small.sum()}")
print(f"Smallest group now: {anon.groupby(quasi).size().min()} visits")

anon.to_csv("outputs/visits_anonymised.csv", index=False)
print(f"Anonymised visit records saved: {len(anon)} rows")
print("\nBefore:")
print(visits.head(3).to_string(index=False))
print("\nAfter:")
print(anon.head(3).to_string(index=False))
