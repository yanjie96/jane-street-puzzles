# Chain Reaction — July 2014

Official puzzle: <https://www.janestreet.com/puzzles/chain-reaction-index/>

## Statement (paraphrased)

Write down a chain of distinct integers between 1 and 100 such that
whenever `x` and `y` are consecutive in the chain, one of them evenly
divides the other. (The statement gives a chain of length 12 as an
example.) What is the longest chain possible?

## Answer

**77**, attained for example by

```text
58, 29, 87, 3, 69, 23, 46, 92, 2, 62, 31, 93, 1, 38, 76, 19, 95, 5,
35, 70, 14, 98, 49, 7, 77, 11, 99, 33, 66, 22, 44, 88, 8, 56, 28, 84,
42, 21, 63, 9, 81, 27, 54, 18, 36, 72, 12, 60, 20, 100, 50, 25, 75, 15,
45, 90, 30, 10, 40, 80, 16, 64, 32, 96, 24, 48, 6, 78, 39, 13, 26, 52,
4, 68, 34, 17, 51
```

Every consecutive pair above divides one way or the other (e.g.
29 | 58, 29 | 87, 3 | 87, 3 | 69, …), and no
value repeats. Optimality is discussed in step 6 below: an elementary
argument bounds any chain by 82, and an exact integer-programming
check (described there, not needed to run the code) proves that 77 is
best possible.

## Logical derivation

### 1. Reformulate as a longest-path problem

Build the *divisibility graph* on vertices `1..100`, joining `x ~ y`
when `x | y` or `y | x`. It has 382 edges. A valid chain is exactly a
path in this graph (no repeated vertices), and we want a longest path.
Longest path is NP-hard in general, so the work is in identifying
which vertices are hard to include and then searching the rest.

### 2. The bottleneck is the low-degree vertices

1 is adjacent to everything, but a path uses at most two edges
incident to 1. The vertices of degree at most 3 — call them *hard* —
are the 34 numbers

```text
29, 31, 37, 41, 43, 47, 49, 51, 53, 55, 57, 58, 59, 61, 62, 65, 67,
69, 71, 73, 74, 77, 79, 82, 83, 85, 86, 87, 89, 91, 93, 94, 95, 97
```

They fall into three families:

- **Primes in (50, 100]** — 53, 59, 61, 67, 71, 73, 79, 83, 89, 97.
  Their only neighbour is 1. A chain containing two of them would have
  to be exactly `p, 1, q`, so any long chain contains **at most one**
  of these ten, and then only as an endpoint next to 1. At least nine
  of the 100 numbers are therefore excluded already.
- **Primes in (33, 50] and their doubles** — 37, 41, 43, 47 and
  74, 82, 86, 94. Here `p` is adjacent only to 1 and `2p`, and `2p`
  only to 1, 2 and `p`. Including such a pair spends edges incident
  to 1 and/or 2, of which a path has only two each — and 2 is also
  needed to connect the even part of the graph.
- **Semiprimes `pq`** such as 55 = 5·11, 57 = 3·19, 65 = 5·13,
  85 = 5·17, 91 = 7·13 (and likewise 51, 58, 62, 69, 77, 87, 93, 95,
  …): their only neighbours are 1, `p` and `q`, so including one
  interior to the chain consumes two of the three scarce slots at
  1, `p`, `q`. The small prime factors (3, 5, 7, 11, 13, 17, 19) are
  shared by several semiprimes, so they cannot all be accommodated.

The remaining 66 vertices have degree at least 4 and are comparatively
easy to thread into a path.

### 3. An elementary upper bound of 82

Delete the five hub vertices `T = {1, 2, 3, 4, 5}` from the graph.
What remains splits into 20 connected components, of sizes

```text
1,1,1,1,1,1,1,1,1,1, 2,2,2,2, 3,3, 4, 5,5, 57
```

(the ten singletons are the primes above 50; the four pairs are
`{37,74}, {41,82}, {43,86}, {47,94}`; the triples are `{29,58,87}`
and `{31,62,93}`; and so on). Deleting five vertices from a path
leaves at most six pieces, and each piece lies inside one component,
so a chain can meet at most 6 of the 20 components. At least 14
components contribute nothing, and even in the best case those are
the 14 smallest: ten singletons and four pairs, 18 vertices. Hence
every chain has length at most `100 - 18 = 82`. This is computed by
`cut_upper_bound()` in `solution.py`.

