"""Collect national public holidays for every country python-holidays supports."""
import holidays, warnings
warnings.filterwarnings("ignore")

def country_names():
    import pycountry
    return {c.alpha_2: getattr(c, "common_name", c.name) for c in pycountry.countries}

def collect(years):
    out = {}  # code -> list of (iso date, name)
    codes = [c for c in holidays.list_supported_countries() if len(c) == 2]
    for code in codes:
        cls = holidays.country_holidays(code).__class__
        langs = getattr(cls, "supported_languages", ()) or ()
        lang = "en_US" if "en_US" in langs else ("en_GB" if "en_GB" in langs else None)
        try:
            h = holidays.country_holidays(code, years=years, language=lang) if lang else holidays.country_holidays(code, years=years)
        except Exception as e:
            print("skip", code, e); continue
        rows = []
        for d, name in sorted(h.items()):
            for n in name.split("; "):
                rows.append((d.isoformat(), n))
        out[code] = {"rows": rows, "english": bool(lang) or code in ENGLISH_DEFAULT}
    return out

ENGLISH_DEFAULT = set()
