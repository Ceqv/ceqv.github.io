"""Third batch: more gap fillers."""
from catalog_base import H
N, I, R, C, F, K = "National day", "International day", "Remembrance", "Folk & cultural", "Fun & quirky", "Religious"

H("vodun-day", "Fête du Vodoun (Voodoo Day)", "🥁", K, "fixed:01-10", "Benin (public holiday); Togo",
"""Vodun, from a word for "spirit" in the Fon language, is the traditional religion of the people of Benin and Togo, older than the slave trade that carried it to Haiti, Brazil and Louisiana, where it became Vodou, Candomblé and Voodoo. Benin, where it is practised by a large share of the population alongside Christianity and Islam, made 10 January a national holiday in the 1990s to recognise it. The biggest celebration is on the beach at Ouidah, the former slave port, by the Door of No Return memorial.""",
"""Ceremonies, drumming and dancing in Ouidah, with priests, dignitaries and masked Egungun spirits.""", tradition="Vodun")

H("morocco-manifesto", "Independence Manifesto Day (Morocco)", "🇲🇦", N, "fixed:01-11", "Morocco",
"""On 11 January 1944, Moroccan nationalists of the Istiqlal (Independence) Party presented a manifesto to Sultan Mohammed V and the French and Spanish authorities demanding independence and a constitutional monarchy. The French arrested several leaders, and in 1953 exiled the sultan himself to Madagascar. Morocco became independent in 1956.""",
"""A public holiday with official ceremonies.""", tradition="Moroccan")

H("winnie-the-pooh-day", "Winnie-the-Pooh Day", "🍯", F, "fixed:01-18", "Fans worldwide",
"""18 January is the birthday of A. A. Milne (1882–1956), who wrote Winnie-the-Pooh (1926) and The House at Pooh Corner (1928) about his son Christopher Robin's toys. The bear was named after Winnipeg, a black bear at London Zoo that had been brought to England by a Canadian army vet from Winnipeg during the First World War, and after a swan called Pooh. Christopher Robin's original toys are now in the New York Public Library.""",
"""Reading the books, and eating honey.""", tradition="Literature")

H("mexico-constitution", "Constitution Day (Mexico)", "🇲🇽", N, "fixed:02-05", "Mexico (observed on the first Monday of February)",
"""On 5 February 1917, in the middle of the Mexican Revolution, a congress in Querétaro adopted Mexico's current constitution. It was one of the first in the world to include social rights: an eight-hour day, the right to strike, land reform and national ownership of oil and minerals, which Mexico used to nationalise its oil industry in 1938. The date also marks the earlier liberal constitution of 5 February 1857.""",
"""A long weekend, and official ceremonies in Querétaro.""", tradition="Mexican")

H("st-maron", "St Maron's Day", "⛪", K, "fixed:02-09", "Lebanon (public holiday) and Maronite Catholics worldwide",
"""Maron was a 4th-century hermit who lived in the open air on a mountain near Cyrrhus in Syria and died around 410. His followers founded a monastery, and the Maronite Church that grew from it, an Eastern Catholic church in communion with Rome, became central to the identity of Lebanon's Christians after they took refuge in the Lebanese mountains. Lebanon's president is by convention always a Maronite.""",
"""Masses and a public holiday in Lebanon.""", tradition="Christian")

H("kalevala-day", "Kalevala Day (Finnish Culture Day)", "📜", C, "fixed:02-28", "Finland (official flag day)",
"""On 28 February 1835, the doctor Elias Lönnrot dated the preface of the first edition of the Kalevala, the epic he had compiled from folk poems he collected on long journeys through Karelia. The Kalevala, with its heroes Väinämöinen, Ilmarinen and Lemminkäinen and the magical Sampo, gave Finns a national epic at a time when they were under Russian rule, and inspired Sibelius, the painter Akseli Gallen-Kallela and even Tolkien, who learned Finnish to read it.""",
"""Flags, readings and Kalevala-themed school days.""", tradition="Finnish")

