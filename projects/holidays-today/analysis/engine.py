"""Turn a holiday's date rule into concrete Gregorian dates for a given year.

Rules are short strings so the catalogue stays readable:
  fixed:12-25          same date every year
  nth:11:3:4           4th Thursday (Mon=0) of November; N=-1 means the last one
  onafter:6-20:5       first Saturday on or after 20 June
  easter:-2 / orthodox:0   days relative to Western / Orthodox Easter Sunday
  hebrew:7-10          Hebrew month-day (pyluach numbering, Nisan=1 ... Adar=12, Adar II=13);
                       'adar' months resolve to Adar II in leap years
  islamic:10-1         Hijri month-day (Umm al-Qura tables via hijridate)
  chinese:8-15         Chinese lunar month-day (lunardate)
  hindu:diwali         date tables from python-holidays (Indian civil practice)
  tibetan:losar, mongolian:tsagaan_sar, buddhist:vesak, persian:nowruz
  season:3|6|9|12      equinox / solstice (UTC date), Meeus' algorithm
  fn:<name>            a custom function below
"""
from datetime import date, timedelta
import math
from dateutil.easter import easter, EASTER_ORTHODOX, EASTER_WESTERN
from pyluach import dates as hdates, hebrewcal
from lunardate import LunarDate
from hijridate import Gregorian, Hijri
from holidays.calendars import (_HinduLunisolar, _TibetanLunisolar, _MongolianLunisolar,
                                _BuddhistLunisolar, _Persian, _ChineseLunisolar, _ThaiLunisolar)
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

HINDU, TIBET, MONGOL, BUDDH, PERSIAN, CHINA, THAI = (_HinduLunisolar(), _TibetanLunisolar(), _MongolianLunisolar(),
                                              _BuddhistLunisolar(), _Persian(), _ChineseLunisolar(), _ThaiLunisolar())

def _first(x):
    if x is None: return None
    if isinstance(x, tuple): x = x[0]
    return x

def nth_weekday(y, m, wd, n):
    if n > 0:
        d = date(y, m, 1)
        d += timedelta((wd - d.weekday()) % 7)
        d += timedelta(7 * (n - 1))
        return d if d.month == m else None
    nxt = date(y + (m == 12), m % 12 + 1, 1)
    d = nxt - timedelta(1)
    return d - timedelta((d.weekday() - wd) % 7)

def on_after(d, wd):
    return d + timedelta((wd - d.weekday()) % 7)

def season(y, which):
    """Meeus, Astronomical Algorithms ch. 27: equinox/solstice instant -> UTC date."""
    Y = (y - 2000) / 1000
    jde0 = {3: 2451623.80984 + 365242.37404*Y + 0.05169*Y**2 - 0.00411*Y**3 - 0.00057*Y**4,
            6: 2451716.56767 + 365241.62603*Y + 0.00325*Y**2 + 0.00888*Y**3 - 0.00030*Y**4,
            9: 2451810.21715 + 365242.01767*Y - 0.11575*Y**2 + 0.00337*Y**3 + 0.00078*Y**4,
            12: 2451900.05952 + 365242.74049*Y - 0.06223*Y**2 - 0.00823*Y**3 + 0.00032*Y**4}[which]
    T = (jde0 - 2451545.0) / 36525
    W = math.radians(35999.373 * T - 2.47)
    dl = 1 + 0.0334 * math.cos(W) + 0.0007 * math.cos(2 * W)
    A = [485,203,199,182,156,136,77,74,70,58,52,50,45,44,29,18,17,16,14,12,12,12,9,8]
    B = [324.96,337.23,342.08,27.85,73.14,171.52,222.54,296.72,243.58,119.81,297.17,21.02,
         247.54,325.15,60.93,155.12,288.79,198.04,199.76,95.39,287.11,320.81,227.73,15.45]
    C = [1934.136,32964.467,20.186,445267.112,45036.886,22518.443,65928.934,3034.906,9037.513,
         33718.147,150.678,2281.226,29929.562,31555.956,4443.417,67555.328,4562.452,62894.029,
         31436.921,14577.848,31931.756,34777.259,1222.114,16859.074]
    S = sum(a * math.cos(math.radians(b + c * T)) for a, b, c in zip(A, B, C))
    jde = jde0 + 0.00001 * S / dl - 69 / 86400  # TT -> UT (approx ΔT)
    return date(2000, 1, 1) + timedelta(days=math.floor(jde - 2451544.5))

