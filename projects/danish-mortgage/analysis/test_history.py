import numpy as np
import mortgage as M
from history import backtest_cost, fit_vasicek


def test_flat_rates_give_zero_difference():
    c, d = backtest_cost(np.full(100, 3.0), np.full(100, 3.0), 5, 36)
    assert abs(c) < 1e-6 and abs(d) < 1e-6


def test_cheaper_short_rate_means_negative_difference():
    c, _ = backtest_cost(np.full(100, 1.0), np.full(100, 4.0), 0, 24)
    assert c < 0


def test_vasicek_fit_recovers_parameters():
    r = M.vasicek_paths(0.03, 0.4, 0.03, 0.01, 12 * 400, 1, seed=3)[0]
    f = fit_vasicek(r, n_boot=20)
    assert abs(f["theta"] - 0.03) < 0.004 and abs(f["sigma"] - 0.01) < 0.001 and 0.25 < f["kappa"] < 0.6
