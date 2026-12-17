import numpy as np, pytest
import mortgage as M


def test_annuity_known_value():
    # 1,000,000 at 5 % p.a. over 30 y: textbook payment 5,368.22
    assert M.annuity_payment(1e6, 0.05 / 12, 360) == pytest.approx(5368.22, abs=0.01)


def test_zero_rate():
    assert M.annuity_payment(1200, 0, 12) == pytest.approx(100)


def test_fixed_amortises_to_zero_and_constant_ydelse():
    s = M.schedule(2e6, lambda m: 0.04, 0.005, 30)
    assert s["balance_end"][-1] == pytest.approx(0, abs=1e-6)
    assert np.allclose(s["ydelse"], s["ydelse"][0])
    assert s["ydelse"][0] == pytest.approx(M.annuity_payment(2e6, 0.045 / 12, 360))


def test_interest_only_phase():
    s = M.schedule(2e6, lambda m: 0.04, 0.005, 30, io_years=10)
    assert np.all(s["principal"][:120] == 0)
    assert s["balance_start"][119] == pytest.approx(2e6)
    assert s["balance_end"][-1] == pytest.approx(0, abs=1e-6)
    assert s["ydelse"][120] > s["ydelse"][0]  # payment jumps when amortisation starts


def test_io_costs_more_interest():
    a = M.total_cost(M.schedule(2e6, lambda m: 0.04, 0.005, 30))
    b = M.total_cost(M.schedule(2e6, lambda m: 0.04, 0.005, 30, 10))
    assert b > a


def test_flat_adjustable_equals_fixed():
    f = M.schedule(2e6, lambda m: 0.03, 0.005, 30)
    a = M.schedule(2e6, lambda m: 0.03, 0.005, 30, refix_years=1)
    assert M.total_cost(f) == pytest.approx(M.total_cost(a), rel=1e-9)


def test_adjustable_resets_annually():
    path = np.linspace(0.02, 0.05, 361)
    s = M.schedule(1e6, lambda m: path[m], 0.005, 30, refix_years=1)
    assert s["coupon"][0] == s["coupon"][11] != s["coupon"][12]
    assert s["balance_end"][-1] == pytest.approx(0, abs=1e-6)


def test_bond_price_par_at_coupon_and_discount_when_rates_rise():
    s = M.schedule(2e6, lambda m: 0.04, 0.005, 30)
    assert M.bond_price(s, 0, 0.04) == pytest.approx(2e6, rel=1e-3)   # monthly-compounded PV at coupon ~ par
    assert M.kursgevinst(s, 120, 0.06) > 0
    assert M.kursgevinst(s, 120, 0.02) == pytest.approx(0, abs=1e-9)  # capped at par: no loss to the borrower


def test_vasicek_moments():
    r = M.vasicek_paths(0.02, 0.5, 0.04, 0.01, 360, 20000, seed=3)
    # long-run mean and stationary sd sigma/sqrt(2a)
    assert r[:, -1].mean() == pytest.approx(0.04, abs=2e-4)
    assert r[:, -1].std() == pytest.approx(0.01 / np.sqrt(1.0), rel=0.03)
    assert r[:, 12].mean() == pytest.approx(0.04 + (0.02 - 0.04) * np.exp(-0.5), abs=3e-4)


def test_scenarios():
    assert np.allclose(M.scenario_path("flat", 0.025), 0.025)
    assert M.scenario_path("rising", 0.025)[-1] == pytest.approx(0.055)
    assert M.scenario_path("falling", 0.025)[-1] == 0.0
