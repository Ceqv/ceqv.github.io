"""Build data/holidays.json: a hand-written catalogue of ~300 holidays with origin stories,
their dates for 2025-2032 from the calendar engine, and every national public holiday from
python-holidays, linked back to the catalogue where they are the same holiday."""
import json, re, pathlib, datetime as dt, collections
import pycountry
from engine import resolve
from public_holidays import collect
import catalog_christian, catalog_faiths, catalog_world, catalog_culture, catalog_national, catalog_intl, catalog_more_a, catalog_more_b, catalog_more_c  # noqa: F401
from catalog_base import CATALOG

YEARS = list(range(2025, 2033))
OUT = pathlib.Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)

# ---- 1. dates for every catalogue entry -----------------------------------------------
ids = set()
for h in CATALOG:
    assert h["id"] not in ids, h["id"]; ids.add(h["id"])
    occ = []
    for y in YEARS:
        for r in h["rule"]:
            occ += [d.isoformat() for d in resolve(r, y)]
    h["occ"] = sorted(set(occ))
    k0 = h["rule"][0].split(":")[0]
    h["cal"] = {"fixed": "fixed date", "nth": "weekday rule", "onafter": "weekday rule", "easter": "Easter", "orthodox": "Easter",
                "season": "the sun", "persian": "the sun"}.get(k0, "the moon")
    if k0 == "fn":
        h["cal"] = {"qingming": "the sun", "dongzhi": "the sun", "chuseok": "the moon", "chinese_nye": "the moon", "yalda": "the sun",
                    "sizdah": "the sun", "chaharshanbe": "the sun", "uk_mothers_day": "Easter", "fastelavn": "Easter",
                    "groundhog": "fixed date", "programmers_day": "fixed date", "friday13": "fixed date"}.get(h["rule"][0][3:], "weekday rule")
    assert h["occ"], f"no dates for {h['id']}"

# ---- 2. public holidays for ~250 countries and territories ---------------------------
pub = collect(YEARS)
names = {c.alpha_2: getattr(c, "common_name", c.name) for c in pycountry.countries}
names.update({"XK": "Kosovo", "TW": "Taiwan", "KR": "South Korea", "KP": "North Korea", "RU": "Russia",
              "IR": "Iran", "SY": "Syria", "VN": "Vietnam", "LA": "Laos", "BO": "Bolivia", "VE": "Venezuela",
              "TZ": "Tanzania", "MD": "Moldova", "CZ": "Czechia", "FM": "Micronesia", "PS": "Palestine",
              "CD": "DR Congo", "CG": "Congo", "BN": "Brunei", "CV": "Cape Verde", "SZ": "Eswatini"})
def flag(cc): return "".join(chr(0x1F1E6 + ord(c) - 65) for c in cc)
countries = {cc: [names.get(cc, cc), flag(cc)] for cc in pub}

