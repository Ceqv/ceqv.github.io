"""When will the last petrol car leave Danish roads?  Fleet-turnover model on REAL Statistics Denmark data.
Run: python3 analysis/build.py   ->  data/lpc.json

Sources (Statistics Denmark StatBank API, no key; all passenger cars):
  BIL51  new registrations by propellant, monthly 2011M01-...
  BIL52  stock by propellant, monthly 2011M01-...
  BIL10  stock on 1 January by propellant, 1993-...
  BIL21  stock on 1 January by AGE x propellant, 2011-...   (age structure + survival calibration)
Every download is cached in analysis/.cache/.

Model (annual cohort model, also implemented in index.html; this file is the reference implementation):
  * four fuel classes: Electric, Petrol, Diesel, Plug-in hybrid & other (as coded in the BIL10/BIL21 stock tables)
  * age 0..24 plus a 25+ bucket; each January a cohort of age a survives with probability s(a)
    (calibrated from observed cohort-to-cohort ratios 2011-2025; net of scrappage and exports, hazard forced non-decreasing)
  * new registrations N fill the fleet up to a target size (fleet growth slider); a share e is electric
  * only a fraction q of new non-electric registrations is still in the fleet on 1 January (re-exports, coding) - measured
  * young electric cohorts also gain used imports (cohort growth measured 2023-2025), switchable
"""
import io, json, pathlib, urllib.request
import numpy as np, pandas as pd
from scipy.optimize import curve_fit
from sklearn.isotonic import IsotonicRegression

ROOT = pathlib.Path(__file__).resolve().parent
CACHE = ROOT / ".cache"; CACHE.mkdir(exist_ok=True)
OUT = ROOT.parent / "data" / "lpc.json"; OUT.parent.mkdir(exist_ok=True)
API = "https://api.statbank.dk/v1/data"
CLASSES = ["EV", "Petrol", "Diesel", "Plug"]
Y0 = 2026   # first model year = the latest 1 January in BIL21


def get(table, query):
    f = CACHE / f"{table}.csv"
    if not f.exists():
        url = f"{API}/{table}/CSV?lang=en&{query}"
        f.write_bytes(urllib.request.urlopen(url, timeout=120).read())
    df = pd.read_csv(io.StringIO(f.read_bytes().decode("utf-8-sig")), sep=";")
    df["v"] = pd.to_numeric(df["INDHOLD"], errors="coerce")
    return df


# ---------------------------------------------------------------- load
b51 = get("BIL51", "EJER=1000&DRIV=*&Tid=*").drop_duplicates(["DRIV", "TID"])
b52 = get("BIL52", "EJER=1000&DRIV=*&Tid=*").drop_duplicates(["DRIV", "TID"])
b10 = get("BIL10", "DRIV=*&EGEN=0000&Tid=*").drop_duplicates(["DRIV", "TID"])
b21 = get("BIL21", "ALDER1=*&DRIV=*&Tid=*").drop_duplicates(["ALDER1", "DRIV", "TID"])
b21["age"] = b21.ALDER1.map(lambda s: 99 if s == "Age, total" else (25 if "over" in s else int(s.split()[0])))

reg_m = b51.pivot(index="TID", columns="DRIV", values="v").fillna(0)          # monthly registrations
stk_m = b52.pivot(index="TID", columns="DRIV", values="v").fillna(0)          # monthly stock
stk_y = b10.pivot(index="TID", columns="DRIV", values="v").fillna(0)          # 1 Jan stock
last_m = reg_m.index.max()

def age_table(drv):
    return b21[b21.DRIV == drv].pivot(index="age", columns="TID", values="v").fillna(0)
A = {k: age_table(v) for k, v in {"EV": "Electricity", "Petrol": "Petrol", "Diesel": "Diesel",
                                  "Plug": "Pluginhybrid", "Total": "Total propellant"}.items()}
