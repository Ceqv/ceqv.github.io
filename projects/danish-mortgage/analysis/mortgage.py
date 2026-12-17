"""Reference implementation of a simplified Danish realkredit loan engine (all rates are ASSUMPTIONS, not quotes).

Conventions
-----------
* Monthly time step, `years*12` payments. Rates are annual decimals (0.04 = 4 %).
* `coupon` = the bond rate the borrower pays interest on; `bidrag` = admin margin (bidragssats) charged p.a. on the
  outstanding debt. Ydelse (monthly payment) = interest + bidrag + principal (afdrag).
* Annuity: constant ydelse inside a rate period; it is recomputed whenever the coupon is reset (refixing) or when the
  interest-only (afdragsfri) period ends.
* Fixed loan (fastforrentet): coupon constant for 30 y. Adjustable (F-kort = 1 y, F3, F5): the coupon is reset every
  `refix_years` to the short-rate path at that month + `term_slope * (refix_years - 1)` and the debt is refinanced at par.
* A fixed-rate loan can be bought back at the bond's market price. Market price = PV of the remaining bond cash
  flows (interest + principal, no bidrag) discounted at the current long rate, capped at par (callable bond).
  If rates rose, price < par and the borrower books a kursgevinst = debt - price.
* Long rate = max(0, fixed_coupon + passthrough * (short_rate - short_rate_0)).
"""
from __future__ import annotations
import numpy as np

MONTHS = 12


def annuity_payment(balance: float, monthly_rate: float, n: int) -> float:
    """Level payment that amortises `balance` over `n` months at `monthly_rate` (interest incl. bidrag)."""
    if n <= 0:
        return balance
    if abs(monthly_rate) < 1e-12:
        return balance / n
    return balance * monthly_rate / (1 - (1 + monthly_rate) ** -n)


def schedule(principal: float, coupon_path, bidrag: float, years: int = 30, io_years: int = 0, refix_years: int | None = None):
    """Amortise a loan. `coupon_path(m)` -> annual coupon for month m (only read at reset months).

    refix_years=None means the coupon is fixed for the entire term (read once at m=0).
    Returns dict of numpy arrays (length n): balance_start, interest, bidrag, principal, ydelse, coupon.
    """
    n = years * MONTHS
    io_m = io_years * MONTHS
    refix_m = None if refix_years is None else refix_years * MONTHS
    B = principal
    out = {k: np.zeros(n) for k in ("balance_start", "interest", "bidrag", "principal", "ydelse", "coupon")}
    c, pmt = None, None
    for m in range(n):
        reset = m == 0 or (refix_m is not None and m % refix_m == 0)
        if reset:
            c = max(0.0, float(coupon_path(m)))
        if reset or m == io_m:
            pmt = None  # force recompute
        i = B * c / MONTHS
        b = B * bidrag / MONTHS
        if m < io_m:
            p = 0.0
        else:
            if pmt is None:
                pmt = annuity_payment(B, (c + bidrag) / MONTHS, n - m)
            p = min(B, pmt - i - b)
        out["balance_start"][m], out["interest"][m], out["bidrag"][m] = B, i, b
        out["principal"][m], out["ydelse"][m], out["coupon"][m] = p, i + b + p, c
        B -= p
    out["balance_end"] = out["balance_start"] - out["principal"]
    return out


def vasicek_paths(r0, a, theta, sigma, n_months, n_paths, seed=0):
    """Exact-discretisation Vasicek short-rate paths; shape (n_paths, n_months+1)."""
    rng = np.random.default_rng(seed)
    dt = 1 / MONTHS
    ea = np.exp(-a * dt)
    sd = sigma * np.sqrt((1 - np.exp(-2 * a * dt)) / (2 * a))
    r = np.empty((n_paths, n_months + 1))
    r[:, 0] = r0
    for t in range(n_months):
        r[:, t + 1] = theta + (r[:, t] - theta) * ea + sd * rng.standard_normal(n_paths)
    return r


def scenario_path(kind: str, r0: float, slope_pp: float = 0.5, n_months: int = 360):
    """Deterministic short-rate path: flat | rising | falling. Moves slope_pp per year for 6 years, then flat; floored at 0."""
    t = np.arange(n_months + 1) / MONTHS
    move = np.minimum(t, 6.0) * slope_pp / 100
    sign = {"flat": 0, "rising": 1, "falling": -1}[kind]
    return np.maximum(0.0, r0 + sign * move)


def long_rate(short, fixed_coupon, r0, passthrough=0.5):
    return np.maximum(0.0, fixed_coupon + passthrough * (np.asarray(short) - r0))


def bond_price(sch: dict, m: int, y_long: float) -> float:
    """Market value at the start of month m of the fixed loan's remaining bond cash flows (interest + principal), capped at par."""
    cf = (sch["interest"] + sch["principal"])[m:]
    k = np.arange(1, len(cf) + 1)
    pv = float(np.sum(cf / (1 + y_long / MONTHS) ** k))
    return min(pv, float(sch["balance_start"][m]))


def kursgevinst(sch: dict, m: int, y_long: float) -> float:
    """Gain from buying back the fixed loan at market price instead of repaying the face debt."""
    return float(sch["balance_start"][m]) - bond_price(sch, m, y_long)


def total_cost(sch: dict) -> float:
    return float(sch["interest"].sum() + sch["bidrag"].sum())


def run_stochastic(P, rf, bf, r0, ba, refix, slope, io, a, theta, sigma, n_paths=5000, seed=1, years=30):
    """Monte Carlo: cost difference adjustable - fixed (DKK, nominal, undiscounted)."""
    fixed = schedule(P, lambda m: rf, bf, years, io)
    paths = vasicek_paths(r0, a, theta, sigma, years * MONTHS, n_paths, seed)
    base = total_cost(fixed)
    diffs = np.empty(n_paths)
    for p in range(n_paths):
        sr = paths[p]
        adj = schedule(P, lambda m: sr[m] + slope * (refix - 1), ba, years, io, refix)
        diffs[p] = total_cost(adj) - base
    return diffs, paths
