# Recipe roulette

**What:** a random recipe picker over 128 home dishes from 25 world kitchens (5 to 7 each), weighted toward dishes that fit the
calories and protein you have left today, with macros per serving and an estimated Danish supermarket price.

**Run:** `cd analysis && python3 build.py` writes `data/recipes.json` (StatBank responses are cached in `analysis/.cache/`).

**Files**
- `recipes.py`: the backlog, one line per dish: `kitchen | dish | local name | minutes | ingredient:grams[:label] ... | method`. Add your own cookbook favourites here.
- `steps_a.py` to `steps_d.py`: a 4 to 6 step method per dish (heat, times, order), written for one serving.
- `ingredients.py`: 145 ingredients with kcal/protein/fat/carbs per 100 g, an assumed regular 2025 price per kg, a sale group and the matching Statistics Denmark CPI item; plus the offer assumptions per sale group.
- `build.py`: macros = sum of grams x nutrition; price = assumed 2025 price x PRIS01 index (latest month / 2025 average); exports per CPI item the last two months vs the prior twelve, the year-on-year change and the month-to-month noise.
- `statbank.py`: tiny cached client for the open StatBank API.

**Data honesty:** recipes, gram weights, nutrition values and base prices are curated estimates. The price *index* is real (Statistics Denmark PRIS01). Offer chances and discounts are assumptions, because Tilbudsavisen/eTilbudsavis could not be reached and has no open offer history.

**Findings (Nov 2026 prices):** a serving averages about 715 kcal and 23 kr. Red lentil soup is cheapest (about 9 kr. for 27 g protein); beef bourguignon dearest (about 44 kr.). Dishes built on pork, pulses or chicken give about 18 g protein per 10 kr., beef and fish about 12.5 g. Butter is 14% and cheese 12% cheaper than a year ago, and butter has the largest month-to-month price swings of any food item, a sign of heavy offer pricing.
