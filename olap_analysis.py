# ============================================================
# HEALTHCARE DATA ANALYSIS PROJECT
# OLAP ON THE PCA-REDUCED DATASET
# ============================================================
# The reduced dataset (outputs/reduced_healthcare_data.csv, written by
# main.py) keeps the dimensions Clinic, Month, Season, Ailment and
# Medication, and replaces the five measures with two components:
#   PC1 = overall patient load (attendance, demand, supply, dispensing)
#   PC2 = surplus stock (closing stock)
# Every OLAP operation below runs on that reduced cube. The original
# measures are used at the end only to put the seasonal findings in units
# a pharmacist can act on.
import os

import pandas as pd

os.makedirs("outputs", exist_ok=True)

reduced = pd.read_csv("outputs/reduced_healthcare_data.csv")
original = pd.read_csv("data/healthcare_data.csv")
measures = ["PC1", "PC2"]

print("========================================")
print("OLAP ON THE REDUCED HEALTHCARE DATASET")
print("========================================")
print(f"Reduced cube: {reduced.shape[0]} cells, "
      f"dimensions {['Clinic', 'Month', 'Season', 'Ailment', 'Medication']}, "
      f"measures {measures}")

# ------------------------------------------------------------
# 1. SLICE: one season (Dry Season)
# ------------------------------------------------------------
slice_df = reduced[reduced["Season"] == "Dry Season"]
slice_summary = slice_df.groupby("Ailment")[measures].mean().round(2)
print("\n1. SLICE - Dry Season only, average component scores by ailment")
print(f"   {len(slice_df)} of {len(reduced)} cells")
print(slice_summary)
slice_df.to_csv("outputs/olap_slice.csv", index=False)

# ------------------------------------------------------------
# 2. DICE: two clinics and two ailments
# ------------------------------------------------------------
dice_df = reduced[reduced["Clinic"].isin(["Central Clinic", "Embakasi Medical Centre"])
                  & reduced["Ailment"].isin(["Malaria", "Diarrhoeal Disease"])]
dice_summary = dice_df.pivot_table(index="Ailment", columns="Clinic",
                                   values="PC1", aggfunc="mean").round(2)
print("\n2. DICE - Central Clinic and Embakasi Medical Centre, "
      "malaria and diarrhoeal disease")
print(f"   {len(dice_df)} cells")
print(dice_summary)
dice_df.to_csv("outputs/olap_dice.csv", index=False)

# ------------------------------------------------------------
# 3. DRILL-DOWN: from season to month
# ------------------------------------------------------------
by_season = reduced.groupby("Season")[measures].mean().round(2)
by_month = (reduced.groupby(["Month_Number", "Month", "Season"])[measures]
            .mean().round(2).reset_index().sort_values("Month_Number"))
print("\n3. DRILL-DOWN - season level, then month level")
print(by_season)
print(by_month.to_string(index=False))
by_month.to_csv("outputs/olap_drilldown.csv", index=False)

# ------------------------------------------------------------
# 4. ROLL-UP: from clinic-month-ailment cells to ailment by season
# ------------------------------------------------------------
pca_cube = reduced.pivot_table(index="Ailment", columns="Season",
                               values=measures, aggfunc="mean").round(2)
print("\n4. ROLL-UP - average PC1 (patient load) and PC2 (surplus) "
      "by ailment and season")
print(pca_cube)
pca_cube.to_csv("outputs/olap_pca_cube.csv")

rollup_clinic = reduced.groupby(["Clinic", "Season"])[measures].mean().round(2)
rollup_clinic.to_csv("outputs/olap_rollup.csv")

# ------------------------------------------------------------
# 5. TREND: medication supply against seasonal ailments
# Seasons have different lengths (Dry 2 months, Long Rains 3, Cool 1),
# so compare averages per clinic per month, not totals.
# ------------------------------------------------------------
original["Shortfall"] = original["Medication_Supplied"] < original["Medication_Demand"]
seasonal = original.groupby(["Ailment", "Medication", "Season"]).agg(
    Avg_Attendance=("Patient_Attendance", "mean"),
    Avg_Demand=("Medication_Demand", "mean"),
    Avg_Supplied=("Medication_Supplied", "mean"),
    Shortfall_Months=("Shortfall", "sum"),
    Clinic_Months=("Shortfall", "count"),
).reset_index()
seasonal["Supply_Cover"] = (seasonal["Avg_Supplied"] / seasonal["Avg_Demand"]).round(2)
seasonal = seasonal.round(1)
print("\n5. MEDICATION SUPPLY AGAINST SEASONAL AILMENTS (per clinic per month)")
print(seasonal.to_string(index=False))
seasonal.to_csv("outputs/olap_seasonal_supply.csv", index=False)

shortfall = original.groupby("Season")["Shortfall"].agg(["sum", "count"])
shortfall["Share"] = (shortfall["sum"] / shortfall["count"]).round(2)
print("\nClinic-ailment months where supply was below demand:")
print(shortfall)
print(f"Overall: {int(original['Shortfall'].sum())} of {len(original)}")
