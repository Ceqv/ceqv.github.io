"""Curated approximations for a julefrokost buffet. NOT measured data.

Values are rounded estimates per typical serving, written from general knowledge of Danish food composition
(reference style: Frida, the Danish Food Composition Database, DTU Fodevareinstituttet, frida.fooddata.dk)
and typical Danish supermarket prices for home cooking (restaurant prices are much higher).
Tradition (0-10) is the author's subjective judgement of how julefrokost-y an item is.
Fields: id, name, da, course, serving, kcal, protein_g, fat_g, carb_g, price_dkk, tradition, alcohol
"""
D = [
 # id, name, danish, course, serving, kcal, P, F, C, DKK, trad, alcohol
 ("sild", "Marinated herring", "Marineret sild", "Cold table", "2 pieces, 60 g", 140, 7, 9, 6, 12, 10, 0),
 ("karrysild", "Curry herring", "Karrysild", "Cold table", "2 pieces, 60 g", 150, 6, 10, 7, 12, 7, 0),
 ("rugbrod", "Rye bread", "Rugbrød", "Cold table", "1 slice, 45 g", 100, 3, 1, 18, 2, 8, 0),
 ("smor", "Butter", "Smør", "Cold table", "10 g", 72, 0, 8, 0, 1, 4, 0),
 ("aeg_rejer", "Egg and shrimp (with mayo)", "Æg og rejer", "Cold table", "1/2 egg + 40 g shrimp", 190, 14, 13, 2, 18, 7, 0),
 ("laks", "Smoked salmon", "Røget laks", "Cold table", "50 g", 100, 11, 6, 0, 18, 6, 0),
 ("leverpostej", "Liver pate", "Leverpostej", "Cold table", "40 g", 100, 4, 8, 3, 4, 8, 0),
 ("rullepolse", "Spiced rolled pork", "Rullepølse", "Cold table", "2 slices, 40 g", 100, 8, 7, 1, 6, 6, 0),
 ("ost", "Danish cheese", "Ost", "Cold table", "30 g", 105, 7, 9, 0, 6, 5, 0),
 ("frikadeller", "Meatballs", "Frikadeller", "Hot dishes", "2 pieces, 110 g", 250, 15, 17, 9, 10, 8, 0),
 ("flaeskesteg", "Roast pork with crackling", "Flæskesteg", "Hot dishes", "100 g", 330, 24, 26, 0, 22, 10, 0),
 ("ribbensteg", "Roast pork belly", "Ribbenssteg", "Hot dishes", "100 g", 380, 18, 33, 0, 20, 9, 0),
 ("and", "Roast duck", "And", "Hot dishes", "120 g with skin", 350, 24, 27, 0, 45, 9, 0),
 ("svaer", "Pork crackling", "Flæskesvær", "Hot dishes", "20 g", 110, 9, 8, 0, 5, 7, 0),
 ("brunede", "Caramelised potatoes", "Brunede kartofler", "Sides", "4 small, 120 g", 180, 2, 8, 24, 6, 9, 0),
 ("rodkal", "Red cabbage", "Rødkål", "Sides", "80 g", 60, 1, 2, 9, 3, 9, 0),
 ("rodbeder", "Pickled beetroot", "Rødbeder", "Sides", "40 g", 25, 1, 0, 5, 2, 5, 0),
 ("risalamande", "Rice pudding with almonds", "Risalamande", "Dessert", "150 g", 285, 4, 14, 34, 12, 10, 0),
 ("kirsebaer", "Cherry sauce", "Kirsebærsauce", "Dessert", "40 g", 60, 0, 0, 14, 3, 8, 0),
 ("aebleskiver", "Danish pancake balls with jam", "Æbleskiver", "Dessert", "3 pieces with jam and sugar", 300, 6, 11, 42, 12, 8, 0),
 ("snaps", "Snaps (akvavit)", "Snaps", "Drinks", "3 cl, 40 %", 66, 0, 0, 0, 15, 9, 1),
 ("juleol", "Christmas beer", "Juleøl", "Drinks", "33 cl, about 7 %", 200, 2, 0, 17, 18, 9, 1),
 ("gloegg", "Mulled wine with raisins", "Gløgg", "Drinks", "15 cl", 150, 0, 0, 20, 15, 8, 1),
 ("rodvin", "Red wine", "Rødvin", "Drinks", "15 cl", 105, 0, 0, 0, 18, 4, 1),
 ("alkfri", "Alcohol-free Christmas beer", "Alkoholfri juleøl", "Drinks", "33 cl", 120, 1, 0, 28, 8, 5, 0),
]
KEYS = ["id", "name", "da", "course", "serving", "kcal", "protein_g", "fat_g", "carb_g", "price_dkk", "tradition", "alcohol"]
DISHES = [dict(zip(KEYS, r)) for r in D]
COURSES = ["Cold table", "Hot dishes", "Sides", "Dessert", "Drinks"]
MULT = [1.0, 0.6, 0.3]        # diminishing festivity of the 1st, 2nd, 3rd portion
MAXP = 3
