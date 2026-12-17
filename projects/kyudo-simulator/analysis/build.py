"""Kyudo hit-probability maths. Run: python3 analysis/build.py -> data/rice_grid.json, data/estimator_demo.json

Model: a shot lands at (bx, by) + sigma * N(0, I2) (cm), target radius R = 18 cm (kasumi-mato, 36 cm diameter, 28 m).
Hit probability = P(|X| < R) where |X| is Rice(nu=|bias|, sigma): scipy.stats.rice(b=nu/sigma, scale=sigma).cdf(R).
Everything here is a SIMULATION model; no real shooting data is used.
"""
import json
from pathlib import Path
import numpy as np
from scipy import stats

R = 18.0
OUT = Path(__file__).parent.parent / "data"; OUT.mkdir(exist_ok=True)


def hit_prob(bias, sigma, radius=R):
    """Analytic hit probability for total bias magnitude `bias` (cm) and per-axis spread `sigma` (cm)."""
    bias, sigma = np.asarray(bias, float), np.asarray(sigma, float)
    return stats.rice.cdf(radius, b=bias / sigma, scale=sigma)


def simulate(n, bx, by, sigma, rng):
    return np.column_stack([bx, by]) + sigma * rng.standard_normal((n, 2))


def mle(xy, alpha=0.05):
    """MLE of bias vector and sigma for 2-D isotropic Gaussian shots, with exact-ish CIs.

    mu_hat = sample mean; sigma_mle^2 = SSE / (2n) (biased); we report the unbiased SSE/(2(n-1)) as sigma_hat.
    SSE / sigma^2 ~ chi2 with 2(n-1) dof -> CI for sigma. Bias CI per axis: t interval with sigma_hat / sqrt(n).
    """
    n = len(xy)
    mu = xy.mean(0)
    sse = ((xy - mu) ** 2).sum()
    dof = 2 * (n - 1)
    s_hat = np.sqrt(sse / dof)
    s_ci = (np.sqrt(sse / stats.chi2.ppf(1 - alpha / 2, dof)), np.sqrt(sse / stats.chi2.ppf(alpha / 2, dof)))
    t = stats.t.ppf(1 - alpha / 2, dof)
    se = s_hat / np.sqrt(n)
    return dict(mu=mu, sigma_mle=np.sqrt(sse / (2 * n)), sigma=s_hat, sigma_ci=s_ci, mu_ci=[(m - t * se, m + t * se) for m in mu])


def hit_ci(xy, B=4000, alpha=0.05, seed=0):
    """Parametric-bootstrap CI for the hit probability from the fitted model."""
    rng = np.random.default_rng(seed)
    n = len(xy); f = mle(xy)
    p = []
    for _ in range(B):
        sim = simulate(n, f["mu"][0], f["mu"][1], f["sigma"], rng)
        g = mle(sim)
        p.append(float(hit_prob(np.hypot(*g["mu"]), g["sigma"])))
    return float(hit_prob(np.hypot(*f["mu"]), f["sigma"])), tuple(np.quantile(p, [alpha / 2, 1 - alpha / 2]))


def main():
    rng = np.random.default_rng(2024)
    # --- check analytic vs Monte Carlo
    for b, s in [(0, 8), (5, 8), (12, 6), (3, 14)]:
        xy = simulate(400_000, b, 0, s, rng)
        mc = (np.hypot(xy[:, 0], xy[:, 1]) < R).mean()
        assert abs(mc - hit_prob(b, s)) < 0.003, (b, s, mc, hit_prob(b, s))
    # --- heatmap grid (rows = |bias|, cols = sigma)
    bias = np.arange(0, 25.1, 1.0); sigma = np.arange(2, 25.1, 1.0)
    grid = hit_prob(bias[:, None], sigma[None, :])
    json.dump(dict(radius=R, bias=bias.tolist(), sigma=sigma.tolist(), hit=np.round(grid, 4).tolist()), open(OUT / "rice_grid.json", "w"))
    # --- estimator demo
    true = dict(bx=4.0, by=-3.0, sigma=7.0, n=40)
    xy = simulate(true["n"], true["bx"], true["by"], true["sigma"], rng)
    f = mle(xy); p, pci = hit_ci(xy)
    # --- CI coverage check
    cov = dict(sigma=0, bx=0, by=0); reps = 3000
    for _ in range(reps):
        g = mle(simulate(true["n"], true["bx"], true["by"], true["sigma"], rng))
        cov["sigma"] += g["sigma_ci"][0] <= true["sigma"] <= g["sigma_ci"][1]
        cov["bx"] += g["mu_ci"][0][0] <= true["bx"] <= g["mu_ci"][0][1]
        cov["by"] += g["mu_ci"][1][0] <= true["by"] <= g["mu_ci"][1][1]
    demo = dict(true=true, true_hit=float(hit_prob(np.hypot(true["bx"], true["by"]), true["sigma"])),
                shots=np.round(xy, 2).tolist(), est=dict(bx=f["mu"][0], by=f["mu"][1], sigma=f["sigma"], sigma_mle=f["sigma_mle"],
                bx_ci=f["mu_ci"][0], by_ci=f["mu_ci"][1], sigma_ci=f["sigma_ci"], hit=p, hit_ci=pci),
                coverage={k: v / reps for k, v in cov.items()}, coverage_reps=reps)
    json.dump(demo, open(OUT / "estimator_demo.json", "w"), default=float)
    print(json.dumps({k: v for k, v in demo.items() if k != "shots"}, indent=1, default=float))
    print("hit(5,8) =", hit_prob(5, 8), " hit(0,8) =", hit_prob(0, 8))
    # which matters more at current-like setting: halve bias vs halve sigma
    print("halve bias:", hit_prob(2.5, 8), " halve sigma:", hit_prob(5, 4))


if __name__ == "__main__":
    main()
