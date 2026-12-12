"""A minimum-support maximum-coverage template. Labels are zero-based."""
from itertools import combinations
from math import comb


def rotate(block):
    # Three 4-cycles and a fixed point on the first thirteen labels.
    return tuple(sorted(4*(i//4) + (i+1) % 4 if i < 12 else i for i in block))


def template():
    blocks = []
    for seed in [(0, 1, 2, 4, 8), (0, 1, 5, 10, 12), (0, 4, 5, 6, 11),
                 (0, 7, 8, 9, 10), (4, 6, 8, 10, 12)]:
        block = seed
        while block not in blocks:
            blocks.append(block)
            block = rotate(block)
    return blocks + [(0, 1, 6, 9, 13), (0, 2, 5, 7, 13)]


def verify():
    lines = template()
    assert len(lines) == len(set(lines)) == 20
    assert all(len(set(line)) == len(line) == 5 for line in lines)
    assert set().union(*lines) == set(range(14))
    assert sum(13 in line for line in lines) == 2
    assert len({t for line in lines for t in combinations(line, 3)}) == 200
    assert max(len(set(a) & set(b)) for a, b in combinations(lines, 2)) == 2
    for n, count in [(13, 18), (14, 20), (50, 20)]:
        states = set()
        for line in lines[:count]:
            states.add(line)
            for quartet in combinations(line, 4):
                for x in range(n):
                    if x not in line:
                        states.add(tuple(sorted((*quartet, x))))
        assert len(states) == count*(1+5*(n-5))
        print(f"{count} lines on {n} labels cover {len(states)}/{comb(n, 5)}")


if __name__ == "__main__":
    verify()
