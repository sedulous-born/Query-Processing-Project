import csv
from collections import defaultdict
from pathlib import Path


R1_FILE = Path("R1.csv")
R2_FILE = Path("R2.csv")
OUT_FILE = Path("join_result.csv")



def load_R1(path: Path):
    rows = []
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            a = int(row["A"])
            b = int(row["B"])
            rows.append((a, b))
    return rows


def load_R2(path: Path):
    rows = []
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            b = int(row["B"])
            c = int(row["C"])
            rows.append((b, c))
    return rows


# Hash join implementation

def build_hash_on_R2(R2):

    h = defaultdict(list)
    for (b, c) in R2:
        h[b].append((b, c))
    return h


def hash_join(R1, R2):

    h = build_hash_on_R2(R2)
    result = []

    for (a, b) in R1:
        if b in h:
            for (b2, c) in h[b]:
                result.append((a, b2, c))
    return result


def write_result(path: Path, rows):
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["A", "B", "C"])
        for (a, b, c) in rows:
            writer.writerow([a, b, c])


# print table

def print_table(rows):
    print("+----+----+----+")
    print("| A  | B  | C  |")
    print("+----+----+----+")
    for (a, b, c) in rows:
        print(f"| {a:<2} | {b:<2} | {c:<2} |")
    print("+----+----+----+")



# 1. Load input relations
R1 = load_R1(R1_FILE)
R2 = load_R2(R2_FILE)

# 2. Perform hash join
joined = hash_join(R1, R2)

# 3. Save to CSV
write_result(OUT_FILE, joined)

# 4. Print summary
print("\n-- Hash Join Result --\n")
print(f"Loaded {len(R1)} tuples from R1 and {len(R2)} tuples from R2")
print(f"Join produced {len(joined)} tuples:\n")
print_table(joined)
print(f"\nResults written to: {OUT_FILE.resolve()}\n")