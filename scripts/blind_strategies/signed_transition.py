"""VVD/HLR as one model: per sorted slot, the smoothed empirical distribution of the signed move
x_j - previous_j (sign = HLR, size = VVD), placed on the previous draw's slots; slot probabilities are
summed into an anywhere-coordinate score (never multiplied across slots or with terminal digits)."""
import math

NAME = "signed_slot_transition"
BANDWIDTH = 3.0


def predict(history, K):
    score = [0.0] * 51
    if len(history) < 3:
        score = [0.1] * 51
    else:
        last = history[-1]
        for j in range(5):
            moves = [history[t][j] - history[t - 1][j] for t in range(1, len(history))]
            q = [0.0] * 51
            for x in range(1, 51):
                d = x - last[j]
                q[x] = sum(math.exp(-((d - m) ** 2) / (2 * BANDWIDTH ** 2)) for m in moves)
            tot = sum(q[1:])
            for x in range(1, 51):
                score[x] += q[x] / tot
    basket = sorted(range(1, 51), key=lambda v: (-score[v], v))[:K]
    theta = [math.log((0.5 * score[v] + 0.05) / 0.1) for v in range(1, 51)]
    return {"basket": basket, "theta": theta}
