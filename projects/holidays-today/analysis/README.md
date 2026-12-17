# What can we celebrate today?

A day-by-day guide to the world's holidays, 2025–2032.

* `catalog_*.py`: 435 hand-written holidays, each with a date rule, who celebrates it, an origin story, how it is marked today and often a "did you know".
* `engine.py`: turns date rules into real dates: fixed dates, nth-weekday rules, Western/Orthodox Easter, Hebrew (pyluach), Islamic Umm al-Qura (hijridate), Chinese lunar (lunardate), Hindu/Tibetan/Mongolian/Thai/Buddhist tables and the Persian calendar (python-holidays), equinoxes and solstices (Meeus).
* `public_holidays.py`: every national public holiday for 251 countries and territories from python-holidays.
* `build.py`: links public holidays to catalogue entries (same holiday, same dates) and writes `../data/holidays.json`.

```bash
pip install holidays hijridate pyluach lunardate pycountry python-dateutil
python3 build.py
```

Findings: New Year's Day and Christmas are public holidays in more than 190 countries and territories each, far more than any other holiday; Eid al-Fitr and Eid al-Adha follow. Only a handful of days a year are a public holiday nowhere.