A["Plug"] = A["Plug"] + (A["Total"] - A["EV"] - A["Petrol"] - A["Diesel"] - A["Plug"])   # + other fuels (about 100 cars)
STOCK = {c: A[c].loc[0:25, Y0].values.astype(float) for c in CLASSES}

# ---------------------------------------------------------------- registrations per year / class
reg_m["year"] = reg_m.index.str[:4].astype(int)
reg_y = reg_m.groupby("year").sum(numeric_only=True)
n_months_last = int(last_m[-2:])
cls_reg = pd.DataFrame({"EV": reg_y["Electricity"],
                        "Petrol": reg_y["Petrol"] + reg_y["Hybrid/petrol"],
                        "Diesel": reg_y["Diesel"] + reg_y["Hybrid/diesel"]})
cls_reg["Other"] = reg_y["Total propellant"] - cls_reg[["EV", "Petrol", "Diesel"]].sum(axis=1)

# ---------------------------------------------------------------- calibration of survival
def surv_fuel(tabs, last):
    """weighted cohort ratios a -> a+1 over transitions t -> t+1, t = 2011..last-1"""
    num = np.zeros(24); den = np.zeros(24)
    for d in tabs:
        for t in range(2011, last):
            for k in range(24):
                num[k] += d.loc[k + 1, t + 1]; den[k] += d.loc[k, t]
    return num / den

def smooth_survival(raw):
    """age-0 transition kept raw (it mixes in first-year effects); older ages: hazard forced non-decreasing"""
    h = -np.log(raw)
    ir = IsotonicRegression(increasing=True).fit(np.arange(1, 24), h[1:])
    hz = np.concatenate([[min(h[0], .05)], ir.predict(np.arange(1, 24))])
    return hz   # hazards for a = 0..23 (transition a -> a+1)

def tail_survival(tabs, hz, last):
    num = den = 0.0
    for d in tabs:
        for t in range(2011, last):
            num += d.loc[25, t + 1] - d.loc[24, t] * np.exp(-hz[23]); den += d.loc[25, t]
    return float(np.clip(num / den, .5, .995))

def calibrate(last=Y0):
    P = {}
    hz_p = smooth_survival(surv_fuel([A["Petrol"]], last)); hz_d = smooth_survival(surv_fuel([A["Diesel"]], last))
    P["haz"] = {"Petrol": hz_p, "Diesel": hz_d, "EV": hz_p, "Plug": hz_p}
    P["tail"] = {"Petrol": tail_survival([A["Petrol"]], hz_p, last), "Diesel": tail_survival([A["Diesel"]], hz_d, last)}
    P["tail"].update({"EV": P["tail"]["Petrol"], "Plug": P["tail"]["Petrol"]})
    # electric cohorts gain used imports: ratio observed / survival, ages 0..4 -> 1..5, last three transitions
    ev = A["EV"]
    P["evg"] = [float(sum(ev.loc[k + 1, t + 1] for t in range(last - 3, last)) / sum(ev.loc[k, t] for t in range(last - 3, last)) / np.exp(-hz_p[k])) for k in range(5)]
    # entry factors: share of the year's registrations present as age-0 stock on the next 1 January
    q_ev = np.mean([A["EV"].loc[0, t + 1] / cls_reg.loc[t, "EV"] for t in range(last - 2, last)])
    non = lambda t: A["Petrol"].loc[0, t] + A["Diesel"].loc[0, t] + A["Plug"].loc[0, t]
    q_non = np.mean([non(t + 1) / (cls_reg.loc[t, ["Petrol", "Diesel", "Other"]].sum() + 1e-9) for t in range(last - 2, last)])
    P["q_ev"], P["q_non"] = float(q_ev), float(q_non)
    mix = np.array([A[c].loc[0, last] for c in ("Petrol", "Diesel", "Plug")], float)
    P["mix"] = (mix / mix.sum()).tolist()
    return P

PAR = calibrate()

# ---------------------------------------------------------------- the model
def logistic(t, L, k, t0):
    return L / (1 + np.exp(-k * (t - t0)))