H("taiwan-228", "Peace Memorial Day (Taiwan, 228)", "🕊️", R, "fixed:02-28", "Taiwan",
"""On 27 February 1947, agents of Taiwan's Kuomintang government beat a widow selling untaxed cigarettes in Taipei, and an officer shot a bystander. Protests spread across the island the next day. The government sent troops from mainland China in March, and tens of thousands of Taiwanese were killed, including many of the island's educated elite. It began nearly four decades of martial law and "White Terror". The government apologised in 1995, and 28 February became a holiday in 1997.""",
"""Memorials at the 228 Peace Park in Taipei.""", tradition="Taiwanese")

H("kaziukas", "St Casimir's Day (Kaziuko mugė)", "🧺", C, "fixed:03-04", "Lithuania and Poland (especially Vilnius)",
"""Casimir (1458–1484) was a Polish-Lithuanian prince known for his piety, who died of tuberculosis at 25 and became Lithuania's patron saint. Since the early 17th century, a crafts fair has been held in Vilnius around his feast day, Kaziuko mugė. It is one of the biggest street fairs in the Baltics, with woodwork, wicker, honey and the famous verbos, palms woven from dried flowers.""",
"""The fair fills Vilnius old town on the nearest weekend.""", tradition="Lithuanian")

H("chakri-day", "Chakri Day (Thailand)", "🇹🇭", N, "fixed:04-06", "Thailand",
"""On 6 April 1782, General Chao Phraya Chakri became King Rama I, founding the Chakri dynasty, which still reigns in Thailand, and he moved the capital across the river to Bangkok. The day honours the dynasty's founding. King Maha Vajiralongkorn, crowned in 2019, is Rama X.""",
"""The king and royal family pay respects to statues of earlier kings.""", tradition="Thai")

H("juan-santamaria", "Juan Santamaría Day (Costa Rica)", "🇨🇷", N, "fixed:04-11", "Costa Rica",
"""On 11 April 1856, Costa Rican troops fought the army of William Walker, an American adventurer who had made himself president of Nicaragua and wanted to take over Central America and legalise slavery. According to the national story, Juan Santamaría, a young drummer boy, volunteered to set fire to the building where Walker's men were holed up in Rivas and was shot dead doing it. He is Costa Rica's national hero, and San José's international airport is named after him.""",
"""Parades in Alajuela, his home town.""", tradition="Costa Rican")

H("four-twenty", "4/20", "🌿", F, "fixed:04-20", "Cannabis culture, especially in North America",
"""The term "420" comes from a group of students at San Rafael High School in California in 1971, who called themselves the Waldos. They met at 4:20 pm by a statue to go searching for an abandoned cannabis crop they had heard about. They never found it, but "420" became their code word, and through friends connected to the Grateful Dead it spread into wider cannabis culture. The date 20 April (4/20 in American notation) became a day of rallies for legalisation.""",
"""Rallies and gatherings, at 4:20 pm.""", tradition="Pop culture")

H("dos-de-mayo", "Dos de Mayo (Madrid uprising)", "🇪🇸", R, "fixed:05-02", "Madrid, Spain",
"""On 2 May 1808, the people of Madrid rose against the French troops occupying the city, after rumours that Napoleon's soldiers were taking the last members of the Spanish royal family to France. The rebellion was crushed, and hundreds were executed the next day, the scene Francisco de Goya painted in The Third of May 1808. The uprising began the Peninsular War, which pinned down Napoleon's armies for six years.""",
"""A holiday in the Community of Madrid, with ceremonies and festivities in the Malasaña neighbourhood.""", tradition="Spanish")

H("mexican-mothers-day", "Día de las Madres (Mexico)", "🌹", C, "fixed:05-10", "Mexico, Guatemala, El Salvador",
"""Mexico celebrates mothers on a fixed date, 10 May, regardless of the weekday. The idea was promoted in 1922 by the journalist Rafael Alducin of the newspaper Excélsior, inspired by the American Mother's Day. Some historians link the push to conservative opposition to a feminist movement in Yucatán. It is one of the most important days in Mexico: restaurants are fully booked, and mariachis serenade mothers.""",
"""Early-morning serenades with 'Las Mañanitas', and school performances.""", tradition="Mexican")

