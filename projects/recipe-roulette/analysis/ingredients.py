"""Ingredient table: nutrition per 100 g (as bought, raw unless noted) and an assumed regular Danish shelf price.

Columns: key | English | Danish | kcal | protein g | fat g | available carbs g | kr/kg (regular, 2025 level) | sale group | PRIS01 item code

Nutrition values are rounded generic food-composition values (in the style of Frida, DTU Food / USDA FoodData Central),
typed from memory, not looked up per brand. Prices are my estimates of a normal (not offer) shelf price in a Danish
discount/mid-range supermarket (Netto, Rema 1000, Lidl, Foetex) in 2025; build.py rescales them to the latest month
with the Statistics Denmark consumer price index of the matching food item. Liquids are priced per kg ~ per litre.
"""

RAW = """
beef_mince|Minced beef 8-12%|Hakket oksekoed 8-12%|176|20|10|0|95|meat|011221
beef_lean|Lean beef (topside/sirloin)|Inderlaar/culotte|125|22|4|0|200|meat|011221
beef_stew|Stewing beef (chuck)|Grydesteg/tykkam|160|20|9|0|140|meat|011221
pork_mince|Minced pork 8-12%|Hakket svinekoed 8-12%|180|18|12|0|65|meat|011222
pork_tenderloin|Pork tenderloin|Svinemoerbrad|110|21|2.5|0|110|meat|011222
pork_belly|Pork belly|Flaesk/ribbensflaesk|500|10|50|0|70|meat|011222
pork_shoulder|Pork neck/shoulder|Svinenakke|220|17|17|0|70|meat|011222
pork_chop|Pork chop/schnitzel|Koteletter/schnitzel|150|21|7|0|80|meat|011222
bacon|Bacon|Bacon|400|13|38|1|120|cured|01123
ham|Cooked ham|Kogt skinke|110|18|3|2|120|cured|01123
chorizo|Chorizo|Chorizo|450|24|38|2|160|cured|01123
sausage|Pork sausages|Poelser|260|12|22|3|80|cured|01125
chicken_breast|Chicken breast|Kyllingebryst|110|23|1.5|0|110|meat|011224
chicken_thigh|Chicken thigh, boneless|Kyllingeoverlaar u. ben|150|18|8.5|0|85|meat|011224
lamb_mince|Minced lamb|Hakket lam|280|17|23|0|130|meat|011223
lamb_shoulder|Lamb shoulder|Lammeskulder|230|17|18|0|140|meat|011223
salmon|Salmon fillet|Laksefilet|200|20|13|0|200|fish|01131
cod|Cod fillet|Torskefilet|75|17|0.7|0|170|fish|01131
white_fish|White fish (saithe/pollock, frozen)|Sej/alaska pollock, frost|80|17|1|0|90|fish|01131
shrimp|Shrimp, peeled|Rejer, pillede|80|18|1|0|170|fish|01134
tuna_can|Tuna in water, drained|Tun i vand|115|26|1|0|120|fish|01133
herring|Pickled herring|Marinerede sild|200|9|10|18|80|fish|01133
tofu|Tofu, firm|Tofu, fast|140|14|8|2|60|veg_protein|01179
egg|Egg|Aeg|140|12.5|10|0.7|55|eggs|01148
milk|Semi-skimmed milk|Letmaelk|46|3.5|1.5|4.8|12|dairy|01142
cream|Whipping cream 38%|Piskefloede 38%|350|2|38|3|45|dairy|01143
sour_cream|Creme fraiche 18%|Creme fraiche 18%|190|3|18|4|40|dairy|01146
skyr|Skyr / Greek-style yogurt 0-2%|Skyr|63|11|0.2|4|30|dairy|01146
yogurt|Plain yogurt 3.5%|Ymer/A38|60|3.5|3.5|4|20|dairy|01146
butter|Butter|Smoer|740|0.6|82|0.6|90|butter|01152
cheese|Cheese 45+ (gouda/cheddar)|Ost 45+|370|25|29|0|90|cheese|01145
parmesan|Parmesan|Parmesan|400|33|29|0|250|cheese|01145
mozzarella|Mozzarella|Mozzarella|250|18|19|1|90|cheese|01145
feta|Feta|Feta|270|15|22|1|90|cheese|01145
paneer|Paneer|Paneer|300|18|24|4|130|cheese|01145
coconut_milk|Coconut milk|Kokosmaelk|190|1.7|19|3|32|canned|01144
rice|White rice, dry|Ris, ukogte|355|7|0.6|79|20|dry|01111
jasmine_rice|Jasmine rice, dry|Jasminris|355|7|0.6|79|25|dry|01111
basmati|Basmati rice, dry|Basmatiris|350|8|0.9|77|30|dry|01111
sushi_rice|Japanese short-grain rice, dry|Sushiris|355|6.5|0.5|79|40|dry|01111
pasta|Pasta, dry|Pasta|355|12|1.5|72|15|dry|01115
egg_noodles|Egg noodles, dry|Aegnudler|380|14|4|72|40|dry|01115
rice_noodles|Rice/glass noodles, dry|Risnudler|360|6|0.6|80|40|dry|01115
udon|Udon, fresh|Udon, friske|130|3.5|0.5|27|50|dry|01115
soba|Soba, dry|Soba|340|14|2|70|70|dry|01115
rice_cake|Korean rice cakes|Tteok (riskager)|230|4|0.5|50|60|dry|01119
potato|Potatoes|Kartofler|77|2|0.1|17|12|veg|01175
sweet_potato|Sweet potato|Soede kartofler|86|1.6|0.1|20|25|veg|01174
rye_bread|Rye bread|Rugbroed|200|6|3|36|30|bread|01113
white_bread|White bread/baguette/bun|Franskbroed/baguette/boller|260|9|2|50|35|bread|01113
tortilla|Wheat tortilla|Hvede-tortilla|300|8|7|50|50|bread|01113
corn_tortilla|Corn tortilla|Majstortilla|220|5.7|2.9|45|60|bread|01113
pita|Pita bread|Pitabroed|275|9|1.2|55|40|bread|01113
filo|Filo pastry|Filodej|300|7|3|60|70|bread|01113
flour|Wheat flour|Hvedemel|340|10|1.2|71|10|dry|01112
teff|Teff flour (injera)|Teffmel|360|13|2.4|73|70|dry|01112
chickpea_flour|Chickpea flour|Kikaertemel|380|22|6|58|40|dry|01176
cassava_flour|Toasted cassava flour (farofa)|Maniokmel|360|1.5|0.3|88|40|dry|01119
bulgur|Bulgur, dry|Bulgur|345|12|1.3|70|30|dry|01119
couscous|Couscous, dry|Couscous|360|12|1.5|73|25|dry|01115
panko|Breadcrumbs/panko|Rasp/panko|380|12|4|73|50|dry|01113
oats|Oats|Havregryn|375|13|7|60|15|dry|01114
chickpeas|Chickpeas, canned, drained|Kikaerter, daase|120|7|2.6|17|22|canned|01179
red_lentils|Red lentils, dry|Roede linser|340|24|1.5|52|25|dry|01176
green_lentils|Green/brown lentils, dry|Groenne linser|350|25|1|50|30|dry|01176
black_beans|Black beans, canned, drained|Sorte boenner, daase|110|7|0.5|18|22|canned|01179
kidney_beans|Kidney beans, canned, drained|Kidneyboenner, daase|110|7.5|0.5|16|20|canned|01179
white_beans|White beans, canned, drained|Hvide boenner, daase|100|7|0.5|15|20|canned|01179
baked_beans|Baked beans in tomato|Baked beans|80|4.7|0.3|13|20|canned|01179
edamame|Edamame, frozen|Edamame, frost|120|11|5|7|50|frozen|01178
peas|Peas, frozen|Aerter, frost|80|5.4|0.4|13|20|frozen|01178
onion|Onion|Loeg|40|1.1|0.1|9|12|veg|01174
garlic|Garlic|Hvidloeg|150|6.4|0.5|33|60|veg|01174
ginger|Fresh ginger|Ingefaer|80|1.8|0.8|18|50|veg|01174
carrot|Carrot|Guleroedder|41|0.9|0.2|9.6|10|veg|01174
tomato|Tomato|Tomater|18|0.9|0.2|3.9|30|veg|01172
canned_tomato|Canned tomatoes|Hakkede tomater, daase|22|1.2|0.2|4|18|canned|01179
tomato_paste|Tomato paste|Tomatpure|82|4.3|0.5|19|40|canned|01179
bell_pepper|Bell pepper|Peberfrugt|30|1|0.3|6|35|veg|01172
chili|Fresh chili|Chili|40|1.9|0.4|9|80|veg|01172
cucumber|Cucumber|Agurk|15|0.7|0.1|3.6|20|veg|01172
lettuce|Lettuce/salad leaves|Salat|15|1.3|0.2|2.9|40|veg|01171
cabbage|White/napa cabbage|Hvidkaal/kinakaal|25|1.3|0.1|5.8|12|veg|01171
red_cabbage|Red cabbage, pickled|Roedkaal|60|1|0.1|13|20|canned|01179
kimchi|Kimchi|Kimchi|25|1.5|0.5|4|70|canned|01179
sauerkraut|Sauerkraut|Surkaal|20|1|0.1|2|25|canned|01179
kale|Kale/collard greens|Groenkaal|49|4.3|0.9|5|40|veg|01171
spinach|Spinach|Spinat|23|2.9|0.4|1.4|50|veg|01171
broccoli|Broccoli|Broccoli|34|2.8|0.4|5|30|veg|01171
cauliflower|Cauliflower|Blomkaal|25|1.9|0.3|4|25|veg|01171
zucchini|Zucchini|Squash|17|1.2|0.3|3.1|25|veg|01172
eggplant|Aubergine|Aubergine|25|1|0.2|4|30|veg|01172
mushroom|Mushrooms|Champignon|22|3.1|0.3|3.3|50|veg|01174
leek|Leek|Porre|61|1.5|0.3|12|20|veg|01174
spring_onion|Spring onion|Foraarsloeg|32|1.8|0.2|5|60|veg|01174
celery|Celery|Bladselleri|16|0.7|0.2|3|25|veg|01174
green_beans|Green beans|Groenne boenner|31|1.8|0.2|4.5|45|veg|01173
bean_sprouts|Bean sprouts|Boennespirer|30|3|0.2|4|40|veg|01173
corn|Sweetcorn, canned|Majs, daase|80|2.9|1.2|16|25|canned|01179
pumpkin|Pumpkin/butternut|Graeskar|26|1|0.1|6.5|25|veg|01174
beetroot|Beetroot, pickled|Roedbeder, syltede|60|1|0.1|14|25|canned|01179
plantain|Plantain|Plantain (madbanan)|122|1.3|0.4|30|35|fruit|01165
avocado|Avocado|Avocado|160|2|14.7|1.8|70|fruit|01161
lime|Lime|Lime|30|0.7|0.2|8|40|fruit|01162
lemon|Lemon|Citron|29|1.1|0.3|6|35|fruit|01162
orange|Orange|Appelsin|47|0.9|0.1|11|20|fruit|01162
mango|Mango|Mango|60|0.8|0.4|14|40|fruit|01161
pineapple|Pineapple|Ananas|50|0.5|0.1|12|30|fruit|01161
apple|Apple|AEble|52|0.3|0.2|12|20|fruit|01163
raisins|Raisins/dried fruit|Rosiner/svesker|300|3|0.5|75|60|fruit|01167
herbs|Fresh herbs (coriander/parsley/basil/mint/dill)|Friske krydderurter|30|3|0.6|4|200|herbs|01171
lemongrass|Lemongrass|Citrongraes|99|1.8|0.5|25|100|herbs|01171
peanuts|Peanuts, roasted|Peanuts|590|26|50|12|50|nuts|01168
peanut_butter|Peanut butter|Peanutbutter|600|25|50|15|60|nuts|01184
cashews|Cashews|Cashewnoedder|580|18|46|28|140|nuts|01168
almonds|Almonds|Mandler|600|21|52|7|130|nuts|01168
walnuts|Walnuts|Valnoedder|650|15|65|7|150|nuts|01168
pumpkin_seeds|Pumpkin/melon seeds (egusi)|Graeskarkerner|560|30|49|10|120|nuts|01168
sesame|Sesame seeds|Sesamfroe|570|18|50|12|80|nuts|01168
tahini|Tahini|Tahin|600|17|54|10|90|nuts|01184
olives|Olives|Oliven|145|1|15|1|80|canned|01169
soy_sauce|Soy sauce|Sojasovs|55|8|0.1|5|50|condiment|01193
fish_sauce|Fish sauce|Fiskesovs|35|5|0|4|60|condiment|01193
oyster_sauce|Oyster sauce|Oystersovs|50|1.4|0.3|11|70|condiment|01193
miso|Miso|Miso|200|12|6|26|100|condiment|01193
mirin|Mirin|Mirin|240|0.2|0|43|80|condiment|01193
rice_vinegar|Vinegar|Eddike|20|0|0|5|30|condiment|01193
gochujang|Gochujang|Gochujang|230|5|2|48|100|condiment|01193
curry_paste|Thai curry paste|Thai karrypasta|120|2|7|12|120|condiment|01193
curry_roux|Japanese curry roux|Japansk karryblok|510|6|35|45|150|condiment|01193
tamarind|Tamarind paste|Tamarindpasta|240|2.8|0.6|62|80|condiment|01193
pesto|Pesto|Pesto|450|5|45|5|150|condiment|01193
mayo|Mayonnaise/remoulade|Mayonnaise/remoulade|650|1|70|3|50|condiment|01193
ketchup|Ketchup/BBQ sauce|Ketchup/BBQ-sovs|110|1.5|0.2|25|25|condiment|01193
mustard|Mustard|Sennep|70|4|4|5|40|condiment|01193
nori|Nori sheets|Nori|190|41|2|5|800|condiment|01199
stock|Stock (from cube, as served)|Bouillon (af terning)|5|0.5|0.2|0.3|5|condiment|01193
dashi|Dashi (from granules, as served)|Dashi (af granulat)|3|0.3|0|0.5|25|condiment|01193
wine|Wine for cooking|Vin til madlavning|85|0.1|0|2.6|60|condiment|02121
spices|Dried spices / spice blend|Toerrede krydderier|300|12|10|40|300|spice|01194
sugar|Sugar|Sukker|400|0|0|100|12|dry|01181
honey|Honey|Honning|304|0.3|0|82|70|dry|01183
olive_oil|Olive oil|Olivenolie|884|0|100|0|90|oil|01151
oil|Neutral oil (rapeseed/sunflower)|Rapsolie|884|0|100|0|25|oil|01151
sesame_oil|Toasted sesame oil|Sesamolie|884|0|100|0|120|oil|01151
"""