# logistic S-curve of the electric share of monthly registrations (plateau capped at 100 %)
_t = (np.arange(len(reg_m)) + .5) / 12
_sh = (reg_m["Electricity"] / reg_m["Total propellant"]).values
LOGI, _ = curve_fit(logistic, _t, _sh, p0=[.95, .8, 12], sigma=1 / np.sqrt(reg_m["Total propellant"].values), bounds=([.5, .1, 0], [1, 3, 20]))
_ytd = reg_m[reg_m.year == Y0]
E_YTD = float(_ytd["Electricity"].sum() / _ytd["Total propellant"].sum())

def life_median(hz, tail):
    s = np.exp(-np.cumsum(hz)); s = np.concatenate([[1], s])
    i = int(np.argmax(s < .5)); return i - 1 + (s[i - 1] - .5) / (s[i - 1] - s[i])

def simulate(par, cap=.98, speed=1., growth=.0136, imports=None, ban=None, years=range(Y0, 2101)):
    """annual step 1 Jan Y -> 1 Jan Y+1; returns stock totals per class (index 0 = 1 Jan Y0), registrations needed, age tables"""
    imp_u = par["imp"] if imports is None else imports
    speed = speed * par["speed0"]
    st = {c: v.copy() for c, v in STOCK.items()}
    hist = [{c: float(v.sum()) for c, v in st.items()}]; ages = [{c: v.copy() for c, v in st.items()}]; N_list = []
    T = sum(v.sum() for v in st.values())
    for y in years:
        ee = E_YTD if y == Y0 else min(cap, logistic(y - 2011 + .5, *LOGI))
        if ban is not None and y >= ban: ee = 1.0
        T *= 1 + growth
        new = {}
        for c, x in st.items():
            n = np.zeros(26)
            for a in range(24): n[a + 1] = x[a] * np.exp(-par["haz"][c][a] * speed)
            n[25] = x[24] * np.exp(-par["haz"][c][23] * speed) + x[25] * par["tail"][c] ** speed
            new[c] = n
        # used electric imports scale with new electric registrations, spread over ages 1-4: solve N from the fleet target
        per_reg = ee * (par["q_ev"] + imp_u) + (1 - ee) * par["q_non"]
        surv = sum(v[1:].sum() for v in new.values())
        N = max(0., (T - surv) / per_reg); N_list.append(N)
        new["EV"][0] = N * ee * par["q_ev"]
        for a in (1, 2, 3, 4): new["EV"][a] += N * ee * imp_u / 4
        for c, m in zip(("Petrol", "Diesel", "Plug"), par["mix"]): new[c][0] = N * (1 - ee) * par["q_non"] * m
        st = new
        hist.append({c: float(v.sum()) for c, v in st.items()}); ages.append({c: v.copy() for c, v in st.items()})
    return hist, N_list, ages

def nowcast(par, imp_u, speed):
    """1 Jan 2026 stock + the 11 observed months of 2026 -> predicted November 2026 stock per class"""
    r = reg_m[reg_m.year == Y0].sum(numeric_only=True)
    ev = r["Electricity"]; non = r["Total propellant"] - ev
    out = {}
    for c in CLASSES:
        x = STOCK[c]; n = np.zeros(26)
        for a in range(24): n[a + 1] = x[a] * np.exp(-par["haz"][c][a] * speed)
        n[25] = x[24] * np.exp(-par["haz"][c][23] * speed) + x[25] * par["tail"][c] ** speed
        ent = ev * par["q_ev"] if c == "EV" else non * par["q_non"] * par["mix"][("Petrol", "Diesel", "Plug").index(c)]
        if c == "EV": ent += ev * imp_u
        out[c] = x.sum() + 11 / 12 * (n[1:].sum() - x.sum()) + ent
    return out

