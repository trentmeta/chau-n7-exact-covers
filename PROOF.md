# Proof that N(7) = 1,235,520

Credit: Trentmeta — prepared with AI assistance.

Status: this document and the accompanying certificate have been checked by
the computational verifiers in this repository. Computational verification is
not external peer review. This result has not been externally peer reviewed.

## Statement

For a finite nonempty simple undirected 7-regular graph G, an *independent
exact r-cover* is a subset S_r of the vertices such that each vertex in S_r
has zero neighbors in S_r, and each vertex outside S_r has exactly r
neighbors in S_r. Let N(7) denote the least number of vertices of such a
graph that has an independent exact r-cover for every r = 1, ..., 7 (the
seven sets may differ).

**Claim.** N(7) = 1,235,520.

The degree-seven case is the case identified as open by Hou Tin Chau in
*Graphs with Independent Exact r-covers for all r*
(https://arxiv.org/abs/2501.05854v2), Question 4.1 and the paragraph before
Proposition 4.8, and again in Chau's PhD thesis (reference 2 below),
Chapter 4, Section 4.4. The construction below uses the graph product idea from
that paper, together with a 960-vertex graph carrying the three odd covers
r = 1, 3, 5 and the bipartite cover r = 7 simultaneously.

No prior claim of this result was found in the sources examined as of December 27, 2026.

## Lower bound

Let n be the order of G and let L = S_7, R = V(G) \ L. Every vertex of R has
exactly 7 neighbors in L, and G is 7-regular, so every edge crosses between
L and R. Counting those crossing edges from each side gives
7|L| = 7|R|, so |L| = |R| = n/2.

For each r in 1, ..., 6 write a = |S_r ∩ L| and b = |S_r ∩ R|. Counting
edges from S_r ∩ L to R \ S_r in two ways gives 7a = r(n/2 − b): each vertex
of S_r ∩ L sends all 7 of its edges into R \ S_r, and each vertex of
R \ S_r has exactly r neighbors in S_r, all of them in L. Swapping the
roles of L and R gives 7b = r(n/2 − a). Subtracting gives
7(a − b) = r(a − b), that is (7 − r)(a − b) = 0; since r ≤ 6, a = b.
Solving
gives

    a = b = rn / (2(7 + r)).

For distinct r, s in 1, ..., 6 put x = |S_r ∩ S_s ∩ L|,
y = |S_r ∩ S_s ∩ R|, a_r = rn / (2(7 + r)), a_s = sn / (2(7 + s)). Count
edges from (S_r \ S_s) ∩ L to (S_s \ S_r) ∩ R, using independence of S_r
and S_s: s(a_r − x) = r(a_s − y). Swapping sides gives
s(a_r − y) = r(a_s − x). Subtracting yields (r + s)(x − y) = 0, so x = y.
Substituting back and dividing by r − s (nonzero, since r and s are
distinct) gives

    x = rsn / (2(7 + r)(7 + s)).

The number of vertices in L outside S_r ∪ S_s is therefore
49n / (2(7 + r)(7 + s)). This is an integer. The denominator
2(7 + r)(7 + s) is coprime to 49, since each of 8, ..., 13 is coprime to
7; hence every such denominator with 1 ≤ r < s ≤ 6 divides n. The
least common multiple of these fifteen numbers is 1,235,520. Hence every
graph satisfying the condition has order divisible by 1,235,520, and in
particular N(7) ≥ 1,235,520. This argument obtains the published lower
bound without needing pairs involving r = 7.

## Construction attaining the bound

`certificate.json` names four factors of orders 960, 9, 11, 13. For each
factor it lists four permutations M, P, Q, T and subsets labeled by their
required exact neighbor counts. The seven labeled moves are
M, P, P⁻¹, Q, Q⁻¹, T, T⁻¹. The product graph has as vertices the tuples with
coordinates in the four factors; a neighbor of a tuple is obtained by
applying the same labeled move in every coordinate.

M is an involution on each factor, and every other move appears together
with its inverse, so adjacency is undirected. On the 960-vertex factor
the seven neighbors of every vertex are distinct and none equals the
starting vertex; hence the full product graph is simple and exactly
7-regular, whether or not the other factors have repeated or fixed local
moves. The product graph has

    960 · 9 · 11 · 13 = 1,235,520 vertices
    1,235,520 · 7 / 2 = 4,324,320 undirected edges.

For r = 1, 3, 5, 7 the certificate supplies a subset of the 960-vertex
factor. For r = 2, 4, 6 it supplies a subset of the 9-, 11-, and
13-vertex factor respectively. The corresponding cover of the product graph
is the inverse image of that subset under the coordinate projection. The
exact neighbor count of a product vertex depends only on the indicated
coordinate, because all seven moves act on that coordinate exactly as they
act in the factor. The cover sizes for r = 1 through 7 are 154,440;
274,560; 370,656; 449,280; 514,800; 570,240; and 617,760.

Each local count is checked for every local vertex by `check_compact.py`
(standard library only). `verify_certificate.py` separately enumerates all
1,235,520 product vertices and checks their actual neighbors, the inverse
moves, simplicity, regularity, and each of the seven covers. Together with
the lower bound, this gives N(7) = 1,235,520.

## The 960-vertex core

`graph_960.json` is the explicit edge list of the 960-vertex factor: a
7-regular bipartite graph with 3,360 edges and independent exact covers of
sizes 120, 288, 400, 480 for r = 1, 3, 5, 7. `check.py` verifies it
directly from the edge list. `graph_40.json` is a smaller control case
(degree 3, 40 vertices, 60 edges, covers for r = 1, 2, 3) checked by the
same script. `graph_cover.py` is the search program that produced these
graphs (mixed-integer feasibility over membership patterns, exact integer
replay, then a bipartite realization); `lift.py` converts the 960-vertex
edge list into the compact permutation certificate. Neither program is
needed to verify the result: the certificate and the verifiers stand alone.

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
