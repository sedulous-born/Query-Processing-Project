import time
from collections import defaultdict


def load_relations():

    relations = {}
    tuples_100 = [(i, j) for i in range(1, 11) for j in range(1, 11)]

    for i in range(1, 8):
        relations[f'R{i}'] = tuples_100

    return relations


# ==============================================
# 1. GENERICJOIN ALGORITHM (Worst-case optimal)
# ==============================================
def generic_join(relations):

    start = time.time()

    # Phase 1: Triangle join R1 ⋈ R2 ⋈ R3 using AGM bound
    # Build indices for intersection
    r1_by_a2 = defaultdict(set)  # Map A2 -> set of A1
    for a1, a2 in relations['R1']:
        r1_by_a2[a2].add(a1)

    r3_by_a3 = defaultdict(set)  # Map A3 -> set of A1
    for a1, a3 in relations['R3']:
        r3_by_a3[a3].add(a1)

    # Process R2 and intersect
    triangle_results = []
    for a2, a3 in relations['R2']:
        a1_set_r1 = r1_by_a2[a2]
        a1_set_r3 = r3_by_a3[a3]
        valid_a1 = a1_set_r1.intersection(a1_set_r3)

        for a1 in valid_a1:
            triangle_results.append((a1, a2, a3))

    # Phase 2: Chain join R4 ⋈ R5 ⋈ R6 ⋈ R7
    # Build indices for efficient chain processing
    r4_by_a4 = defaultdict(set)  # Map A4 -> set of A3
    for a3, a4 in relations['R4']:
        r4_by_a4[a4].add(a3)

    r5_by_a5 = defaultdict(set)  # Map A5 -> set of A4
    for a4, a5 in relations['R5']:
        r5_by_a5[a5].add(a4)

    r7_by_a4 = defaultdict(set)  # Map A4 -> set of A6
    for a4, a6 in relations['R7']:
        r7_by_a4[a4].add(a6)

    # Process chain: R6 provides A5,A6, join backwards
    chain_results = []
    for a5, a6 in relations['R6']:
        # Get A4 values from R5
        a4_set_r5 = r5_by_a5[a5]

        for a4 in a4_set_r5:
            # Check R7 constraint
            if a6 in r7_by_a4[a4]:
                # Get A3 values from R4
                a3_set_r4 = r4_by_a4[a4]
                for a3 in a3_set_r4:
                    chain_results.append((a3, a4, a5, a6))

    # Phase 3: Join triangle and chain on A3
    # Build index on triangle results
    triangle_by_a3 = defaultdict(list)
    for a1, a2, a3 in triangle_results:
        triangle_by_a3[a3].append((a1, a2))

    # Perform final join
    final_results = []
    for a3, a4, a5, a6 in chain_results:
        for a1, a2 in triangle_by_a3[a3]:
            final_results.append((a1, a2, a3, a4, a5, a6))

    return len(final_results), time.time() - start


# ==============================================
# 2. GHW ALGORITHM (Generalized Hypertree Width)
# ==============================================
def ghw_join(relations):
    """
    Algorithm: GHW with tree decomposition and dynamic programming
    Tree Decomposition:
      Bag1: {A1,A2,A3} covered by {R1,R2}
      Bag2: {A3,A4} covered by {R4}
      Bag3: {A4,A5,A6} covered by {R5,R6}
    """
    start = time.time()

    # ====== TREE DECOMPOSITION ======
    # Bag 1: {A1,A2,A3} covered by R1,R2
    # Compute R1 ⋈ R2
    r1_index = defaultdict(list)
    for a1, a2 in relations['R1']:
        r1_index[a2].append(a1)

    bag1 = []
    for a2, a3 in relations['R2']:
        for a1 in r1_index[a2]:
            bag1.append((a1, a2, a3))

    # Apply R3 as semi-join (since R3 not in covering)
    r3_set = set(relations['R3'])
    bag1_filtered = [t for t in bag1 if (t[0], t[2]) in r3_set]

    # Bag 2: {A3,A4} covered by R4
    bag2 = relations['R4']

    # Bag 3: {A4,A5,A6} covered by R5,R6
    r5_index = defaultdict(list)
    for a4, a5 in relations['R5']:
        r5_index[a5].append(a4)

    bag3 = []
    for a5, a6 in relations['R6']:
        for a4 in r5_index[a5]:
            bag3.append((a4, a5, a6))

    # Apply R7 as semi-join
    r7_set = set(relations['R7'])
    bag3_filtered = [t for t in bag3 if (t[0], t[2]) in r7_set]

    # ====== DYNAMIC PROGRAMMING ALONG TREE ======
    # Build indices for DP
    bag1_by_a3 = defaultdict(list)
    for a1, a2, a3 in bag1_filtered:
        bag1_by_a3[a3].append((a1, a2))

    # Join Bag1 and Bag2 on A3
    temp_results = []
    for a3, a4 in bag2:
        for a1, a2 in bag1_by_a3[a3]:
            temp_results.append((a1, a2, a3, a4))

    # Build index for next join
    temp_by_a4 = defaultdict(list)
    for a1, a2, a3, a4 in temp_results:
        temp_by_a4[a4].append((a1, a2, a3))

    # Join with Bag3 on A4
    final_results = []
    for a4, a5, a6 in bag3_filtered:
        for a1, a2, a3 in temp_by_a4[a4]:
            final_results.append((a1, a2, a3, a4, a5, a6))

    return len(final_results), time.time() - start