def fit_nowcast(par):
    from scipy.optimize import brentq
    act = {"EV": float(stk_m.loc[last_m, "Electricity"]), "Petrol": float(stk_m.loc[last_m, "Petrol"]), "Diesel": float(stk_m.loc[last_m, "Diesel"])}
    sp = brentq(lambda m: nowcast(par, 0, m)["Petrol"] + nowcast(par, 0, m)["Diesel"] - act["Petrol"] - act["Diesel"], .6, 1.6)
    imp = brentq(lambda u: nowcast(par, u, sp)["EV"] - act["EV"], 0, 2)
    return float(sp), float(imp), act

PAR["speed0"], PAR["imp"], ACT = fit_nowcast(PAR)

def first_year(hist, f, start=Y0):
    for i, h in enumerate(hist):
        if f(h): return start + i
    return None

# ---------------------------------------------------------------- numbers from data
# current EV share of registrations: mean of last 3 months
last3 = reg_m.iloc[-3:]
e_now = float(last3["Electricity"].sum() / last3["Total propellant"].sum())
ytd = reg_m[reg_m.year == Y0]
e_ytd = float(ytd["Electricity"].sum() / ytd["Total propellant"].sum())
tot_y = {y: float(stk_y.loc[str(y), "Total propellant"] if str(y) in stk_y.index else stk_y.loc[y, "Total propellant"]) for y in range(2011, Y0 + 1)}
g_def = (tot_y[Y0] / tot_y[Y0 - 5]) ** (1 / 5) - 1
E_DEF = round(e_now * 100) / 100; G_DEF = round(g_def * 1000) / 1000


CAP_DEF, SPEED_DEF = .98, 1.0
HORIZON = 2100

def kpis(H, A):
    tot = lambda h: sum(h.values())
    f = lambda g: next((Y0 + i for i, (a, h) in enumerate(zip(A, H)) if g(a, h)), None)
    return {"ev50": f(lambda a, h: h["EV"] / tot(h) >= .5), "ev90": f(lambda a, h: h["EV"] / tot(h) >= .9),
            "pet100k": f(lambda a, h: a["Petrol"][:25].sum() < 1e5), "pet10k": f(lambda a, h: a["Petrol"][:25].sum() < 1e4)}

def backtest():
    """one-year-ahead petrol / diesel stock forecasts from a model calibrated only on earlier January snapshots"""
    rows = []
    for t0 in (2023, 2024, 2025):
        par = calibrate(t0)
        r = cls_reg.loc[t0]
        for c in ("Petrol", "Diesel"):
            x = A[c].loc[0:25, t0].values.astype(float); n = np.zeros(26)
            for a in range(24): n[a + 1] = x[a] * np.exp(-par["haz"][c][a])
            n[25] = x[24] * np.exp(-par["haz"][c][23]) + x[25] * par["tail"][c]
            ent = (r.Petrol + r.Diesel + r.Other) * par["q_non"] * par["mix"][("Petrol", "Diesel").index(c)]
            pred = n[1:].sum() + ent; act = A[c].loc[0:25, t0 + 1].sum()
            rows.append({"from": t0, "to": t0 + 1, "fuel": c, "pred": round(pred), "actual": int(act), "err": round(pred / act - 1, 4)})
    return rows

