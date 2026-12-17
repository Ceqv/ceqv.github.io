"""Export the default scenario of the mortgage reference model and the real-history backtest. Run: python3 analysis/build.py (tests: pytest analysis)."""
import json
from pathlib import Path
import numpy as np
import mortgage as M
import history

OUT = Path(__file__).parent.parent / "data"; OUT.mkdir(exist_ok=True)
D = dict(P=2_000_000, rf=0.04, bf=0.005, r0=0.025, ba=0.005, refix=1, slope=0.0015, io=0,
         a=0.25, theta=0.035, sigma=0.012, beta=0.5, slope_pp=0.5)


def main():
    fixed = M.schedule(D["P"], lambda m: D["rf"], D["bf"], 30, D["io"])
    res = dict(params=D, fixed=dict(ydelse_y1=fixed["ydelse"][0], total_cost=M.total_cost(fixed),
                                    debt_y10=fixed["balance_start"][120]), scenarios={})
    for kind in ("flat", "rising", "falling"):
        sr = M.scenario_path(kind, D["r0"], D["slope_pp"])
        adj = M.schedule(D["P"], lambda m: sr[m] + D["slope"] * (D["refix"] - 1), D["ba"], 30, D["io"], D["refix"])
        L = M.long_rate(sr, D["rf"], D["r0"], D["beta"])
        res["scenarios"][kind] = dict(
            ydelse_y1=adj["ydelse"][0], total_cost=M.total_cost(adj), debt_y10=adj["balance_start"][120],
            kursgevinst_y10=M.kursgevinst(fixed, 120, L[120]),
            adj_ydelse_by_year=adj["ydelse"][::12].round(0).tolist(),
            adj_coupon_by_year=(adj["coupon"][::12] * 100).round(3).tolist())
    res["fixed"]["ydelse_by_year"] = fixed["ydelse"][::12].round(0).tolist()
    diffs, _ = M.run_stochastic(D["P"], D["rf"], D["bf"], D["r0"], D["ba"], D["refix"], D["slope"], D["io"],
                                D["a"], D["theta"], D["sigma"], n_paths=3000, seed=1)
    res["stochastic_python"] = dict(n=3000, p_adj_beats_fixed=float((diffs < 0).mean()),
                                    diff_quantiles={q: float(np.quantile(diffs, q / 100)) for q in (5, 25, 50, 75, 95)})
    json.dump(res, open(OUT / "default_scenario.json", "w"), indent=1)
    history.build(OUT)  # real StatBank backtest + Vasicek calibration (needs network on first run, then .cache/)
    print(json.dumps({k: v for k, v in res.items() if k != "scenarios"}, indent=1))
    for k, v in res["scenarios"].items():
        print(k, round(v["ydelse_y1"]), round(v["total_cost"]), round(v["debt_y10"]), round(v["kursgevinst_y10"]))


if __name__ == "__main__":
    main()