H("turtle-day", "World Turtle Day", "🐢", F, "fixed:05-23", "Worldwide",
"""World Turtle Day was started in 2000 by American Tortoise Rescue, a turtle and tortoise rescue group in California, to raise awareness of turtles and their disappearing habitats. Turtles have been around for over 200 million years, since the time of the dinosaurs, and about half of all turtle species are threatened with extinction.""",
"""Turtle costumes and conservation events.""", tradition="Nature")

H("georgia-independence", "Independence Day (Georgia)", "🇬🇪", N, "fixed:05-26", "Georgia",
"""On 26 May 1918, as the Russian Empire collapsed, the Georgian National Council in Tbilisi declared the Democratic Republic of Georgia independent. The Red Army invaded in 1921, and Georgia became part of the Soviet Union, which had a Georgian, Joseph Stalin, as its leader. Georgia declared independence again on 9 April 1991.""",
"""A military parade and festivities in Tbilisi.""", tradition="Georgian")

H("sette-giugno", "Sette Giugno (Malta)", "🇲🇹", R, "fixed:06-07", "Malta",
"""On 7 June 1919, riots broke out in Valletta over the rising price of bread and British colonial rule. British soldiers fired into the crowd and killed four Maltese men. The events led Britain to grant Malta a constitution with self-government in 1921, and the day became one of Malta's five national days in 1989.""",
"""Ceremonies at the Sette Giugno monument in Valletta.""", tradition="Maltese")

H("santo-antonio", "Santo António (Lisbon's festival)", "🐟", K, "fixed:06-13", "Lisbon, Portugal; Padua, Italy; Brazil (as a matchmaker saint)",
"""Anthony of Padua was born in Lisbon in 1195 as Fernando Martins de Bulhões, became a Franciscan, and was famous for his preaching; legend says he once preached to the fish. He died near Padua on 13 June 1231 and was made a saint within a year. He is the patron saint of lost things and, in Portugal and Brazil, of marriages.

On the night of 12 June Lisbon throws its biggest party, the Santos Populares, with grilled sardines, parades of neighbourhood groups (marchas) down Avenida da Liberdade and mass weddings of poor couples sponsored by the city.""",
"""Sardines, basil pots with love poems, street parties in Alfama.""", tradition="Christian")

H("croatia-antifascist", "Anti-Fascist Struggle Day (Croatia)", "🇭🇷", R, "fixed:06-22", "Croatia",
"""On 22 June 1941, the first partisan unit in Croatia was formed in the Brezovica forest near Sisak to fight the Nazi German occupation and the fascist Ustaša regime. It was the beginning of the partisan resistance led by Josip Broz Tito that liberated Yugoslavia by 1945. The day is a public holiday in Croatia.""",
"""Ceremonies at Brezovica and partisan memorials.""", tradition="Croatian")

H("virgen-del-carmen", "Our Lady of Mount Carmel", "⛰️", K, "fixed:07-16", "Chile (public holiday), Peru, Bolivia, Colombia, Italy and fishing communities",
"""The feast is named after Mount Carmel in present-day Israel, where hermits settled in the 12th century and founded the Carmelite order. According to Carmelite tradition the Virgin Mary appeared to St Simon Stock in 1251 and gave him the brown scapular. Our Lady of Carmen became patroness of sailors, and of Chile, where independence leaders adopted her as patroness of the army in the 1810s.""",
"""Processions with dancing troupes, above all La Tirana in northern Chile, which draws hundreds of thousands of people.""", tradition="Christian")

H("pi-approximation-day", "Pi Approximation Day", "🥧", F, "fixed:07-22", "Maths fans worldwide",
"""22 July, written 22/7 in day-first format, is a fun approximation of π: 22 ÷ 7 = 3.142857..., which is closer to π (3.14159...) than 3.14 is. Archimedes proved in the 3rd century BC that π lies between 223/71 and 22/7. Pi Day on 14 March gets more attention, but fans of the day-month date format celebrate this one.""",
"""More pie.""", tradition="Science")

