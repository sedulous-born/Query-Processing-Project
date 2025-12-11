import random
import time
from collections import defaultdict
import time
import csv

def write_csv(filename, rows, fieldnames):
    with open(filename, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

# ----------------- P2 & P3 code (same as before) -----------------

def yannakakis_3line(R1, R2, R3):
    # bottom-up
    valid_A3 = {r["A3"] for r in R3}
    R2_bu = [r for r in R2 if r["A3"] in valid_A3]

    valid_A2 = {r["A2"] for r in R2_bu}
    R1_bu = [r for r in R1 if r["A2"] in valid_A2]

    # top-down
    valid_A2_td = {r["A2"] for r in R1_bu}
    R2_td = [r for r in R2_bu if r["A2"] in valid_A2_td]

    valid_A3_td = {r["A3"] for r in R2_td}
    R3_td = [r for r in R3 if r["A3"] in valid_A3_td]

    # join enumeration
    idx_R2 = defaultdict(list)
    for r in R2_td:
        idx_R2[r["A2"]].append(r)

    idx_R3 = defaultdict(list)
    for r in R3_td:
        idx_R3[r["A3"]].append(r)

    results = []
    for r1 in R1_bu:
        for r2 in idx_R2.get(r1["A2"], []):
            for r3 in idx_R3.get(r2["A3"], []):
                results.append({
                    "A1": r1["A1"],
                    "A2": r1["A2"],
                    "A3": r2["A3"],
                    "A4": r3["A4"],
                })
    return results


def hash_join(left, right, left_key, right_key, combine_func):
    index = defaultdict(list)
    for r in right:
        index[r[right_key]].append(r)

    out = []
    for l in left:
        for r in index.get(l[left_key], []):
            out.append(combine_func(l, r))
    return out


def chain_join_3line(R1, R2, R3):
    # R1 ⋈ R2 on A2
    R1_2 = hash_join(
        R1, R2,
        left_key="A2", right_key="A2",
        combine_func=lambda r1, r2: {
            "A1": r1["A1"],
            "A2": r1["A2"],
            "A3": r2["A3"],
        },
    )

    # (R1 ⋈ R2) ⋈ R3 on A3
    R1_3 = hash_join(
        R1_2, R3,
        left_key="A3", right_key="A3",
        combine_func=lambda r12, r3: {
            "A1": r12["A1"],
            "A2": r12["A2"],
            "A3": r12["A3"],
            "A4": r3["A4"],
        },
    )

    return R1_3

# ----------------- Problem 5 dataset -----------------

def generate_data():
    R1, R2, R3 = [], [], []

    # R1: 1000 (i,5), 1000 (i,7), (2001,2002), then shuffle
    for i in range(1, 1001):
        R1.append({"A1": i, "A2": 5})
    for i in range(1001, 2001):
        R1.append({"A1": i, "A2": 7})
    R1.append({"A1": 2001, "A2": 2002})
    random.shuffle(R1)

    # R2: 1000 (5,i), 1000 (7,i), (2002,8), then shuffle
    for i in range(1, 1001):
        R2.append({"A2": 5, "A3": i})
    for i in range(1001, 2001):
        R2.append({"A2": 7, "A3": i})
    R2.append({"A2": 2002, "A3": 8})
    random.shuffle(R2)

    # R3: 2000 random (x,y) with x ∈ [2002,3000], y ∈ [1,3000], plus (8,30), shuffle
    for _ in range(2000):
        x = random.randint(2002, 3000)
        y = random.randint(1, 3000)
        R3.append({"A3": x, "A4": y})
    R3.append({"A3": 8, "A4": 30})
    random.shuffle(R3)

    return R1, R2, R3

# ----------------- Run both algorithms and show results -----------------

def main():
    random.seed(0)
    R1, R2, R3 = generate_data()

    # Save to CSV
    write_csv("R1.csv", R1, ["A1", "A2"])
    write_csv("R2.csv", R2, ["A2", "A3"])
    write_csv("R3.csv", R3, ["A3", "A4"])

    # Run Problem 2
    t0 = time.perf_counter()
    res_p2 = yannakakis_3line(R1, R2, R3)
    t1 = time.perf_counter()

    # Run Problem 3
    t2 = time.perf_counter()
    res_p3 = chain_join_3line(R1, R2, R3)
    t3 = time.perf_counter()

    # ---- PRINT ONLY TOP 5 RESULTS ----
    print("\nOutput (Yannakakis): Top 5 tuples")
    for r in res_p2[:5]:
        print(r)

    print("\nOutput (Chained Hash Joins) : Top 5 tuples")
    for r in res_p3[:5]:
        print(r)

    # Optional timing display
    print("\nYannakakis:", t1 - t0)
    print("Chained Hash Joins time:", t3 - t2)
    print("Same results: ->", {tuple(r.values()) for r in res_p2} == {tuple(r.values()) for r in res_p3})

if __name__ == "__main__":
    main()