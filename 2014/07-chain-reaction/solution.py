"""Jane Street monthly puzzle, July 2014: "Chain Reaction".

Find the longest chain of distinct integers from 1 to 100 such that
consecutive entries divide one another (in one direction or the other).

Approach (see README.md for the full derivation):

1. Model the problem as a longest-path problem in the "divisibility
   graph" on vertices 1..100, where x ~ y iff x | y or y | x.
2. The bottleneck vertices are the ones of degree <= 3 (the "hard"
   numbers): the ten primes above 50 (whose only neighbour is 1), the
   primes 37, 41, 43, 47 and their doubles, and the semiprimes pq
   whose only neighbours are 1, p and q.  A chain can use at most two
   edges incident to 1, so most hard numbers cannot all be included.
3. Dropping the 23 hard numbers listed in EXCLUDED leaves 77 vertices.
   A randomised "backbite" (rotation-extension) search then finds a
   Hamiltonian path through those 77 vertices, i.e. a chain of
   length 77.
4. An elementary vertex-cut argument (removing {1, 2, 3, 4, 5}) shows
   no chain has length above 82; the README describes an exact
   integer-programming check that closes the gap and proves 77 is
   optimal.

Running this file prints the answer (77) and an attaining chain.
Only the Python standard library is used.
"""

from __future__ import annotations

import random

N = 100

# Hard numbers dropped to obtain a 77-vertex induced subgraph that has
# a Hamiltonian path.  Grouped by the reason they are hard to include:
#
# * primes in (50, 100]: their only neighbour is 1, so a chain can
#   contain at most one of them, and only as an endpoint next to 1;
# * primes in (33, 50] and their doubles: p is adjacent only to 1 and
#   2p, and 2p only to 1, 2 and p, so including them spends the scarce
#   edges incident to 1 and 2;
# * five semiprimes pq adjacent only to 1, p and q, which compete for
#   the two chain-edges incident to their prime factors.
EXCLUDED = frozenset(
    [
        53, 59, 61, 67, 71, 73, 79, 83, 89, 97,  # primes > 50
        37, 41, 43, 47, 74, 82, 86, 94,          # primes in (33, 50], doubles
        55, 57, 65, 85, 91,                      # semiprimes pq
    ]
)


def build_graph(vertices):
    """Adjacency sets of the divisibility graph induced by `vertices`."""
    verts = list(vertices)
    return {
        v: {w for w in verts if w != v and (v % w == 0 or w % v == 0)}
        for v in verts
    }


def is_valid_chain(chain):
    """Check distinctness, range, and the divisibility condition."""
    if len(set(chain)) != len(chain):
        return False
    if any(not 1 <= v <= N for v in chain):
        return False
    return all(
        a % b == 0 or b % a == 0 for a, b in zip(chain, chain[1:])
    )


def _greedy_path(adjacency, rng):
    """Grow a path greedily, preferring low onward-degree vertices."""
    starts = sorted(adjacency, key=lambda v: (len(adjacency[v]), v))[:8]
    path = [rng.choice(starts)]
    used = {path[0]}
    while True:
        candidates = [v for v in adjacency[path[-1]] if v not in used]
        if not candidates:
            return path
        candidates.sort(
            key=lambda v: (
                sum(1 for w in adjacency[v] if w not in used),
                v,
            )
        )
        nxt = rng.choice(candidates[: min(3, len(candidates))])
        path.append(nxt)
        used.add(nxt)


