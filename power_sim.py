"""Plan check with made-up accuracy only. No AI replies and no market outcomes are used.
Each month, all 12 markets share a common push on the named-minus-hidden gap that carries over
from month to month (correlation 0.5). SHOCK is its size; 0.10 is the planning case, 0.15 a harsh one."""
import numpy as np
rng = np.random.default_rng(2029); N, M, K = 12, (167, 35), 3

def months(n, p_named, shock, reps):
    e = np.zeros((reps, n)); e[:, 0] = rng.normal(0, shock, reps)
    for t in range(1, n): e[:, t] = .5 * e[:, t - 1] + rng.normal(0, shock * .75 ** .5, reps)
    return (rng.binomial(N, np.clip(p_named + e, 0, 1)) - rng.binomial(N, .52, (reps, n))) / N

def boot(x, B):
    n = x.size; b = np.stack([x[i:i + K].mean() for i in range(n - K + 1)]); k = -(-n // K)
    return b[rng.integers(0, b.size, (B, k))].mean(1)

for shock in (.10, .15):
    for gain in (0, .08, .12, .15, .20):
        reps = 1500; a, b = months(M[0], .52 + gain, shock, reps), months(M[1], .52, shock, reps); hw, strong, pos = [], 0, 0
        for i in range(reps):
            ba = boot(a[i], 400); lo, hi = np.percentile(ba - boot(b[i], 400), [2.5, 97.5]); ok = lo > 0 and np.percentile(ba, 2.5) > 0; v = a[i].mean() - b[i].mean()
            hw.append((hi - lo) / 2); strong += v >= .15 and ok; pos += v >= .08 and ok
        print(f"shock {shock:.2f} true gap {gain:.2f}: half-width {np.mean(hw):.3f}, STRONG {strong/reps:.2f}, STRONG or PROMISING {pos/reps:.2f}")
