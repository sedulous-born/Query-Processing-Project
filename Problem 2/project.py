import pandas as pd
from collections import defaultdict

# Load the CSV files for R1, R2, R3
R1 = pd.read_csv("R1.csv")   # columns: A, B
R2 = pd.read_csv("R2.csv")   # columns: B, C
R3 = pd.read_csv("R3.csv")   # columns: C, D

print("Original R1:\n", R1, "\n")
print("Original R2:\n", R2, "\n")
print("Original R3:\n", R3, "\n")



# Step 1: Keep only C values that exist in R3
valid_C = set(R3["C"])

# Reduce R2 so that only rows having C in R3 remain
R2 = R2[R2["C"].isin(valid_C)].reset_index(drop=True)

# From the reduced R2, get the valid B values
valid_B = set(R2["B"])

# Reduce R1 so that only rows having B in R2 remain
R1 = R1[R1["B"].isin(valid_B)].reset_index(drop=True)

print("After bottom-up reduction:")
print("R1:\n", R1, "\n")
print("R2:\n", R2, "\n")
print("R3:\n", R3, "\n")

# Phase 2: Top-down reduction (R1 -> R2 -> R3)

# Reduce R2 so that only rows having B from R1 remain
valid_B = set(R1["B"])
R2 = R2[R2["B"].isin(valid_B)].reset_index(drop=True)

# From R2, get valid C values
valid_C = set(R2["C"])

# Reduce R3 so that only rows having C from R2 remain
R3 = R3[R3["C"].isin(valid_C)].reset_index(drop=True)

print("After top-down reduction:")
print("R1:\n", R1, "\n")
print("R2:\n", R2, "\n")
print("R3:\n", R3, "\n")

# Phase 3: Final join enumeration

# Build a hash index on R2: B -> list of rows with that B
H2 = defaultdict(list)
for _, row in R2.iterrows():
    H2[row["B"]].append(row)

# Build a hash index on R3: C -> list of rows with that C
H3 = defaultdict(list)
for _, row in R3.iterrows():
    H3[row["C"]].append(row)

# Generate all final join results
results = []

for _, r1 in R1.iterrows():
    a = r1["A"]
    b = r1["B"]

    # find rows in R2 where B matches
    for r2 in H2.get(b, []):
        c = r2["C"]

        # find rows in R3 where C matches
        for r3 in H3.get(c, []):
            d = r3["D"]
            results.append({"A": a, "B": b, "C": c, "D": d})

# Convert output to a DataFrame
result_df = pd.DataFrame(results)

# Print final result clearly
print("Final join result (R1 ⋈ R2 ⋈ R3):")
print(result_df.to_string(index=False))
