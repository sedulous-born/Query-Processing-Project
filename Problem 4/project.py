import random
from collections import defaultdict
import time


def generate_data(n):
    R1 = []
    for i in range(1, n + 1):
        x = random.randint(1, 5000)
        R1.append({"A1": i, "A2": x})

    R2 = []
    for j in range(1, n + 1):
        y = random.randint(1, 5000)
        R2.append({"A2": y, "A3": j})

    R3 = []
    for l in range(1, n + 1):
        R3.append({"A3": l, "A4": l})

    return R1, R2, R3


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
                    "A4": r3["A4"]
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

    R1_2 = hash_join(
        R1, R2,
        left_key="A2",
        right_key="A2",
        combine_func=lambda r1, r2: {
            "A1": r1["A1"],
            "A2": r1["A2"],
            "A3": r2["A3"],
        }
    )

    R1_3 = hash_join(
        R1_2, R3,
        left_key="A3",
        right_key="A3",
        combine_func=lambda r12, r3: {
            "A1": r12["A1"],
            "A2": r12["A2"],
            "A3": r12["A3"],
            "A4": r3["A4"],
        }
    )

    return R1_3



def main():
    R1, R2, R3 = generate_data(100)

    start = time.perf_counter()
    res_p2 = yannakakis_3line(R1, R2, R3)
    time_p2 = time.perf_counter() - start


    start = time.perf_counter()
    res_p3 = chain_join_3line(R1, R2, R3)
    time_p3 = time.perf_counter() - start

    print("\nOutput (Yannakakis): ")
    for r in res_p2:
        print(r)

    print("\nOutput (Chained Hash Joins): ")
    for r in res_p3:
        print(r)

    print("\nRunning Times: ")
    print("Problem 2 time:", time_p2, "seconds")
    print("Problem 3 time:", time_p3, "seconds")

if __name__ == "__main__":
    main()
