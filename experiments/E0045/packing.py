"""Template copied from E0044 packing.py at 4bca41d, absent from base main."""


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
