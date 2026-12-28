#!/usr/bin/env python3
"""Independent checker for the N(7) certificate.

Written separately from the other verifiers; shares no code with them.  Pure standard library.

Method (deliberately different from the supplied verifiers):
  * The 960-vertex core is rebuilt as explicit adjacency *sets* from the
    seven move tables and compared, edge for edge and cover for cover,
    with graph_960.json.  Degrees, symmetry, loops and the four odd
    covers are checked on those sets directly.
  * Every factor's move tables are checked as functions: each is a
    permutation of its coordinate set, M composed with itself is the
    identity, and each labelled move composed with its inverse label
    is the identity on every coordinate value (this is what makes the
    product adjacency symmetric).
  * Each local cover is checked by counting, for every coordinate
    value, how many of the seven labelled moves land inside the cover.
  * The full product graph is then enumerated vertex by vertex
    (1,235,520 vertices, integer mixed-radix codes).  For every vertex
    the seven neighbour codes are formed and checked to be pairwise
    distinct and different from the vertex itself.  Together with the
    inverse-label check above this proves the product graph is simple,
    undirected and 7-regular, with no appeal to the first-coordinate
    argument alone (that argument is also checked directly).
  * Product cover sizes are counted during the same enumeration.
    Exact neighbour counts in the product follow from the local counts
    because the seven neighbours are distinct (checked exhaustively)
    and a neighbour lies in the projection cover iff the corresponding
    labelled move lands in the local cover (definition of the cover).
  * Lower-bound arithmetic: the denominators 2(7+r)(7+s) for
    1<=r<s<=6 are each coprime to 49 and their lcm is recomputed.

Usage: independent_check.py [certificate.json] [graph_960.json]
Exit code 0 and a PASS line on success; AssertionError otherwise.
"""
import itertools
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE


def fail(msg):
    raise AssertionError(msg)


def load(path):
    with open(path) as fh:
        return json.load(fh)


def inverse_table(table, n, what):
    """Inverse of a permutation table, built via an image->preimage dict."""
    if len(table) != n:
        fail(f"{what}: table length {len(table)} != {n}")
    preimage = {}
    for src, dst in enumerate(table):
        if not isinstance(dst, int) or not 0 <= dst < n:
            fail(f"{what}: image {dst!r} out of range")
        if dst in preimage:
            fail(f"{what}: not a permutation, image {dst} repeated")
        preimage[dst] = src
    if len(preimage) != n:
        fail(f"{what}: not a permutation of range({n})")
    return [preimage[v] for v in range(n)]