# ==============================================
# 3. FHW ALGORITHM (Fractional Hypertree Width)
# ==============================================
def fhw_join(relations):

    start = time.time()

    # ====== COMPUTE BAGS WITH FRACTIONAL COVERS ======

    # Bag 1: Triangle computation using fractional cover {R1,R2,R3} with weight 0.5 each
    # Use AGM-bound triangle join: O(N^{1.5})

    # Build fractional indices (all relations equally weighted)
    r1_by_a2 = defaultdict(set)
    for a1, a2 in relations['R1']:
        r1_by_a2[a2].add(a1)

    r2_by_a3 = defaultdict(set)
    for a2, a3 in relations['R2']:
        r2_by_a3[a3].add(a2)

    r3_by_a1 = defaultdict(set)
    for a1, a3 in relations['R3']:
        r3_by_a1[a1].add(a3)

    # Compute triangle using intersection method (AGM-bound)
    triangle_results = []
    for a1 in range(1, 11):
        # Get A3 values from R3
        a3_from_r3 = r3_by_a1[a1]
        for a3 in a3_from_r3:
            # Get A2 values from R2 for this A3
            a2_from_r2 = r2_by_a3[a3]
            for a2 in a2_from_r2:
                # Check R1 constraint
                if a1 in r1_by_a2[a2]:
                    triangle_results.append((a1, a2, a3))

    # Build index on triangle results
    triangle_by_a3 = defaultdict(list)
    for a1, a2, a3 in triangle_results:
        triangle_by_a3[a3].append((a1, a2))

    # Bag 2: Simple - just R4
    bag2 = relations['R4']

    # Bag 3: Chain with triangle on A4,A6 using fractional cover {R5,R6,R7}
    # Build fractional indices
    r5_by_a4 = defaultdict(set)
    for a4, a5 in relations['R5']:
        r5_by_a4[a4].add(a5)

    r6_by_a5 = defaultdict(set)
    for a5, a6 in relations['R6']:
        r6_by_a5[a5].add(a6)

    r7_by_a4 = defaultdict(set)
    for a4, a6 in relations['R7']:
        r7_by_a4[a4].add(a6)

    # Compute chain using intersection method
    chain_by_a4 = defaultdict(list)
    for a4 in range(1, 11):
        # Get A5 values from R5
        a5_values = r5_by_a4[a4]
        for a5 in a5_values:
            # Get A6 values from R6
            a6_from_r6 = r6_by_a5[a5]
            # Get A6 values from R7
            a6_from_r7 = r7_by_a4[a4]
            # Intersection
            valid_a6 = a6_from_r6.intersection(a6_from_r7)

            for a6 in valid_a6:
                chain_by_a4[a4].append((a5, a6))

    # ====== JOIN BAGS USING AGM-BOUND JOIN ======
    # Join Bag1 and Bag2 on A3
    temp_results = []
    for a3, a4 in bag2:
        for a1, a2 in triangle_by_a3[a3]:
            temp_results.append((a1, a2, a3, a4))

    # Build index for next join
    temp_by_a4 = defaultdict(list)
    for a1, a2, a3, a4 in temp_results:
        temp_by_a4[a4].append((a1, a2, a3))

    # Join with Bag3 on A4
    final_results = []
    for a4 in range(1, 11):
        chain_tuples = chain_by_a4[a4]
        temp_tuples = temp_by_a4[a4]

        for a1, a2, a3 in temp_tuples:
            for a5, a6 in chain_tuples:
                final_results.append((a1, a2, a3, a4, a5, a6))

    return len(final_results), time.time() - start


# ==============================================
# MAIN EXECUTION
# ==============================================
def main():
    print("=" * 80)
    print("QUERY OPTIMIZATION ALGORITHMS IMPLEMENTATION")
    print("Query: q(A1,A2,A3,A4,A5,A6) :- R1(A1,A2), R2(A2,A3), R3(A1,A3),")
    print("       R4(A3,A4), R5(A4,A5), R6(A5,A6), R7(A4,A6)")
    print("=" * 80)

    # Load data
    print("\nLoading relations...")
    relations = load_relations()
    print(f"✓ Loaded 7 relations, each with {len(relations['R1'])} tuples")

    # Run algorithms
    print("\n" + "-" * 80)
    print("1. EXECUTING GENERICJOIN ALGORITHM")
    print("-" * 80)
    gj_count, gj_time = generic_join(relations)
   # print(f"Result size: {gj_count:,} tuples")
    print(f"Execution time: {gj_time:.6f} seconds")

    print("\n" + "-" * 80)
    print("2. EXECUTING GHW ALGORITHM")
    print("-" * 80)
    ghw_count, ghw_time = ghw_join(relations)
   # print(f"Result size: {ghw_count:,} tuples")
    print(f"Execution time: {ghw_time:.6f} seconds")

    print("\n" + "-" * 80)
    print("3. EXECUTING FHW ALGORITHM")
    print("-" * 80)
    fhw_count, fhw_time = fhw_join(relations)
    #print(f"Result size: {fhw_count:,} tuples")
    print(f"Execution time: {fhw_time:.6f} seconds")



if __name__ == "__main__":
    main()