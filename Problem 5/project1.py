import csv
import time
from collections import defaultdict

def read_csv(filename):
    """
    Read a CSV into a list of dicts with integer values.
    Assumes header row with the correct column names.
    """
    rows = []
    with open(filename, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            # convert all values to int
            rows.append({k: int(v) for k, v in row.items()})
    return rows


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



def main():

    R1 = read_csv("R1.csv")  
    R2 = read_csv("R2.csv")   
    R3 = read_csv("R3.csv")   

    t0 = time.perf_counter()
    res_p2 = yannakakis_3line(R1, R2, R3)
    t1 = time.perf_counter()


    t2 = time.perf_counter()
    res_p3 = chain_join_3line(R1, R2, R3)
    t3 = time.perf_counter()


    set_p2 = {tuple(r.values()) for r in res_p2}
    set_p3 = {tuple(r.values()) for r in res_p3}


    print("Problem 2 (Yannakakis) output size:", len(res_p2))
    print("Problem 3 (Chained joins) output size:", len(res_p3))
    print("Results match? ->", set_p2 == set_p3)

    print("Problem 2 runtime:", t1 - t0, "seconds")
    print("Problem 3 runtime:", t3 - t2, "seconds")

    print("\nTop 5 tuples from Problem 2:")
    for r in res_p2[:5]:
        print(r)

    print("\nTop 5 tuples from Problem 3:")
    for r in res_p3[:5]:
        print(r)


if __name__ == "__main__":
    main()
