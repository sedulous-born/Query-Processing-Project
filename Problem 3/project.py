import sys
import csv
import time
from collections import defaultdict

def read_csv_ints(path):
    rows = []
    with open(path, newline='') as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append({k: int(v) for k, v in r.items()})
    return rows

def hash_join(left_rows, right_rows, left_key, right_key, combine_func):
    index = defaultdict(list)
    for r in right_rows:
        index[r[right_key]].append(r)

    out = []
    for l in left_rows:
        key = l[left_key]
        for r in index.get(key, []):
            out.append(combine_func(l, r))
    return out

def chain_join_csv(file_paths):

    if len(file_paths) < 2:
        raise ValueError("Need at least two CSV files to join.")


    left_rows = read_csv_ints(file_paths[0])
    left_cols = list(left_rows[0].keys()) if left_rows else []

    for i in range(1, len(file_paths)):
        right_rows = read_csv_ints(file_paths[i])
        if not right_rows:
            left_rows = []   
            break
        right_cols = list(right_rows[0].keys())

      
        left_key = left_cols[-1]
        right_key = right_cols[0]


        def make_combine(rcols, rkey):
            def combine(l, r):
                out = dict(l) 
                for c in rcols:
                    if c == rkey:
                        continue
                    out[c] = r[c]
                return out
            return combine

        combine_func = make_combine(right_cols, right_key)


        left_rows = hash_join(left_rows, right_rows, left_key, right_key, combine_func)

       
        left_cols = left_cols + [c for c in right_cols if c != right_key]

    return left_rows

def main():
    if len(sys.argv) > 1:
        files = sys.argv[1:]
    else:
        files = ["R1.csv", "R2.csv", "R3.csv"]

    try:
        t0 = time.perf_counter()
        results = chain_join_csv(files)
        t1 = time.perf_counter()
    except Exception as e:
        print("Error:", e)
        sys.exit(1)

    print(f"Chained join over {len(files)} relations produced {len(results)} output tuples")
    print(f"Runtime: {t1 - t0:.6f} seconds")
    print("\nTop 5 tuples:")
    for r in results[:5]:
        print(r)

if __name__ == "__main__":
    main()