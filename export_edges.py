"""Write the full product-graph edge list determined by certificate.json.

Usage: python3 export_edges.py [output.tsv]

Vertices are numbered 0..1235519 in mixed radix over the factor orders
(960, 9, 11, 13). Each undirected edge is written once, as "u<TAB>v" with
u < v. The expected total is 4,324,320 edges. Standard library only.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).parent


def main():
    out_path = sys.argv[1] if len(sys.argv) > 1 else "edges.tsv"
    cert = json.load(open(HERE / "certificate.json"))
    factors = cert["factors"]
    ns = [f["n"] for f in factors]
    n = math.prod(ns)
    assert cert["degree"] == 7 and n == 1235520

    moves = []
    for f in factors:
        m, p, q, t = f["factors"]

        def inverse(a):
            b = [None] * len(a)
            for i, j in enumerate(a):
                b[j] = i
            return b

        moves.append([m, p, inverse(p), q, inverse(q), t, inverse(t)])

    strides = [math.prod(ns[i + 1:]) for i in range(len(ns))]
    count = 0
    with open(out_path, "w") as fh:
        for v in range(n):
            coords = [v // s % q for s, q in zip(strides, ns)]
            for k in range(7):
                u = sum(s * moves[i][k][coords[i]] for i, s in enumerate(strides))
                if u > v:
                    fh.write(f"{v}\t{u}\n")
                    count += 1
    assert count == n * 7 // 2 == 4324320, count
    print(f"wrote {count} edges to {out_path}")


if __name__ == "__main__":
    main()