FIELDS = ["key", "en", "da", "kcal", "protein", "fat", "carbs", "kr_kg", "group", "cpi"]


def load():
    out = {}
    for line in RAW.strip().splitlines():
        v = line.split("|")
        assert len(v) == len(FIELDS), line
        d = dict(zip(FIELDS, v))
        for k in ["kcal", "protein", "fat", "carbs", "kr_kg"]:
            d[k] = float(d[k])
        out[d["key"]] = d
    return out


# Promotion assumptions per sale group: (share of weeks it is on offer somewhere in a big chain, typical offer discount).
# These are ASSUMPTIONS (Tilbudsavisen/eTilbudsavis could not be reached from the build machine); the dashboard lets you
# scale them. Statistics Denmark's monthly price noise per item (build.py) is shown next to them as a real-data check.
SALE = {
    "meat":        (0.75, 0.30, "Fresh meat"),
    "cured":       (0.60, 0.30, "Bacon, sausages, cold cuts"),
    "fish":        (0.45, 0.25, "Fish and seafood"),
    "eggs":        (0.30, 0.20, "Eggs"),
    "dairy":       (0.35, 0.20, "Milk, cream, yogurt"),
    "butter":      (0.55, 0.25, "Butter"),
    "cheese":      (0.65, 0.30, "Cheese"),
    "veg_protein": (0.25, 0.20, "Tofu"),
    "dry":         (0.35, 0.25, "Rice, pasta, flour, dry goods"),
    "canned":      (0.35, 0.25, "Tins and jars"),
    "frozen":      (0.40, 0.25, "Frozen vegetables"),
    "veg":         (0.45, 0.25, "Fresh vegetables"),
    "fruit":       (0.45, 0.25, "Fresh fruit"),
    "herbs":       (0.15, 0.20, "Fresh herbs"),
    "bread":       (0.40, 0.25, "Bread and baked goods"),
    "nuts":        (0.40, 0.25, "Nuts and seeds"),
    "condiment":   (0.25, 0.20, "Sauces and condiments"),
    "spice":       (0.10, 0.20, "Spices"),
    "oil":         (0.40, 0.25, "Cooking oils"),
}
