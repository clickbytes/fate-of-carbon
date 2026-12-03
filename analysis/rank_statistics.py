"""Rank correlation, and how often chance alone gives one as extreme. One copy, used by every calculation here.

- `ranks`, `pearson`, `spearman`: the rank correlation of two lists, ties sharing the mean of their ranks.
- `arrangements`, `exact_share`: every distinct way of giving the values to the doses is enumerated, and the
  share whose correlation is at least as far from zero as the observed one is returned. Exact; no random numbers.

Sums of measured values are taken with `math.fsum`, which rounds once and gives the same digits on every
version of Python; the plain `sum` changed its rounding in version 3.12.

Standard library only.
"""

from math import fsum


def ranks(values):
    """Ranks from 1, ties sharing the mean of the ranks they span."""
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return out


def pearson(a, b):
    ma, mb = fsum(a) / len(a), fsum(b) / len(b)
    num = fsum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = (fsum((x - ma) ** 2 for x in a) * fsum((y - mb) ** 2 for y in b)) ** 0.5
    return num / den


def spearman(a, b):
    return pearson(ranks(a), ranks(b))


def arrangements(counts):
    """Every distinct order of a collection given as {item: how many}, each once."""
    total = sum(counts.values())
    items = sorted(counts)
    left = dict(counts)
    current = []

    def step():
        if len(current) == total:
            yield tuple(current)
            return
        for item in items:
            if left[item]:
                left[item] -= 1
                current.append(item)
                for done in step():
                    yield done
                current.pop()
                left[item] += 1

    return step()


def exact_share(dose, value):
    """(share, how many): the share of the distinct assignments of the values to the doses whose rank correlation
    is at least as far from zero as the one observed, and the number of assignments enumerated."""
    rd, rv = ranks(dose), ranks(value)
    md, mv = sum(rd) / len(rd), sum(rv) / len(rv)
    cv = [x - mv for x in rv]
    observed = abs(sum((d - md) * v for d, v in zip(rd, cv)))
    counts = {}
    for d in rd:
        counts[d] = counts.get(d, 0) + 1
    seen = hit = 0
    for order in arrangements(counts):
        seen += 1
        if abs(sum((d - md) * v for d, v in zip(order, cv))) >= observed - 1e-9:
            hit += 1
    return hit / seen, seen
