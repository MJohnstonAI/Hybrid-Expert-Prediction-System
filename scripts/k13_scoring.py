"""Freeze and score 13-number baskets using anywhere-inclusion probabilities."""
from math import fsum, isclose, isfinite


RANDOM_EXPECTED_HITS = 13 * 5 / 50


def _expected_hits(basket, marginals):
    if (len(basket) != 13 or any(type(n) is not int or not 1 <= n <= 50 for n in basket)
            or len(set(basket)) != 13):
        raise ValueError("K13 requires 13 distinct integer coordinates in 1..50")
    if len(marginals) != 50 or any(
        type(p) not in (float, int) or not isfinite(p) or not 0 <= p <= 1 for p in marginals
    ):
        raise ValueError("K13 requires 50 finite anywhere-inclusion probabilities in [0, 1]")
    if not isclose(fsum(marginals), 5, rel_tol=0, abs_tol=1e-9):
        raise ValueError("K13 anywhere-inclusion probabilities must sum to five")
    return fsum(marginals[n - 1] for n in basket)


def freeze_k13(basket, marginal_inclusion):
    """Keep the exact selected coordinates, including any tie or routing decisions."""
    basket = list(basket)
    marginals = list(marginal_inclusion)
    return dict(basket=basket, marginal_inclusion=marginals, expected_hits=_expected_hits(basket, marginals))


def score_k13_fields(fields, winning_numbers):
    """Score all fields against the same draw and the game's own frozen recent5."""
    if not isinstance(fields, dict) or "recent5" not in fields:
        raise ValueError("K13 scoring requires the frozen recent5 field")
    winners = set(winning_numbers)
    if len(winning_numbers) != 5 or len(winners) != 5 or any(type(n) is not int or not 1 <= n <= 50 for n in winners):
        raise ValueError("K13 scoring requires five distinct winning Main numbers in 1..50")
    scores = {}
    for name, field in fields.items():
        if not isinstance(field, dict) or not all(isinstance(field.get(k), (list, tuple))
                                                 for k in ("basket", "marginal_inclusion")):
            raise ValueError(f"{name}: K13 field requires a basket and marginal_inclusion")
        expected = _expected_hits(field["basket"], field["marginal_inclusion"])
        if "expected_hits" in field:
            stored = field["expected_hits"]
            if type(stored) not in (float, int) or not isclose(stored, expected, abs_tol=1e-12, rel_tol=0):
                raise ValueError(f"{name}: frozen expected_hits disagrees with basket marginals")
        hits = len(winners.intersection(field["basket"]))
        scores[name] = dict(
            actual_hits=hits, expected_hits=expected, actual_minus_expected=hits - expected,
            random_expected_hits=RANDOM_EXPECTED_HITS, actual_minus_random=hits - RANDOM_EXPECTED_HITS,
            expected_minus_random=expected - RANDOM_EXPECTED_HITS,
        )
    recent = scores["recent5"]
    for score in scores.values():
        score.update(recent5_expected_hits=recent["expected_hits"], recent5_actual_hits=recent["actual_hits"],
                     actual_minus_recent5=score["actual_hits"] - recent["actual_hits"],
                     expected_minus_recent5=score["expected_hits"] - recent["expected_hits"])
    return scores