# ---- 3. link public holidays to catalogue entries ------------------------------------
P = {  # id -> regex on the English holiday name (case-insensitive)
 "new-years-day": r"new year'?s day|^new year$|new year holiday", "christmas": r"christmas day|^christmas$|nativity|^christmas holiday",
 "orthodox-christmas": r"christmas|nativity", "christmas-eve": r"christmas eve", "boxing-day": r"boxing|st\.? stephen|second day of christmas|day after christmas|goodwill|26 december",
 "epiphany": r"epiphany|three kings|theophany|magi", "good-friday": r"good friday|holy friday|great friday", "easter": r"easter sunday|^easter$",
 "easter-monday": r"easter monday", "orthodox-easter": r"easter|pascha", "maundy-thursday": r"maundy|holy thursday", "ascension": r"ascension day|^ascension|ascension of (jesus|christ|the lord)",
 "pentecost": r"^pentecost$|pentecost sunday|whit ?sunday|whitsun", "whit-monday": r"whit ?monday|pentecost monday|monday of pentecost",
 "corpus-christi": r"corpus christi", "all-saints": r"all saints", "all-souls": r"all souls|day of the dead", "assumption": r"assumption|dormition|ferragosto",
 "immaculate-conception": r"immaculate", "shrove-tuesday": r"carnival|shrove|mardi gras", "ash-wednesday": r"ash wednesday", "palm-sunday": r"palm sunday",
 "st-patrick": r"patrick", "st-andrew": r"andrew", "st-george": r"st\.? george|saint george|george's day", "st-joseph": r"joseph", "st-nicholas": r"nicholas",
 "guadalupe": r"guadalupe", "reformation-day": r"reformation", "annunciation": r"annunciation", "timkat": r"timkat|epiphany", "meskel": r"meskel|finding of the true cross|true cross",
 "eid-al-fitr": r"fitr|hari raya puasa|ramazan bayram|lebaran|korit|end of ramadan|ramadan feast|breaking of the fast|eid ul-?fitr",
 "eid-al-adha": r"adha|sacrifice|kurban|qurban|hari raya haji|tabaski|bakri|eid ul-?azha|feast of the sheep|arafat",
 "arafah": r"arafa", "islamic-new-year": r"islamic new year|hijri|hijra|muharram|al-hijra|awal", "ashura": r"ashura|ashoura",
 "mawlid": r"mawlid|milad|maulid|mouloud|prophet'?s birthday|birth of (the )?prophet|maulud|mevlid", "isra-miraj": r"isra|mi'?raj|ascension of the prophet|night journey",
 "laylat-al-qadr": r"qadr|nuzul", "shab-e-barat": r"barat|bara'?a", "ramadan": r"first day of ramadan|ramadan begin|beginning of ramadan",
 "diwali": r"diwali|deepavali|deepawali|tihar|divali|lakshmi puja", "holi": r"^holi|holi$|holi |phagwah|dol ", "dussehra": r"dussehra|vijaya|dashain|dasara|durga puja",
 "navratri": r"navratri|navaratri|maha ashtami|maha navami|durga", "janmashtami": r"janmashtami|krishna", "ganesh-chaturthi": r"ganesh|vinayaka",
 "maha-shivaratri": r"shivaratri|shivratri", "raksha-bandhan": r"raksha|rakhi", "ram-navami": r"ram navami|rama navami", "makar-sankranti": r"sankranti|pongal|lohri|bihu|uttarayan|maghe",
 "onam": r"onam", "thaipusam": r"thaipusam", "vaisakhi": r"vaisakhi|baisakhi", "guru-nanak": r"guru nanak", "mahavir-jayanti": r"mahavir", "chhath": r"chhath",
 "pohela-boishakh": r"bengali new year|pohela|boishakh|bangla new year", "vishu-puthandu": r"tamil new year|puthandu|vishu|varusha",
 "vesak": r"vesak|wesak|visakha|vaisakha|buddha purnima|buddha day|buddha jayanti|vesak", "buddha-birthday-ea": r"buddha'?s birthday|birthday of the buddha|birth of buddha|phat dan",
 "losar": r"losar", "tsagaan-sar": r"tsagaan|white moon|lunar new year", "makha-bucha": r"makha|magha", "loy-krathong": r"loy krathong",
 "lunar-new-year": r"lunar new year|chinese new year|spring festival|tet|seollal|korean new year|new year's eve \(lunar|imlek|tahun baru cina", "lantern-festival": r"lantern|yuanxiao|chap goh",
 "qingming": r"qingming|ching ming|tomb.sweeping|hanshi", "dragon-boat": r"dragon boat|tuen ng|duanwu", "mid-autumn": r"mid-autumn|mid autumn|moon festival",
 "chuseok": r"chuseok|chusok|harvest", "double-ninth": r"chung yeung|double ninth", "dongzhi": r"winter solstice|dongzhi", "obon": r"obon|bon festival",
 "rosh-hashanah": r"rosh hashana|jewish new year", "yom-kippur": r"yom kippur|day of atonement", "sukkot": r"sukkot|tabernacles", "simchat-torah": r"simchat|shemini",
 "passover": r"passover|pesach", "shavuot": r"shavuot|pentecost", "hanukkah": r"hanukkah|chanukah", "purim": r"purim",
 "nowruz": r"nowruz|navruz|nauryz|nevruz|novruz|persian new year|norooz|naw-?ruz|spring festival|nooruz|nawruz", "sizdah-bedar": r"nature day|sizdah",
 "labour-day": r"labou?r day|workers'? day|may day|international workers|labour and solidarity|worker'?s day", "womens-day": r"women",
 "armistice-day": r"armistice|remembrance day|veterans", "anzac-day": r"anzac", "victory-day": r"victory", "memorial-day-us": r"memorial day",
 "mlk-day": r"martin luther", "presidents-day": r"washington|president", "juneteenth": r"juneteenth", "indigenous-peoples-day": r"columbus|indigenous peoples",
 "labor-day-us": r"labou?r day", "thanksgiving-us": r"thanksgiving", "thanksgiving-ca": r"thanksgiving", "dia-de-muertos": r"day of the dead|all souls",
 "new-years-eve": r"new year'?s eve|hogmanay|silvester", "kwanzaa": r"kwanzaa", "march-equinox": r"vernal equinox|spring equinox", "september-equinox": r"autumnal equinox",
 "melbourne-cup": r"melbourne cup", "imbolc": r"brigid", "seijin-no-hi": r"coming of age", "kodomo-no-hi": r"children'?s day", "hangul-day": r"hangul",
 "japan-foundation-day": r"foundation day", "store-bededag": r"prayer day", "befrielsesdag": r"liberation", "candlemas": r"candlemas|presentation",
 "holocaust-remembrance": r"holocaust", "mother-language-day": r"language", "alla-helgons": r"all saints",
 "sankt-hans": r"midsummer|st\.? john|saint john", "valentines": r"valentine", "halloween": r"halloween", "guy-fawkes": r"guy fawkes",
}
CC = {  # national and country-specific entries: id -> countries whose public holiday on the same date is this entry
 "us-independence": "US", "bastille-day": "FR", "canada-day": "CA", "australia-day": "AU", "waitangi-day": "NZ", "syttende-mai": "NO",
 "sweden-national-day": "SE", "finland-independence": "FI", "iceland-national-day": "IS", "greenland-national-day": "GL", "olavsoka": "FO",
 "german-unity": "DE", "kings-day-nl": "NL", "swiss-national-day": "CH", "italy-republic-day": "IT", "hispanic-day": "ES", "carnation-revolution": "PT",
 "poland-independence": "PL", "czech-independence": "CZ", "hungary-1848": "HU", "ukraine-independence": "UA", "turkey-republic-day": "TR",
 "india-independence": "IN", "india-republic-day": "IN", "pakistan-independence": "PK", "bangladesh-victory": "BD", "bahrain-national-day": "BH",
 "bhutan-national-day": "BT", "qatar-national-day": "QA", "uae-national-day": "AE", "saudi-national-day": "SA", "china-national-day": "CN",
 "japan-foundation-day": "JP", "korea-liberation": "KR KP", "indonesia-independence": "ID", "mexico-independence": "MX", "brazil-independence": "BR",
 "chile-fiestas-patrias": "CL", "argentina-may-revolution": "AR", "haiti-independence": "HT", "south-africa-freedom": "ZA", "heritage-day-za": "ZA",
 "kenya-jamhuri": "KE", "tunisia-revolution": "TN", "myanmar-independence": "MM", "zanzibar-revolution": "TZ", "nauru-independence": "NR",
 "grenada-independence": "GD", "lithuania-statehood": "LT", "kosovo-independence": "XK", "gambia-independence": "GM", "saudi-founding-day": "SA",
 "defender-day": "RU BY KG TJ", "brunei-national-day": "BN", "kuwait-national-day": "KW", "dominican-independence": "DO", "adwa-victory": "ET",
 "lithuania-1990": "LT", "mauritius-independence": "MU", "pakistan-day": "PK", "bangladesh-independence": "BD", "senegal-independence": "SN",
 "syria-evacuation-day": "SY", "zimbabwe-independence": "ZW", "ve-day": "FR CZ SK GB", "ataturk-youth-day": "TR", "cyril-methodius": "BG MK CZ SK",
 "azerbaijan-independence": "AZ", "portugal-day": "PT", "kamehameha-day": "US", "mozambique-independence": "MZ", "madagascar-independence": "MG",
 "djibouti-independence": "DJ", "belarus-independence": "BY", "venezuela-algeria-independence": "VE DZ", "nicaragua-revolution": "NI",
 "belgium-national-day": "BE", "egypt-revolution": "EG", "bolivar-day": "VE EC BO", "liberia-maldives-independence": "LR MV", "peru-independence": "PE",
 "colombia-boyaca-ivory-coast": "CO CI", "ecuador-independence": "EC", "st-stephen-hungary": "HU", "uruguay-independence": "UY", "moldova-independence": "MD",
 "uzbekistan-independence": "UZ SK", "san-marino-founding": "SM", "eswatini-independence": "SZ", "tajikistan-independence": "TJ",
 "central-america-independence": "CR SV GT HN NI", "st-wenceslas": "CZ", "translation-day": "BW", "mashujaa-day": "KE", "austria-national-day": "AT",
 "japan-culture-day": "JP PA", "october-revolution": "BY", "latvia-independence": "LV", "lebanon-independence": "LB", "labour-thanksgiving-japan": "JP",
 "albania-flag-day": "AL PA MR", "anti-corruption-day": "TZ", "twelfth-night": "", "old-new-year": "", "panama-martyrs": "PA", "ukraine-unity-day": "",
 "gandhi-martyrs-day": "", "santiago-day": "ES", "peter-and-paul": "PE CL MT VA SM", "diada-911": "", "st-barbara": "", "vodun-day": "BJ", "morocco-manifesto": "MA", "mexico-constitution": "MX", "st-maron": "LB", "taiwan-228": "TW", "chakri-day": "TH", "juan-santamaria": "CR", "georgia-independence": "GE", "sette-giugno": "MT", "croatia-antifascist": "HR", "virgen-del-carmen": "CL", "croatia-victory-day": "HR", "turkey-victory-day": "TR", "russia-unity-day": "RU", "green-march": "MA", "ghana-independence": "GH", "nigeria-independence": "NG", "estonia-independence": "EE", "singapore-national-day": "SG",
 "malaysia-merdeka": "MY", "philippines-independence": "PH", "vietnam-national-day": "VN", "kazakhstan-independence": "KZ", "fars-dag-dk": "DK",
 "st-david": "GB", "hangul-day": "KR", "seijin-no-hi": "JP", "kodomo-no-hi": "JP", "shogatsu": "JP", "obon": "JP",
}
cat = {h["id"]: h for h in CATALOG}
span = {}
for h in CATALOG:
    s = set()
    loose = any(r.split(":")[0] in ("islamic", "hindu", "chinese", "tibetan", "mongolian", "buddhist", "thai", "persian") for r in h["rule"])
    for o in h["occ"]:
        d0 = dt.date.fromisoformat(o)
        for k in range(-1 if loose else 0, max(h["days"], 1) + (1 if loose else 0)):
            s.add((d0 + dt.timedelta(k)).isoformat())
    span[h["id"]] = s