H("croatia-victory-day", "Victory Day (Croatia)", "🇭🇷", N, "fixed:08-05", "Croatia",
"""On 5 August 1995, the Croatian army retook the city of Knin during Operation Storm, ending the self-declared Serb republic of Krajina that had held about a fifth of Croatia's territory since 1991. Around 200,000 Croatian Serbs fled. Croatia celebrates it as Victory and Homeland Thanksgiving Day; Serbia marks it as a day of mourning.""",
"""Ceremonies in Knin and a public holiday.""", tradition="Croatian")

H("womens-equality-day", "Women's Equality Day (US)", "🗳️", R, "fixed:08-26", "United States",
"""On 26 August 1920, US Secretary of State Bainbridge Colby certified the 19th Amendment, which barred states from denying the vote on the basis of sex, after Tennessee became the 36th state to ratify it by one vote: 24-year-old legislator Harry Burn changed his vote after a letter from his mother told him to "be a good boy" and vote yes. Congress designated the day in 1971 at the request of Representative Bella Abzug.""",
"""Events about women's rights.""", tradition="American")

H("turkey-victory-day", "Victory Day (Turkey) / Day of the Disappeared", "🇹🇷", N, "fixed:08-30", "Turkey; worldwide (UN)",
"""On 30 August 1922, Turkish forces under Mustafa Kemal won the decisive Battle of Dumlupınar against the Greek army, the climax of the Greco-Turkish war. The Greek army withdrew from Anatolia, and the victory led to the Treaty of Lausanne and the republic.

30 August is also the UN's International Day of the Victims of Enforced Disappearances, adopted in 2010, for people abducted by states or their agents and never seen again, from Argentina's desaparecidos to Syria's prisons.""",
"""Military ceremonies in Turkey; vigils for the disappeared.""", tradition="Turkish / UN")

H("handwashing-day", "Global Handwashing Day", "🧼", I, "fixed:10-15", "Worldwide",
"""Global Handwashing Day was started in 2008 by the Global Handwashing Partnership. In 1847 the Hungarian doctor Ignaz Semmelweis showed in Vienna that doctors who washed their hands in chlorinated lime between autopsies and deliveries could cut deaths from childbed fever dramatically. His colleagues ridiculed him, and he died in an asylum in 1865, before germ theory proved him right.""",
"""Handwashing campaigns in schools.""", tradition="Health")

H("russia-unity-day", "Unity Day (Russia)", "🇷🇺", N, "fixed:11-04", "Russia",
"""In 1612, during the Time of Troubles, a militia led by the merchant Kuzma Minin and Prince Dmitry Pozharsky drove the Polish-Lithuanian garrison out of the Moscow Kremlin. The following year, Michael Romanov was elected tsar, founding the dynasty that ruled until 1917. Russia introduced the holiday in 2005, partly to replace the October Revolution anniversary on 7 November.""",
"""Official events; it has also become a day for nationalist marches.""", tradition="Russian")

H("green-march", "Green March Day (Morocco)", "🇲🇦", N, "fixed:11-06", "Morocco",
"""On 6 November 1975, about 350,000 unarmed Moroccans, carrying flags and Qurans, marched into Spanish Sahara at the call of King Hassan II to claim the territory as Moroccan. Spain, with Franco dying, agreed to withdraw and hand it to Morocco and Mauritania. The Polisario Front, backed by Algeria, fought for an independent Western Sahara; the territory's status remains disputed at the UN.""",
"""A royal speech and a public holiday.""", tradition="Moroccan")

H("world-hello-day", "World Hello Day / World Television Day", "👋", F, "fixed:11-21", "Worldwide",
"""World Hello Day was started in 1973 by two American brothers, Brian and Michael McCormack, in response to the Yom Kippur War: the idea was that greeting ten people in one day could be a small gesture for peace. The UN also marks 21 November as World Television Day, after the first World Television Forum held at the UN in 1996.""",
"""Say hello to ten people.""", tradition="Pop culture")
