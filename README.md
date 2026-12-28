# Chau's degree-seven independent exact cover problem: N(7) = 1,235,520

Credit: Trentmeta — prepared with AI assistance.

This repository documents a construction attaining the lower bound for the
degree-seven case of Hou Tin Chau's independent exact r-cover problem, with
a machine-checkable certificate and independent verifiers.

**Status.** The certificate has been checked computationally by the
verifiers in this repository (see Reproduction below). Computational
verification is not external peer review, and this result has not been
externally peer reviewed. Independent checking and review are welcome.

No prior claim of this result was found in the sources examined as of December 27, 2026.

## Result

For a finite nonempty simple undirected 7-regular graph G, an *independent
exact r-cover* is a subset S_r such that each vertex in S_r has zero
neighbors in S_r, and each vertex outside S_r has exactly r neighbors in
S_r. Let N(7) be the least number of vertices of such a graph having a
cover for every r = 1, ..., 7 (the seven sets may differ).

**N(7) = 1,235,520.**

- Every such graph has order divisible by 1,235,520 (counting argument in
  `PROOF.md`, obtaining Chau's lower bound).
- The certificate in this repository specifies a 7-regular graph with
  1,235,520 vertices and 4,324,320 edges, together with independent exact
  r-covers for every r = 1, ..., 7. Cover sizes for r = 1 through 7 are
  154,440; 274,560; 370,656; 449,280; 514,800; 570,240; 617,760.

The graph is a product of four factors of orders 960, 9, 11, 13
(960 · 9 · 11 · 13 = 1,235,520), following the graph product idea in Chau's
paper. The 960-vertex factor carries the covers for r = 1, 3, 5, 7; the
9-, 11-, and 13-vertex factors carry r = 2, 4, 6 respectively. The full
proof is in `PROOF.md`.

## Contents

| File | What it is |
| --- | --- |
| `PROOF.md` | Full proof: lower bound, construction, references |
| `certificate.json` | Compact exact witness: four factors, permutations, cover subsets |
| `graph_960.json` | Explicit edge list of the 960-vertex core (3,360 edges) with its covers |
| `graph_40.json` | Degree-3 control case: 40 vertices, 60 edges, covers for r = 1, 2, 3 |
| `check_compact.py` | Standard-library verifier for the certificate (no dependencies) |
| `verify_certificate.py` | Exhaustive verifier over all 1,235,520 product vertices (needs NumPy) |
| `independent_check.py` | Separately written standard-library checker: explicit core adjacency sets plus full product enumeration |
| `check.py` | Independent edge-list checker for `graph_40.json` and `graph_960.json` |
| `export_edges.py` | Writes the full product graph edge list (4,324,320 edges) on demand |
| `lift.py` | Regenerates `certificate.json` from `graph_960.json` |
| `graph_cover.py` | Search program that produced the core graphs (needs NumPy and SciPy) |
| `SHA256SUMS` | SHA-256 checksums for the files above |

The full 4.3-million-edge list is not stored in the repository; it is
determined by `certificate.json` and can be written out with
`export_edges.py`.

## Reproduction

Requires Python 3. The main verifier uses only the standard library.

```sh
# 1. Verify the certificate (standard library only)
python3 check_compact.py

# 2. Verify the explicit core graphs from their edge lists
python3 check.py graph_40.json graph_960.json

# 3. Exhaustive check of every product vertex (requires NumPy)
python3 verify_certificate.py

# 3b. Independent checker, standard library only
python3 independent_check.py

# 4. Check file integrity
sha256sum -c SHA256SUMS
```

Expected output includes:

```text
PASS: product graph is simple undirected 7-regular; all seven exact independent covers; minimum 1235520
EXHAUSTIVE CHECK PASS 1235520 vertices 4324320 undirected edges ...
```

Optional, to regenerate artifacts from scratch (run in a copy of the
repository, since these overwrite JSON files in the working directory):

```sh
python3 lift.py          # rebuild certificate.json from graph_960.json
python3 graph_cover.py   # regenerate graph_40.json and graph_960.json (NumPy + SciPy)
python3 export_edges.py edges.tsv   # write the full product edge list
```

## References

1. Hou Tin Chau, *Graphs with Independent Exact r-covers for all r*,
   https://arxiv.org/abs/2501.05854v2 (Question 4.1; paragraph before
   Proposition 4.8).
2. Hou Tin Chau, *Some isoperimetric-type problems on graphs*, PhD thesis,
   University of Bristol, Date of Award 17 March 2026. Chapter 4,
   Section 4.4, printed page 79, still identifies the degree-seven case as
   the smallest open case, with a factor-of-2 gap between the lower and
   upper bounds. Record:
   https://research-information.bris.ac.uk/en/studentTheses/some-isoperimetric-type-problems-on-graphs/
   PDF:
   https://research-information.bris.ac.uk/ws/portalfiles/portal/485127354/Final_Copy_2026_03_17_Chau_H_T_PhD.pdf

## License

MIT. See `LICENSE`.