def hebrew(y, m, d):
    out = []
    for hy in (y + 3760, y + 3761):
        mm = m
        if m == 12 and hebrewcal.Year(hy).leap: mm = 13
        try:
            g = hdates.HebrewDate(hy, mm, d).to_pydate()
        except ValueError:
            continue
        if g.year == y: out.append(g)
    return out

def islamic(y, m, d):
    out = []
    h0 = Gregorian(y, 1, 1).to_hijri().year
    for hy in (h0, h0 + 1):
        try:
            g = Hijri(hy, m, d).to_gregorian()
        except Exception:
            continue
        g = date(g.year, g.month, g.day)
        if g.year == y: out.append(g)
    return out

def chinese(y, m, d):
    out = []
    for ly in (y - 1, y):
        try:
            g = LunarDate(ly, m, d).toSolarDate()
        except Exception:
            continue
        if g.year == y: out.append(g)
    return out

def chinese_last_day(y):  # Chinese New Year's Eve
    return [d - timedelta(1) for d in chinese(y + 1, 1, 1) if (d - timedelta(1)).year == y] + \
           [d - timedelta(1) for d in chinese(y, 1, 1) if (d - timedelta(1)).year == y]

def advent1(y):
    xmas = date(y, 12, 25)
    return xmas - timedelta(days=(xmas.weekday() + 1) % 7 or 7) - timedelta(21)

def thanksgiving_us(y): return nth_weekday(y, 11, 3, 4)

def _last_wed_eve(n):
    return n - timedelta(((n.weekday() - 2) % 7) or 7) - timedelta(1)

