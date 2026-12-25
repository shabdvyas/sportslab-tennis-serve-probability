"""Exact tennis win probabilities from point-win rates."""
from functools import lru_cache

def game_prob(p):
    """Probability server wins a game winning each point with prob p."""
    q = 1 - p
    deuce = p * p / (p * p + q * q)  # win from deuce
    total = 0.0
    # win 4-0, 4-1, 4-2
    from math import comb
    for lost in range(3):
        total += comb(3 + lost, lost) * p ** 4 * q ** lost
    total += comb(6, 3) * p ** 3 * q ** 3 * deuce  # reach deuce, then win
    return total

def tiebreak_prob(p_serve_a, p_serve_b):
    """Approx: A serves half the points; DP to 7, win by 2 (capped)."""
    @lru_cache(maxsize=None)
    def dp(a, b):
        if a >= 7 and a - b >= 2: return 1.0
        if b >= 7 and b - a >= 2: return 0.0
        if a >= 12 and b >= 12: return 0.5
        point = a + b
        # serve order: A, then pairs BB, AA, BB...
        server_a = (point == 0) or ((point - 1) // 2) % 2 == 1
        p = p_serve_a if server_a else 1 - p_serve_b
        return p * dp(a + 1, b) + (1 - p) * dp(a, b + 1)
    return dp(0, 0)

def set_prob(pa, pb):
    """A serves first game; pa/pb = point win % on own serve."""
    ga, gb = game_prob(pa), 1 - game_prob(pb)  # A win prob on A/B serve games
    @lru_cache(maxsize=None)
    def dp(a, b):
        if a >= 6 and a - b >= 2: return 1.0
        if b >= 6 and b - a >= 2: return 0.0
        if a == 6 and b == 6: return tiebreak_prob(pa, pb)
        p = ga if (a + b) % 2 == 0 else gb
        return p * dp(a + 1, b) + (1 - p) * dp(a, b + 1)
    return dp(0, 0)

def match_prob(pa, pb):
    s = set_prob(pa, pb)
    return s * s * (3 - 2 * s)  # best of three

if __name__ == "__main__":
    for pa, pb in [(0.62, 0.62), (0.65, 0.60), (0.70, 0.58), (0.55, 0.65)]:
        print(f"A serve pts {pa:.0%} vs B {pb:.0%}: "
              f"hold A {game_prob(pa):.1%}, set A {set_prob(pa,pb):.1%}, "
              f"match A {match_prob(pa,pb):.1%}")
