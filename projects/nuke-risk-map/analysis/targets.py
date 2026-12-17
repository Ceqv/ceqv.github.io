"""Hand-curated list of plausible targets in Denmark, with assumed hit probabilities.

Locations are public facilities (bases, ports, capitals). The probabilities are NOT intelligence:
they are my own made-up assumptions for three toy scenarios, meant to be argued with.
p = (warning shot, counterforce, all-out): chance the site is struck *given* that scenario happens.
"""

# kind: military | leadership | city | infrastructure
TARGETS = [
    # --- Air bases (all three opened to US forces by the 2023 US–Denmark Defence Cooperation Agreement)
    dict(id="skrydstrup", name="Skrydstrup Air Base", kind="military", lat=55.2256, lon=9.2639,
         note="Home of Denmark's F-16 and new F-35 fighters; US access under the 2023 DCA.", p=(0.020, 0.70, 0.90)),
    dict(id="karup", name="Karup Air Base", kind="military", lat=56.2975, lon=9.1246,
         note="Air Command, helicopter wing and air-surveillance hub; US access under the 2023 DCA.", p=(0.015, 0.65, 0.90)),
    dict(id="aalborg_ab", name="Aalborg Air Base", kind="military", lat=57.0928, lon=9.8492,
         note="Transport wing and special forces; US access under the 2023 DCA.", p=(0.010, 0.55, 0.85)),
    # --- Navy
    dict(id="holmen", name="Holmen naval base & Defence Command", kind="military", lat=55.686, lon=12.604,
         note="Naval base in central Copenhagen and seat of the Danish Defence Command.", p=(0.000, 0.35, 0.85)),
    dict(id="korsor", name="Korsør naval base", kind="military", lat=55.335, lon=11.135,
         note="Naval base guarding the Great Belt, the main ship route in and out of the Baltic.", p=(0.010, 0.45, 0.80)),
    dict(id="frederikshavn", name="Frederikshavn naval base", kind="military", lat=57.437, lon=10.548,
         note="Naval base at the mouth of the Kattegat.", p=(0.005, 0.40, 0.75)),
    # --- Army
    dict(id="antvorskov", name="Antvorskov Barracks, Slagelse", kind="military", lat=55.386, lon=11.372,
         note="Guard Hussar Regiment (Gardehusarregimentet). Yes, Slagelse is on the list.", p=(0.000, 0.20, 0.60)),
    dict(id="holstebro", name="Holstebro barracks", kind="military", lat=56.354, lon=8.632,
         note="Jutland Dragoon Regiment, the army's armour.", p=(0.000, 0.20, 0.60)),
    dict(id="haderslev", name="Haderslev barracks", kind="military", lat=55.244, lon=9.480,
         note="Danish Division headquarters area and Schleswig Foot Regiment.", p=(0.000, 0.25, 0.60)),
    dict(id="hovelte", name="Høvelte barracks", kind="military", lat=55.850, lon=12.390,
         note="Royal Life Guards training garrison north of Copenhagen.", p=(0.000, 0.15, 0.50)),
    # --- Sensors / islands
    dict(id="bornholm", name="Bornholm garrison & radar", kind="military", lat=55.098, lon=14.735,
         note="Forward island in the Baltic, ~280 km from Kaliningrad; garrison at Rønne and air-surveillance radar.", p=(0.030, 0.40, 0.75)),
    dict(id="skagen", name="Skagen radar", kind="military", lat=57.720, lon=10.580,
         note="Air-surveillance radar at the northern tip of Jutland.", p=(0.000, 0.25, 0.50)),
    # --- Chokepoints, ports and energy
    dict(id="storebaelt", name="Great Belt link (Sprogø)", kind="infrastructure", lat=55.335, lon=10.965,
         note="Bridge and strait: the one road/rail link between Zealand and the rest of Denmark.", p=(0.010, 0.15, 0.55)),
    dict(id="esbjerg", name="Esbjerg port & city", kind="infrastructure", lat=55.463, lon=8.440,
         note="North Sea port used to land US and allied reinforcements; offshore energy hub.", p=(0.010, 0.40, 0.75)),
    dict(id="fredericia", name="Fredericia port, refinery & barracks", kind="infrastructure", lat=55.565, lon=9.745,
         note="Oil refinery, a major port and the Little Belt crossing; signals regiment barracks.", p=(0.000, 0.20, 0.55)),
    dict(id="kalundborg", name="Kalundborg refinery & power", kind="infrastructure", lat=55.670, lon=11.090,
         note="Denmark's other oil refinery and a large power station.", p=(0.000, 0.10, 0.45)),
    dict(id="kastrup", name="Copenhagen Airport (Kastrup)", kind="infrastructure", lat=55.618, lon=12.656,
         note="Main international airport.", p=(0.000, 0.10, 0.45)),
    # --- Cities (countervalue: only in the all-out scenario)
    dict(id="copenhagen", name="Copenhagen (Christiansborg)", kind="leadership", lat=55.6761, lon=12.5804,
         note="Parliament, government and royal family: the capital.", p=(0.005, 0.05, 0.90)),
    dict(id="aarhus", name="Aarhus city & port", kind="city", lat=56.155, lon=10.210,
         note="Second-largest city and container port.", p=(0.000, 0.10, 0.70)),
    dict(id="odense", name="Odense", kind="city", lat=55.396, lon=10.388,
         note="Third-largest city.", p=(0.000, 0.00, 0.50)),
    dict(id="aalborg", name="Aalborg city", kind="city", lat=57.047, lon=9.921,
         note="Fourth-largest city.", p=(0.000, 0.00, 0.45)),
]

SCENARIOS = [
    dict(id="warning", name="Warning shot", weight=0.60, yield_kt=10,
         desc="One or a few small 'demonstration' strikes somewhere in NATO, mostly not in Denmark."),
    dict(id="counterforce", name="Military strikes", weight=0.30, yield_kt=100,
         desc="Strikes on NATO bases, ports and command sites across Europe, cities mostly spared."),
    dict(id="allout", name="All-out war", weight=0.10, yield_kt=300,
         desc="Large exchange: military sites, the capital, big cities and infrastructure."),
]