FN = {
    "advent1": lambda y: [advent1(y)],
    "advent2": lambda y: [advent1(y) + timedelta(7)],
    "advent3": lambda y: [advent1(y) + timedelta(14)],
    "advent4": lambda y: [advent1(y) + timedelta(21)],
    "black_friday": lambda y: [thanksgiving_us(y) + timedelta(1)],
    "cyber_monday": lambda y: [thanksgiving_us(y) + timedelta(4)],
    "giving_tuesday": lambda y: [thanksgiving_us(y) + timedelta(5)],
    "midsummer_eve_se": lambda y: [on_after(date(y, 6, 19), 4)],
    "uk_mothers_day": lambda y: [easter(y) - timedelta(21)],
    "buss_bettag": lambda y: [on_after(date(y, 11, 16), 2)],
    "melbourne_cup": lambda y: [nth_weekday(y, 11, 1, 1)],
    "election_day_us": lambda y: [on_after(date(y, 11, 2), 1)] if y % 2 == 0 else [],
    "programmers_day": lambda y: [date(y, 1, 1) + timedelta(255)],
    "sysadmin_day": lambda y: [nth_weekday(y, 7, 4, -1)],
    "chinese_nye": chinese_last_day,
    "korean_seollal": lambda y: [_first(CHINA.lunar_new_year_date(y))],
    "qingming": lambda y: [_first(CHINA.qingming_date(y))],
    "dongzhi": lambda y: [_first(CHINA.winter_solstice_date(y))],
    "groundhog": lambda y: [date(y, 2, 2)],
    "carnival_rio": lambda y: [easter(y) - timedelta(48)],
    "world_cup_never": lambda y: [],
    "thai_songkran": lambda y: [date(y, 4, 13)],
    "father_day_dk": lambda y: [date(y, 6, 5)],
    "sankt_hans": lambda y: [date(y, 6, 23)],
    "fastelavn": lambda y: [easter(y) - timedelta(49)],
    "kinderdag_nl": lambda y: [date(y, 4, 27) if date(y, 4, 27).weekday() != 6 else date(y, 4, 26)],
    "eurovision_never": lambda y: [],
    "super_bowl": lambda y: [nth_weekday(y, 2, 6, 2)],
    "hari_raya_haji": lambda y: islamic(y, 12, 10),
    "teachers_day_us": lambda y: [nth_weekday(y, 5, 1, 1) + timedelta(1)],
    "ostara": lambda y: [season(y, 3)],
    "yalda": lambda y: [_first(PERSIAN.new_year_date(y)) + timedelta(275)],
    "sizdah": lambda y: [_first(PERSIAN.new_year_date(y)) + timedelta(12)],
    "chaharshanbe": lambda y: [_last_wed_eve(_first(PERSIAN.new_year_date(y)))],
    "chuseok": lambda y: [d - timedelta(1) for d in chinese(y, 8, 15)],
    "friday13": lambda y: [date(y, m, 13) for m in range(1, 13) if date(y, m, 13).weekday() == 4],
    "oktoberfest": lambda y: [nth_weekday(y, 10, 6, 1) - timedelta(15)],
    "la_tomatina": lambda y: [nth_weekday(y, 8, 2, -1)],
    "up_helly_aa": lambda y: [nth_weekday(y, 1, 1, -1)],
    "j_dag": lambda y: [nth_weekday(y, 11, 4, 1)],
    "donut_day": lambda y: [nth_weekday(y, 6, 4, 1)],
    "ada_lovelace": lambda y: [nth_weekday(y, 10, 1, 2)],
    "brigid_ie": lambda y: [nth_weekday(y, 2, 0, 1)],
    "rare_disease": lambda y: [date(y, 3, 1) - timedelta(1)],
    "alla_helgons": lambda y: [on_after(date(y, 10, 31), 5)],
}

def resolve(rule, y):
    kind, _, arg = rule.partition(":")
    if kind == "fixed":
        m, d = map(int, arg.split("-"))
        try: return [date(y, m, d)]
        except ValueError: return []  # 29 Feb
    if kind == "nth":
        m, wd, n = map(int, arg.split(":"))
        d = nth_weekday(y, m, wd, n); return [d] if d else []
    if kind == "onafter":
        md, wd = arg.split(":"); m, d = map(int, md.split("-"))
        return [on_after(date(y, m, d), int(wd))]
    if kind == "easter": return [easter(y, EASTER_WESTERN) + timedelta(int(arg))]
    if kind == "orthodox": return [easter(y, EASTER_ORTHODOX) + timedelta(int(arg))]
    if kind == "hebrew": return hebrew(y, *map(int, arg.split("-")))
    if kind == "islamic": return islamic(y, *map(int, arg.split("-")))
    if kind == "chinese": return chinese(y, *map(int, arg.split("-")))
    if kind == "season": return [season(y, int(arg))]
    if kind == "hindu":
        d = _first(getattr(HINDU, f"{arg}_date")(y)); return [d] if d else []
    if kind == "tibetan":
        d = _first(getattr(TIBET, f"{arg}_date")(y)); return [d] if d else []
    if kind == "mongolian":
        d = _first(getattr(MONGOL, f"{arg}_date")(y)); return [d] if d else []
    if kind == "buddhist":
        d = _first(getattr(BUDDH, f"{arg}_date")(y)); return [d] if d else []
    if kind == "thai":
        d = _first(getattr(THAI, f"{arg}_date")(y)); return [d] if d else []
    if kind == "persian":
        d = _first(PERSIAN.new_year_date(y)); return [d] if d else []
    if kind == "fn": return [d for d in FN[arg](y) if d]
    raise ValueError(rule)