def main():
    cert_path = Path(sys.argv[1]) if len(sys.argv) > 1 else ORIGINAL / "certificate.json"
    core_path = Path(sys.argv[2]) if len(sys.argv) > 2 else ORIGINAL / "graph_960.json"
    cert = load(cert_path)

    if cert.get("degree") != 7:
        fail("degree field is not 7")
    factors = cert["factors"]
    sizes = [f["n"] for f in factors]
    if sizes != [960, 9, 11, 13]:
        fail(f"unexpected factor sizes {sizes}")

    # ---- per-factor move tables -------------------------------------
    # moves[i] = list of 7 tables; labels 0..6 = M, P, P^-1, Q, Q^-1, T, T^-1
    # inv_label[k] = label of the inverse move.
    inv_label = [0, 2, 1, 4, 3, 6, 5]
    all_moves = []
    cover_of = {}          # r -> (factor index, frozenset)
    for i, f in enumerate(factors):
        n = f["n"]
        raw = f["factors"]
        if len(raw) != 4:
            fail(f"factor {i}: expected 4 tables M,P,Q,T")
        m, p, q, t = raw
        # validate all four are permutations (inverse_table does this)
        m_inv = inverse_table(m, n, f"factor {i} M")
        if m_inv != list(m):
            fail(f"factor {i}: M is not an involution")
        moves = [list(m), list(p), inverse_table(p, n, f"factor {i} P"),
                 list(q), inverse_table(q, n, f"factor {i} Q"),
                 list(t), inverse_table(t, n, f"factor {i} T")]
        # inverse-label composition is identity on every coordinate value
        for k in range(7):
            back = moves[inv_label[k]]
            fwd = moves[k]
            for v in range(n):
                if back[fwd[v]] != v:
                    fail(f"factor {i}: move {k} not undone by label {inv_label[k]} at {v}")
        all_moves.append(moves)

        for r_str, members in f["covers"].items():
            r = int(r_str)
            if r in cover_of:
                fail(f"cover r={r} supplied twice")
            if len(set(members)) != len(members):
                fail(f"cover r={r}: duplicate members")
            if any(not isinstance(v, int) or not 0 <= v < n for v in members):
                fail(f"cover r={r}: member out of range")
            cover = frozenset(members)
            # local exact-count check, counting labelled moves
            for v in range(n):
                hits = 0
                for k in range(7):
                    if moves[k][v] in cover:
                        hits += 1
                want = 0 if v in cover else r
                if hits != want:
                    fail(f"factor {i} cover r={r}: vertex {v} has {hits} "
                         f"moves into cover, want {want}")
            cover_of[r] = (i, cover)

    if sorted(cover_of) != list(range(1, 8)):
        fail(f"covers present for r={sorted(cover_of)}, want 1..7")

    # ---- first-coordinate distinctness (the symbolic simplicity proof)
    first = all_moves[0]
    for v in range(sizes[0]):
        images = [first[k][v] for k in range(7)]
        if v in images:
            fail(f"core vertex {v}: a move fixes it (loop in product)")
        if len(set(images)) != 7:
            fail(f"core vertex {v}: move images not distinct {images}")

    # ---- 960 core as explicit adjacency sets vs graph_960.json ------
    adjacency = [set() for _ in range(sizes[0])]
    for v in range(sizes[0]):
        for k in range(7):
            adjacency[v].add(first[k][v])
    for v in range(sizes[0]):
        if len(adjacency[v]) != 7:
            fail(f"core vertex {v}: degree {len(adjacency[v])} != 7")
        if v in adjacency[v]:
            fail(f"core vertex {v}: loop")
        for w in adjacency[v]:
            if v not in adjacency[w]:
                fail(f"core adjacency asymmetric at {v}->{w}")
    core_edges = {(v, w) for v in range(sizes[0]) for w in adjacency[v] if v < w}
    if len(core_edges) != 3360:
        fail(f"core edge count {len(core_edges)} != 3360")

    core = load(core_path)
    if core["n"] != 960 or core["degree"] != 7:
        fail("graph_960.json header mismatch")
    file_edges = set()
    for e in core["edges"]:
        u, w = e
        if not 0 <= u < w < 960:
            fail(f"graph_960.json: bad edge {e}")
        file_edges.add((u, w))
    if file_edges != core_edges:
        fail("graph_960.json edge set != move-table adjacency of factor 0")
    for r_str, members in core["covers"].items():
        r = int(r_str)
        if cover_of[r][0] != 0 or set(members) != set(cover_of[r][1]):
            fail(f"graph_960.json cover r={r} != certificate cover")
        # direct check on adjacency sets
        cover = set(members)
        for v in range(960):
            hits = len(adjacency[v] & cover)
            want = 0 if v in cover else r
            if hits != want:
                fail(f"core cover r={r}: vertex {v} has {hits} neighbours "
                     f"in cover, want {want}")

    # ---- full product enumeration -----------------------------------
    n_total = math.prod(sizes)
    if n_total != 1235520:
        fail(f"product order {n_total} != 1235520")
    # strides for code = ((a*9 + b)*11 + c)*13 + d
    strides = [sizes[1] * sizes[2] * sizes[3], sizes[2] * sizes[3], sizes[3], 1]
    # contrib[i][k][v] = stride_i * (move k of factor i applied to v)
    contrib = []
    for i in range(4):
        per_move = []
        for k in range(7):
            table = all_moves[i][k]
            per_move.append([strides[i] * table[v] for v in range(sizes[i])])
        contrib.append(per_move)
    # membership flags per r, indexed by the relevant coordinate value
    member_flag = {}
    for r, (i, cover) in cover_of.items():
        flags = bytearray(sizes[i])
        for v in cover:
            flags[v] = 1
        member_flag[r] = (i, flags)
    cover_count = {r: 0 for r in range(1, 8)}

    c0, c1, c2, c3 = contrib
    s0, s1, s2 = strides[0], strides[1], strides[2]
    vertices_seen = 0
    for a in range(sizes[0]):
        base_a = a * s0
        na = [c0[k][a] for k in range(7)]
        in_a = [r for r in (1, 3, 5, 7) if member_flag[r][1][a]]
        for b in range(sizes[1]):
            base_b = base_a + b * s1
            nb = [c1[k][b] for k in range(7)]
            in_b = in_a + ([2] if member_flag[2][1][b] else [])
            for c in range(sizes[2]):
                base_c = base_b + c * s2
                nc = [c2[k][c] for k in range(7)]
                in_c = in_b + ([4] if member_flag[4][1][c] else [])
                partial = [na[k] + nb[k] + nc[k] for k in range(7)]
                for d in range(sizes[3]):
                    code = base_c + d
                    neigh = [partial[k] + c3[k][d] for k in range(7)]
                    if code in neigh:
                        fail(f"product vertex {code}: loop")
                    if len(set(neigh)) != 7:
                        fail(f"product vertex {code}: neighbours not distinct")
                    for r in in_c:
                        cover_count[r] += 1
                    if member_flag[6][1][d]:
                        cover_count[6] += 1
                    vertices_seen += 1
    if vertices_seen != n_total:
        fail(f"enumerated {vertices_seen} vertices, want {n_total}")

    expected_sizes = {r: n_total * r // (7 + r) for r in range(1, 8)}
    if cover_count != expected_sizes:
        fail(f"product cover sizes {cover_count} != {expected_sizes}")
    edges = n_total * 7 // 2
    if edges != 4324320:
        fail(f"edge count {edges} != 4324320")

    # ---- lower-bound arithmetic --------------------------------------
    denominators = []
    for r, s in itertools.combinations(range(1, 7), 2):
        den = 2 * (7 + r) * (7 + s)
        if math.gcd(den, 49) != 1:
            fail(f"denominator {den} not coprime to 49")
        denominators.append(den)
    lower = math.lcm(*denominators)
    if lower != 1235520:
        fail(f"lcm of denominators {lower} != 1235520")
    if lower != n_total:
        fail("construction order does not attain the lower-bound divisor")

    print(f"PASS independent: core adjacency sets match graph_960.json "
          f"(960 vertices, 3360 edges, covers r=1,3,5,7); "
          f"all factor moves are permutations, M involution on every factor, "
          f"inverse labels compose to identity; local exact counts hold for "
          f"r=1..7; full product enumerated: {n_total} vertices, every vertex "
          f"has 7 distinct neighbours, none itself; {edges} undirected edges; "
          f"product cover sizes {cover_count}; "
          f"lcm of lower-bound denominators = {lower}")


if __name__ == "__main__":
    main()