def build():
    H, N, AG = simulate(PAR, cap=CAP_DEF, speed=SPEED_DEF, growth=G_DEF)
    K = kpis(H, AG)
    # ---- monthly
    months = list(reg_m.index)
    tot = reg_m["Total propellant"]
    stk_tot = stk_m["Total propellant"].reindex(months)
    monthly = {
        "months": months,
        "reg_total": tot.astype(int).tolist(), "reg_ev": reg_m["Electricity"].astype(int).tolist(),
        "reg_petrol": (reg_m["Petrol"] + reg_m["Hybrid/petrol"]).astype(int).tolist(),
        "reg_diesel": (reg_m["Diesel"] + reg_m["Hybrid/diesel"]).astype(int).tolist(),
        "stock_total": stk_tot.astype(int).tolist(), "stock_ev": stk_m["Electricity"].reindex(months).astype(int).tolist(),
        "stock_petrol": stk_m["Petrol"].reindex(months).astype(int).tolist(),
    }
    # ---- annual 1 January stock (BIL10) and registrations
    def y10(col): return [int(stk_y.loc[y, col]) if y in stk_y.index else int(stk_y.loc[str(y), col]) for y in range(2011, Y0 + 1)]
    yrs = list(range(2011, Y0 + 1))
    ev_, pe_, di_, to_ = y10("Electricity"), y10("Petrol"), y10("Diesel"), y10("Total propellant")
    annual = {"years": yrs, "EV": ev_, "Petrol": pe_, "Diesel": di_, "Plug": [t - a - b - c for t, a, b, c in zip(to_, ev_, pe_, di_)]}
    ry = list(range(2011, Y0 + 1))
    regs_annual = {"years": ry, "EV": [int(cls_reg.loc[y, "EV"]) for y in ry], "Petrol": [int(cls_reg.loc[y, "Petrol"]) for y in ry],
                   "Diesel": [int(cls_reg.loc[y, "Diesel"]) for y in ry], "months_in_last_year": n_months_last}
    pet = pe_; exits = []
    for i, y in enumerate(range(2011, Y0)):
        exits.append(int(pet[i] + cls_reg.loc[y, "Petrol"] - pet[i + 1]))
    # ---- model
    par = {"haz": {c: np.round(PAR["haz"][c], 5).tolist() for c in CLASSES}, "tail": {c: round(PAR["tail"][c], 5) for c in CLASSES},
           "q_ev": round(PAR["q_ev"], 4), "q_non": round(PAR["q_non"], 4), "mix": [round(x, 4) for x in PAR["mix"]],
           "speed0": round(PAR["speed0"], 4), "imp": round(PAR["imp"], 4)}
    ref = {c: [round(h[c]) for h in H] for c in CLASSES}
    ref["petrol_u25"] = [round(a["Petrol"][:25].sum()) for a in AG]; ref["N"] = [round(n) for n in N]
    out = {
        "built": pd.Timestamp.today().strftime("%Y-%m-%d"), "last_month": last_m, "y0": Y0,
        "monthly": monthly, "annual": annual, "regs_annual": regs_annual, "petrol_exits": {"years": list(range(2011, Y0)), "exits": exits},
        "logistic": {"L": float(LOGI[0]), "k": float(LOGI[1]), "t0": float(LOGI[2]), "midpoint": 2011 + float(LOGI[2])},
        "e_ytd": E_YTD, "e_last3": e_now,
        "defaults": {"cap": CAP_DEF, "speed": SPEED_DEF, "growth": G_DEF, "imports": round(PAR["imp"], 2)},
        "params": par, "stock_age": {c: STOCK[c].astype(int).tolist() for c in CLASSES}, "ref": ref, "kpis": K,
        "median_life": {c: round(life_median(PAR["haz"][c] * PAR["speed0"], 0), 1) for c in ("Petrol", "Diesel")},
        "nowcast": {"predicted": {k: round(v) for k, v in nowcast(PAR, PAR["imp"], PAR["speed0"]).items()}, "actual": {k: round(v) for k, v in ACT.items()}},
        "backtest": backtest(),
    }
    OUT.write_text(json.dumps(out, separators=(",", ":")))
    print(f"wrote {OUT} ({OUT.stat().st_size/1e3:.0f} kB)")
    print("defaults", out["defaults"], "KPIs", K, "median life", out["median_life"], "logistic", out["logistic"])
    print("registrations needed first years", ref["N"][:6])
    for r in out["backtest"]: print(r)
    print("nowcast", out["nowcast"])
    for y in (2027, 2030, 2035, 2040, 2050): i = y - Y0; print(y, {c: round(ref[c][i] / 1e3) for c in CLASSES}, "petrol<25", round(ref["petrol_u25"][i] / 1e3))

if __name__ == "__main__":
    build()