def _backbite_attempt(adjacency, rng, max_steps=200_000):
    """Try to extend a greedy path to a Hamiltonian path.

    Repeatedly: extend either end with an unused neighbour if possible;
    otherwise insert an unused vertex between two consecutive path
    vertices; otherwise perform a "backbite" rotation -- join an
    endpoint to an internal neighbour and reverse the tail -- which
    keeps the same vertex set but produces a new endpoint.  Rotations
    whose new endpoint can reach an unused vertex are preferred.
    Returns the longest path seen (a Hamiltonian path on success).
    """
    total = len(adjacency)
    path = _greedy_path(adjacency, rng)
    used = set(path)
    best = list(path)
    steps_since_best = 0

    for _ in range(max_steps):
        if len(path) == total:
            return path
        steps_since_best += 1

        # 1. Extend either end.
        extended = False
        for end in (path[0], path[-1]):
            candidates = [v for v in adjacency[end] if v not in used]
            if candidates:
                candidates.sort(
                    key=lambda v: (
                        sum(1 for w in adjacency[v] if w not in used),
                        v,
                    )
                )
                nxt = rng.choice(candidates[: min(2, len(candidates))])
                path = [nxt] + path if end == path[0] else path + [nxt]
                used.add(nxt)
                extended = True
                break
        if extended:
            if len(path) > len(best):
                best = list(path)
                steps_since_best = 0
            continue

        # 2. Insert an unused vertex between consecutive path vertices.
        unused = [v for v in adjacency if v not in used]
        rng.shuffle(unused)
        inserted = False
        for u in unused:
            positions = [
                i
                for i in range(len(path) - 1)
                if u in adjacency[path[i]] and u in adjacency[path[i + 1]]
            ]
            if positions:
                i = rng.choice(positions)
                path = path[: i + 1] + [u] + path[i + 1 :]
                used.add(u)
                inserted = True
                break
        if inserted:
            if len(path) > len(best):
                best = list(path)
                steps_since_best = 0
            continue

        # 3. Backbite rotation to obtain a new endpoint.
        if rng.random() < 0.5:
            path = path[::-1]
        rotations = [
            i for i in range(len(path) - 2) if path[i] in adjacency[path[-1]]
        ]
        if not rotations:
            break
        promising = [
            i
            for i in rotations
            if any(w not in used for w in adjacency[path[i + 1]])
        ]
        if promising and rng.random() < 0.9:
            i = rng.choice(promising)
        else:
            i = rng.choice(rotations)
        path = path[: i + 1] + path[i + 1 :][::-1]

        if steps_since_best > 20_000:
            break

    return best


def find_chain(seed=0, max_attempts=100):
    """Search for a Hamiltonian path on the 77 kept vertices.

    Deterministic for a given seed; successive attempts use successive
    seeds.  Raises RuntimeError if no attempt succeeds (not expected:
    the first attempt already succeeds for the default seed).
    """
    kept = [v for v in range(1, N + 1) if v not in EXCLUDED]
    adjacency = build_graph(kept)
    for attempt in range(max_attempts):
        rng = random.Random(seed + attempt)
        path = _backbite_attempt(adjacency, rng)
        if len(path) == len(kept) and is_valid_chain(path):
            return path
    raise RuntimeError("backbite search did not find a Hamiltonian path")


def cut_upper_bound(cut=(1, 2, 3, 4, 5)):
    """Elementary upper bound from deleting a small vertex cut.

    Deleting `cut` from any chain leaves at most len(cut) + 1 pieces,
    and each piece lies inside a single connected component of the
    graph with `cut` removed.  So at most len(cut) + 1 components can
    contribute vertices to the chain; every other component is
    excluded entirely.  To maximise the chain one would keep the
    largest components, hence

        length <= N - (sum of the smallest component sizes that
                       must be dropped).

    For cut = {1, 2, 3, 4, 5} this gives 82 (see README.md).
    """
    adjacency = build_graph(range(1, N + 1))
    removed = set(cut)
    seen = set()
    component_sizes = []
    for v in range(1, N + 1):
        if v in removed or v in seen:
            continue
        stack = [v]
        size = 0
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            size += 1
            stack.extend(w for w in adjacency[u] if w not in removed)
        component_sizes.append(size)

    pieces = len(cut) + 1
    dropped = len(component_sizes) - pieces
    if dropped <= 0:
        return N
    component_sizes.sort()
    return N - sum(component_sizes[:dropped])


def solve():
    """Return (answer, chain): the longest chain length and a witness."""
    chain = find_chain()
    assert is_valid_chain(chain)
    assert set(chain).isdisjoint(EXCLUDED)
    return len(chain), chain


def main():
    answer, chain = solve()
    print(answer)
    print(", ".join(map(str, chain)))
    print(f"(elementary vertex-cut upper bound: {cut_upper_bound()})")


if __name__ == "__main__":
    main()