### 4. Choosing which 23 numbers to drop

Guided by step 2, drop all ten large primes (sacrificing at most the
one that could conceivably appear), the four mid primes and their
doubles, and five semiprimes that compete hardest for hub slots:

```text
excluded = {53, 59, 61, 67, 71, 73, 79, 83, 89, 97,   # primes > 50
            37, 41, 43, 47, 74, 82, 86, 94,           # mid primes, doubles
            55, 57, 65, 85, 91}                       # semiprimes
```

That is 23 numbers, leaving 77 vertices: all 66 non-hard vertices
plus the 11 hard numbers 29, 31, 49, 51, 58, 62, 69, 77, 87, 93, 95.
(This particular excluded set is a construction choice, not claimed
to be forced; it is the one the exact check in step 6 also arrives
at, up to symmetry among the large primes.)

### 5. Finding a Hamiltonian path on the remaining 77 vertices

It remains to order the 77 kept vertices into a single chain. Plain
greedy extension gets stuck in the 60s, and naive backtracking is far
too slow on 77 vertices, so `solution.py` uses a randomised
*backbite* (rotation–extension) search, the standard heuristic for
Hamiltonian paths:

1. Grow a path greedily, always preferring the neighbour with the
   fewest unused onward neighbours (Warnsdorff-style), which tends to
   consume hard vertices before they become stranded.
2. Repeatedly try, in order: extend either end with an unused
   neighbour; insert an unused vertex between two consecutive path
   vertices that are both adjacent to it; or perform a *backbite*
   rotation — join an endpoint to an internal neighbour and reverse
   the tail. A rotation keeps the same vertex set but produces a new
   endpoint, and rotations whose new endpoint can reach an unused
   vertex are preferred.
3. Restart with the next seed if an attempt stalls. With the default
   seed the first attempt already covers all 77 vertices.

The resulting chain is the one printed in the Answer section, and
`is_valid_chain()` verifies distinctness, range, and every
divisibility step.

### 6. Optimality: exact integer-programming check

The bound of 82 from step 3 is not tight, so optimality of 77 was
verified separately with an exact integer program (this is a
computer-assisted proof; the solver is not a dependency of
`solution.py`). With a binary variable `x_e` for each of the 382
edges and `y_v` for each vertex, maximise `sum(y_v)` subject to

- `y_v <= deg_x(v) <= 2 y_v` for every vertex `v` (an included vertex
  has path-degree 1 or 2, an excluded one degree 0), and
- `sum(x_e) - sum(y_v) = -1` (a path on `k` vertices has `k - 1`
  edges).

Every chain is feasible for this program, so its optimum is an upper
bound on the answer. On its own the program allows disjoint cycles
alongside one path and gives the bound 79. Cycles are then excluded
by *subtour-elimination* cuts: whenever an optimal solution contains
a cycle component on a vertex set `C`, add the constraint
`x(E(C)) <= |C| - 1` (valid for any path, since a path induces at
most `|C| - 1` edges inside `C`) and re-solve. The successive optima
were 79, then 78, then 77, and at 77 the optimal solution was a
single path on exactly the 77 kept vertices of step 4. Since a relaxation
of the problem has optimum 77 and a chain of length 77 exists, 77 is
the longest possible chain length.

## Code mapping

- `build_graph(vertices)` — adjacency sets of the divisibility graph.
- `EXCLUDED` — the 23 dropped hard numbers from step 4, grouped by
  family.
- `find_chain()` / `_backbite_attempt()` / `_greedy_path()` — the
  rotation–extension Hamiltonian-path search of step 5.
- `is_valid_chain(chain)` — independent verification of all puzzle
  constraints.
- `cut_upper_bound()` — the vertex-cut bound of step 3 (returns 82).
- `solve()` — returns `(77, chain)`; `main()` prints the answer, the
  chain, and the elementary bound.

## Running

```sh
python3 solution.py
python3 -m unittest test_solution.py
```

`solution.py` prints `77`, an attaining chain, and the elementary
upper bound. The tests check the statement's example chain, the
degree facts used in step 2, the cut bound of 82, and that the search
produces a valid chain of length 77 using every kept vertex exactly
once. Standard library only; the search is seeded, so the output is
deterministic.