pat = {k: re.compile(v, re.I) for k, v in P.items()}
nat = collections.defaultdict(list)
for k, v in CC.items():
    for c in v.split(): nat[c].append(k)

name_idx, name_list = {}, []
public = collections.defaultdict(list)
linked = collections.Counter()
for cc, v in pub.items():
    for d, n in v["rows"]:
        link = None
        for k in nat.get(cc, []):
            if d in span[k]: link = k; break
        if link is None:
            for k, rx in pat.items():
                if rx.search(n) and d in span[k]: link = k; break
        if n not in name_idx: name_idx[n] = len(name_list); name_list.append(n)
        public[d].append([cc, name_idx[n], link])
        if link: linked[link] += 1
for h in CATALOG:  # countries where this is a public holiday
    h["countries"] = sorted({cc for d, rows in public.items() for cc, _, l in rows if l == h["id"]})

n_rows = sum(len(v) for v in public.values())
n_link = sum(linked.values())
print(f"{len(CATALOG)} catalogue holidays, {len(countries)} countries, {n_rows} public-holiday rows, {n_link} linked ({n_link/n_rows:.0%})")

out = dict(
    built=dt.date.today().isoformat(), years=[YEARS[0], YEARS[-1]],
    catalog=[{k: h[k] for k in ("id", "name", "emoji", "kind", "tradition", "where", "story", "today", "fact", "note", "days", "occ", "countries", "cal") if h.get(k) not in (None, [])}
             for h in CATALOG],
    countries=countries, names=name_list, public=dict(sorted(public.items())))
(OUT / "holidays.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
print("wrote", OUT / "holidays.json", round((OUT / "holidays.json").stat().st_size / 1e6, 2), "MB")
