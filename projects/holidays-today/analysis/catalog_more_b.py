"""Second batch: days of the year that the first batch left empty (July to December)."""
from catalog_base import H
N, I, R, C, F, K = "National day", "International day", "Remembrance", "Folk & cultural", "Fun & quirky", "Religious"

H("venezuela-algeria-independence", "Independence Day (Venezuela and Algeria)", "🇻🇪", N, "fixed:07-05", "Venezuela and Algeria",
"""Two countries share 5 July. On 5 July 1811, a congress in Caracas declared Venezuela independent from Spain, the first Spanish colony in South America to do so; full independence came only after Simón Bolívar's victory at Carabobo in 1821.

On 5 July 1962, Algeria became independent from France after a war of independence that began in 1954 and killed hundreds of thousands. The date was chosen to mark exactly 132 years since French troops took Algiers on 5 July 1830.""",
"""Military parades in Caracas, and flags and fireworks across Algeria.""", tradition="Venezuelan / Algerian")

H("nicaragua-revolution", "Liberation Day (Nicaragua)", "🇳🇮", N, "fixed:07-19", "Nicaragua",
"""On 19 July 1979, the Sandinista National Liberation Front (FSLN) entered Managua after the dictator Anastasio Somoza Debayle fled to Miami, ending the Somoza family's 43-year rule. The Sandinistas, named after the 1920s rebel Augusto César Sandino, then fought the US-backed Contra rebels through the 1980s. Their leader Daniel Ortega has been president again since 2007 and is accused of authoritarian rule.""",
"""A government rally in Managua.""", tradition="Nicaraguan")

H("belgium-national-day", "Belgian National Day", "🇧🇪", N, "fixed:07-21", "Belgium",
"""On 21 July 1831, Leopold of Saxe-Coburg took the oath as Leopold I, first King of the Belgians, a year after the Belgian Revolution broke the southern provinces away from the United Kingdom of the Netherlands. The revolution famously started on 25 August 1830 in Brussels during a performance of the opera La Muette de Portici, when an aria about love of the fatherland sent the audience into the streets.""",
"""A military parade in Brussels in front of the Royal Palace, and fireworks.""", tradition="Belgian")

H("egypt-revolution", "Revolution Day (Egypt)", "🇪🇬", N, "fixed:07-23", "Egypt",
"""On 23 July 1952, the Free Officers, a group of army officers led by Mohamed Naguib and Gamal Abdel Nasser, overthrew King Farouk in a nearly bloodless coup. Egypt became a republic in 1953. Nasser, president from 1956, nationalised the Suez Canal that year and became a hero of Arab nationalism and the non-aligned movement.""",
"""Concerts and a televised presidential speech.""", tradition="Egyptian")

H("bolivar-day", "Simón Bolívar's Birthday", "⚔️", N, "fixed:07-24", "Venezuela, Ecuador, Bolivia",
"""Simón Bolívar was born in Caracas on 24 July 1783 into a wealthy Creole family. "El Libertador" led the wars that freed Venezuela, Colombia, Ecuador, Peru and Bolivia, which is named after him, from Spain, and dreamed of a united Gran Colombia. The union fell apart and he died of tuberculosis in Santa Marta, Colombia, on 17 December 1830, on his way to exile. Venezuela's currency and many squares are named after him.""",
"""Wreaths at Bolívar statues and a holiday in Venezuela.""", tradition="Venezuelan")

H("santiago-day", "Feast of St James (Santiago)", "🐚", K, "fixed:07-25", "Galicia (Día de Galicia), Spain, and pilgrims on the Camino de Santiago",
"""James the Greater, one of the twelve apostles and brother of John, was beheaded in Jerusalem around AD 44, the first apostle to be martyred. According to medieval legend his body was carried by boat to Galicia, where a hermit found his tomb in the early 9th century, guided by a star, at a place later called Compostela. The cathedral built over it became one of medieval Christianity's three great pilgrimage destinations, and the Camino de Santiago draws hundreds of thousands of walkers a year. When the feast falls on a Sunday, it is a Holy Year.""",
"""Fireworks on the eve, the giant censer (botafumeiro) swinging in the cathedral, and Galician national day.""", tradition="Christian")

H("liberia-maldives-independence", "Independence Day (Liberia and the Maldives)", "🇱🇷", N, "fixed:07-26", "Liberia and the Maldives",
"""On 26 July 1847, Liberia declared independence, becoming Africa's first modern republic. It had been founded in 1822 by the American Colonization Society as a settlement for freed African Americans; their descendants, the Americo-Liberians, dominated the country for over a century.

On 26 July 1965, the Maldives became fully independent from Britain, which had held the islands as a protectorate since 1887. The Maldives is the world's lowest-lying country, with an average height of about 1.5 metres above sea level.""",
"""Parades in Monrovia, and celebrations in Malé.""", tradition="Liberian / Maldivian")

H("peru-independence", "Fiestas Patrias (Peru)", "🇵🇪", N, "fixed:07-28", "Peru (28 and 29 July)",
"""On 28 July 1821, General José de San Martín proclaimed Peru's independence from Spain in Lima's main square: "Peru is from this moment free and independent by the general will of the people and the justice of its cause, which God defends." Spain held on in the Andes until the Battle of Ayacucho in 1824. The president gives the annual address to the nation on 28 July, and 29 July honours the armed forces with a big parade.""",
"""Flags on every house (once required by law), parades, and anticuchos and pisco.""", days=2, tradition="Peruvian")

H("colombia-boyaca-ivory-coast", "Battle of Boyacá Day (Colombia) / Independence Day (Côte d'Ivoire)", "🇨🇴", N, "fixed:08-07", "Colombia and Côte d'Ivoire",
"""On 7 August 1819, Simón Bolívar's army, after an epic crossing of the Andes, defeated the Spanish royalist army at the bridge of Boyacá, opening the way to Bogotá and the independence of New Granada (modern Colombia). Colombian presidents are inaugurated on 7 August.

On 7 August 1960, Côte d'Ivoire became independent from France under Félix Houphouët-Boigny, who ruled until his death in 1993 and built a huge basilica in his home town of Yamoussoukro modelled on St Peter's.""",
"""A military parade in Bogotá; celebrations across Côte d'Ivoire.""", tradition="Colombian / Ivorian")

H("cat-day", "International Cat Day", "🐈", F, "fixed:08-08", "Worldwide (Japan: 22 February, Russia: 1 March)",
"""International Cat Day was created in 2002 by the International Fund for Animal Welfare and has been run since 2020 by International Cat Care. Cats have lived with humans for about 10,000 years, since wildcats were drawn to grain stores in the Fertile Crescent; in ancient Egypt they were sacred to the goddess Bastet. Japan has its own Cat Day on 22 February because 2-2-2 sounds like "nyan nyan nyan".""",
"""Cat pictures, on an even larger scale than the rest of the year.""", tradition="Internet")

H("ecuador-independence", "First Cry of Independence (Ecuador)", "🇪🇨", N, "fixed:08-10", "Ecuador",
"""On 10 August 1809, a group of citizens of Quito deposed the Spanish colonial president and set up a governing junta, one of the first independence movements in Spanish America. The Spanish retook the city, and most of the leaders were killed in 1810, but Quito became known as "Luz de América", the light of America. Ecuador gained independence for good after the Battle of Pichincha in 1822.""",
"""Parades in Quito and a public holiday.""", tradition="Ecuadorian")

H("humanitarian-day", "World Humanitarian Day", "🤝", I, "fixed:08-19", "Worldwide (UN)",
"""On 19 August 2003, a truck bomb exploded at the Canal Hotel in Baghdad, the UN headquarters in Iraq, killing 22 people, including the UN's Special Representative, Sérgio Vieira de Mello, a Brazilian diplomat who had led UN missions in East Timor and Kosovo. The UN made the anniversary World Humanitarian Day in 2008 to honour aid workers; hundreds are killed every year.""",
"""Tributes to aid workers killed on duty.""", tradition="UN")

H("st-stephen-hungary", "St Stephen's Day (Hungary)", "🇭🇺", N, "fixed:08-20", "Hungary",
"""Stephen I was Hungary's first king, crowned around 1000 or 1001 with a crown sent by the Pope, and he converted the Magyars to Christianity. He was canonised on 20 August 1083. The day became Hungary's main national holiday, called State Foundation Day. Under communism it was rebranded as Constitution Day and the day of the "new bread". His mummified right hand, the Holy Right, is carried in procession in Budapest.""",
"""Fireworks over the Danube in Budapest, the procession of the Holy Right, and the first bread from the new harvest.""", tradition="Hungarian")

H("slave-trade-remembrance", "International Day for the Remembrance of the Slave Trade and its Abolition", "⛓️", R, "fixed:08-23", "Worldwide (UNESCO)",
"""In the night of 22–23 August 1791, enslaved people in the French colony of Saint-Domingue began the uprising that became the Haitian Revolution and led to the first abolition of slavery by the enslaved themselves, and the independence of Haiti in 1804. UNESCO chose the date in 1998 to remember the transatlantic slave trade, in which about 12.5 million Africans were shipped to the Americas between the 16th and 19th centuries. Denmark-Norway, which held slave colonies in the Caribbean, was the first European state to ban the transatlantic slave trade, by a 1792 decree that took effect in 1803.""",
"""Commemorations at memorials and museums, and in Haiti.""", tradition="UNESCO")

H("uruguay-independence", "Independence Day (Uruguay)", "🇺🇾", N, "fixed:08-25", "Uruguay",
"""On 25 August 1825, an assembly in Florida, Uruguay, declared the Banda Oriental independent from the Brazilian Empire, which had annexed it, after an expedition of 33 exiles, the "Treinta y Tres Orientales", landed from Argentina. After a war between Brazil and Argentina, Britain brokered a treaty in 1828 that created Uruguay as an independent buffer state.""",
"""Flags, speeches and asado.""", tradition="Uruguayan")

H("moldova-independence", "Independence Day (Moldova)", "🇲🇩", N, "fixed:08-27", "Moldova",
"""On 27 August 1991, a week after the failed coup in Moscow, Moldova's parliament declared independence from the Soviet Union. The breakaway region of Transnistria, with Russian troops present, has been outside the government's control since a short war in 1992. Moldova became an EU candidate country in 2022.""",
"""Concerts and celebrations in Chișinău's central square.""", tradition="Moldovan")

H("nuclear-tests-day", "International Day against Nuclear Tests", "💥", I, "fixed:08-29", "Worldwide (UN), especially Kazakhstan",
"""On 29 August 1991, Kazakhstan's president Nursultan Nazarbayev closed the Semipalatinsk nuclear test site, where the Soviet Union had carried out 456 nuclear tests since 1949, the first one also on 29 August. Up to a million people in the region were exposed to radiation. The UN designated the day in 2009 at Kazakhstan's proposal. More than 2,000 nuclear tests have been carried out in the world since 1945.""",
"""Events calling for a test ban.""", tradition="UN")

H("uzbekistan-independence", "Independence Day (Uzbekistan) / Constitution Day (Slovakia)", "🇺🇿", N, "fixed:09-01", "Uzbekistan and Slovakia",
"""On 31 August 1991 the Supreme Council of Uzbekistan declared independence from the Soviet Union, and 1 September was proclaimed Independence Day. Islam Karimov, the Communist Party boss, ruled until his death in 2016.

Also on 1 September, in 1992, the Slovak parliament adopted the constitution of the Slovak Republic, three months before Czechoslovakia split.""",
"""Concerts in Tashkent's Independence Square; a public holiday in Slovakia.""", tradition="Uzbek / Slovak")

H("san-marino-founding", "Feast of St Marinus (San Marino)", "🇸🇲", N, "fixed:09-03", "San Marino",
"""According to tradition, Marinus, a Christian stonemason from the island of Rab in what is now Croatia, fled persecution under Emperor Diocletian and founded a small community on Mount Titano on 3 September 301. San Marino claims to be the world's oldest surviving sovereign state and constitutional republic; its statutes date from 1600. It is run by two Captains Regent who serve six-month terms.""",
"""Crossbow contests in medieval costume, and a public holiday.""", tradition="Sammarinese")

H("charity-day", "International Day of Charity", "💝", I, "fixed:09-05", "Worldwide (UN)",
"""The UN chose 5 September in 2012, the anniversary of the death of Mother Teresa in Kolkata in 1997. Born Anjezë Gonxhe Bojaxhiu in Skopje in 1910, she founded the Missionaries of Charity in 1950 to care for the dying and destitute, and won the Nobel Peace Prize in 1979. She was declared a saint in 2016, though she was also criticised for the conditions in her homes for the dying.""",
"""Volunteering and fundraising.""", tradition="UN")

H("eswatini-independence", "Independence Day (Eswatini)", "🇸🇿", N, "fixed:09-06", "Eswatini",
"""Swaziland became independent from Britain on 6 September 1968 under King Sobhuza II, who reigned for nearly 83 years (1899–1982), one of the longest reigns ever recorded. On the 50th anniversary in 2018, his son King Mswati III renamed the country Eswatini, "land of the Swazis". It is one of the last absolute monarchies in the world.""",
"""Celebrations at the national stadium, with traditional dance.""", tradition="Swazi")

H("tajikistan-independence", "Independence Day (Tajikistan)", "🇹🇯", N, "fixed:09-09", "Tajikistan",
"""Tajikistan declared independence from the Soviet Union on 9 September 1991. Within a year a civil war broke out between the government and an opposition alliance of Islamists and democrats; it killed tens of thousands before a peace deal in 1997. Emomali Rahmon has been president since 1994.""",
"""Parades and concerts in Dushanbe.""", tradition="Tajik")

H("suicide-prevention-day", "World Suicide Prevention Day", "🧡", I, "fixed:09-10", "Worldwide",
"""The International Association for Suicide Prevention set up the day in 2003, together with the WHO. Its message is that suicide can be prevented and that talking about it saves lives. In Denmark, help is available day and night from Livslinien (70 201 201); most countries have similar helplines.""",
"""Candles at 8 pm, and campaigns encouraging people to reach out.""", tradition="Health")

H("diada-911", "La Diada (Catalonia) / 9/11 remembrance", "🕯️", R, "fixed:09-11", "Catalonia; United States (Patriot Day)",
"""11 September is two remembrance days. In Catalonia, La Diada marks the fall of Barcelona on 11 September 1714 to the Bourbon army of Philip V after a 14-month siege in the War of the Spanish Succession; Catalonia then lost its institutions. Since 2012 it has been the day of huge independence marches.

In the US, it marks the attacks of 11 September 2001, when al-Qaeda terrorists hijacked four airliners and flew two into the World Trade Center in New York and one into the Pentagon; the fourth crashed in Pennsylvania after passengers fought back. 2,977 people were killed.""",
"""In Barcelona, flowers at the monument to Rafael Casanova and big marches. In New York, the names of the dead are read at Ground Zero and two beams of light shine into the sky.""", tradition="Catalan / American")

H("central-america-independence", "Independence Day (Central America)", "🇨🇷", N, "fixed:09-15", "Costa Rica, El Salvador, Guatemala, Honduras, Nicaragua",
"""On 15 September 1821, the leaders of the Captaincy General of Guatemala, which covered most of Central America, signed the Act of Independence from Spain in Guatemala City. The region briefly joined Mexico, then formed the Federal Republic of Central America (1823–1841), which broke up into the five present-day states. 15 September is also the UN's International Day of Democracy.""",
"""A torch relay (the Antorcha de la Independencia) run by students from Guatemala to Costa Rica in the days before, and school parades with marching bands.""", tradition="Central American")

H("constitution-day-us", "Constitution Day (US)", "📜", N, "fixed:09-17", "United States",
"""On 17 September 1787, 39 delegates at the Constitutional Convention in Philadelphia signed the US Constitution, after four months of secret debate. Benjamin Franklin, at 81 the oldest delegate, said he had wondered whether the sun painted on the back of George Washington's chair was rising or setting, and now knew it was rising. It is the oldest written national constitution still in force, though San Marino's statutes are older.""",
"""Schools that get federal funding must teach about the Constitution.""", tradition="American")

H("languages-day", "European Day of Languages", "🗣️", I, "fixed:09-26", "Europe (Council of Europe)",
"""The Council of Europe and the EU held the European Year of Languages in 2001, and the Council made 26 September a yearly European Day of Languages. There are about 225 indigenous languages in Europe and 24 official EU languages. Danish is one of the three mainland Scandinavian languages that are largely mutually intelligible, at least on paper; Swedes and Norwegians often say spoken Danish is the hardest of the three.""",
"""Language taster sessions, quizzes and events in schools.""", tradition="Europe")

H("st-wenceslas", "St Wenceslas Day (Czech Statehood Day)", "🇨🇿", N, "fixed:09-28", "Czech Republic",
"""Wenceslas (Václav) was Duke of Bohemia, murdered on 28 September 935 (or 929) by his brother Boleslaus on the way to church in Stará Boleslav. He became the patron saint of the Czech lands, and the 19th-century English carol "Good King Wenceslas" made him famous worldwide. Legend says an army of knights sleeps under Blaník mountain, waiting for Wenceslas to lead them when the nation is in mortal danger. His statue on Wenceslas Square in Prague was the rallying point of the 1989 Velvet Revolution.""",
"""Pilgrimages to Stará Boleslav and a public holiday.""", tradition="Czech")

H("translation-day", "International Translation Day / Botswana Day", "🌍", I, "fixed:09-30", "Worldwide (UN); Botswana",
"""30 September is the feast of St Jerome, who died in 420 and translated most of the Bible into Latin, the Vulgate, which was the standard Bible of the Western church for over a thousand years. He is the patron saint of translators. The International Federation of Translators, founded in 1953, started celebrating the day in 1991, and the UN made it official in 2017.

It is also Botswana's independence day: Bechuanaland became independent from Britain on 30 September 1966 as Botswana, then one of the poorest countries in the world; diamonds discovered a year later helped make it one of Africa's success stories.""",
"""Events celebrating translators and interpreters; parades in Gaborone.""", tradition="UN / Botswana")

H("poverty-eradication-day", "International Day for the Eradication of Poverty", "🍞", I, "fixed:10-17", "Worldwide (UN)",
"""On 17 October 1987, about 100,000 people gathered on the Trocadéro in Paris, where the Universal Declaration of Human Rights had been signed in 1948, at the call of Father Joseph Wresinski, founder of the anti-poverty movement ATD Fourth World. A stone was unveiled there with the words "Wherever men and women are condemned to live in extreme poverty, human rights are violated." The UN recognised the day in 1992. About 700 million people live in extreme poverty, on less than 2.15 dollars a day.""",
"""Gatherings at replicas of the commemorative stone around the world.""", tradition="UN")

H("mashujaa-day", "Mashujaa Day (Kenya)", "🇰🇪", N, "fixed:10-20", "Kenya",
"""On 20 October 1952, the British colonial government declared a state of emergency in Kenya to crush the Mau Mau uprising and arrested Jomo Kenyatta and other independence leaders. The day was long called Kenyatta Day; in 2010 it was renamed Mashujaa Day, "Heroes' Day", to honour everyone who fought for independence. In 2013 Britain agreed to pay compensation to more than 5,000 Kenyans tortured in the detention camps.""",
"""A national celebration in a different county each year, with a presidential speech.""", tradition="Kenyan")

H("austria-national-day", "Austrian National Day", "🇦🇹", N, "fixed:10-26", "Austria",
"""On 26 October 1955, a day after the last Allied occupation troops left, Austria's parliament passed the Declaration of Neutrality, promising never to join a military alliance or allow foreign bases. It was the condition the Soviet Union had set in the State Treaty of May 1955 to end the four-power occupation of Austria that had lasted since 1945.""",
"""The army displays its equipment on Heldenplatz in Vienna, and museums are free.""", tradition="Austrian")

H("japan-culture-day", "Culture Day (Japan) / Panama Separation Day", "🎨", N, "fixed:11-03", "Japan; Panama",
"""In Japan, 3 November was the birthday of Emperor Meiji, who opened Japan to the world after 1868. On that date in 1946 Japan's postwar constitution, renouncing war, was proclaimed, and in 1948 the day became Culture Day. The emperor awards the Order of Culture to artists and scientists.

On 3 November 1903, Panama declared its separation from Colombia with the backing of the United States, which recognised it within days and signed the treaty that let it build the Panama Canal.""",
"""Art exhibitions, school culture festivals and award ceremonies in Japan; flags and parades in Panama.""", tradition="Japanese / Panamanian")

H("october-revolution", "October Revolution anniversary", "🚩", "Historical", "fixed:11-07", "Former Soviet countries (still an official day in Belarus); Communist parties",
"""On 25 October 1917 in the Julian calendar Russia still used, which is 7 November in ours, the Bolsheviks led by Lenin and Trotsky seized power in Petrograd, storming the Winter Palace and arresting the Provisional Government. It led to civil war and the founding of the Soviet Union in 1922. For 70 years the anniversary was the Soviet Union's main holiday, with a huge parade on Red Square. Russia dropped it in 2005, replacing it with Unity Day on 4 November.""",
"""In Belarus a public holiday; elsewhere rallies by Communist parties.""", tradition="Soviet")

H("berlin-wall-fall", "Fall of the Berlin Wall", "🧱", R, "fixed:11-09", "Germany and Europe",
"""On the evening of 9 November 1989, East German spokesman Günter Schabowski, asked at a live press conference when new rules allowing citizens to travel would take effect, shuffled his notes and said: "As far as I know... immediately, without delay." Crowds rushed to the border crossings, and at Bornholmer Strasse the overwhelmed guards opened the gates around 11:30 pm. People climbed on the Wall and started chipping pieces off it. Germany reunited less than a year later.

9 November is a charged date in German history: it is also the date of the 1918 proclamation of the republic, Hitler's failed 1923 putsch and the 1938 Kristallnacht pogrom.""",
"""Commemorations at the Berlin Wall Memorial on Bernauer Strasse.""", tradition="German")

H("diabetes-day", "World Diabetes Day", "🩸", I, "fixed:11-14", "Worldwide (UN)",
"""14 November is the birthday of Frederick Banting (1891–1941), who with Charles Best discovered insulin in Toronto in 1921. The first patient, 14-year-old Leonard Thompson, was treated in January 1922 and survived. Banting and John Macleod won the 1923 Nobel Prize. The International Diabetes Federation and the WHO created the day in 1991; Danish company Novo Nordisk, founded on insulin, is one of the world's largest makers. About 1 in 9 adults in the world has diabetes.""",
"""Landmarks lit in blue, and free blood-sugar tests.""", tradition="Health")

H("tolerance-day", "International Day for Tolerance", "🕊️", I, "fixed:11-16", "Worldwide (UNESCO)",
"""On 16 November 1995, UNESCO's member states adopted the Declaration of Principles on Tolerance, in a year marked by the Srebrenica massacre and the aftermath of the Rwandan genocide. The UN made the day official in 1996. It also marks the anniversary of UNESCO's founding constitution, signed on 16 November 1945.""",
"""UNESCO prizes and school activities.""", tradition="UNESCO")

H("students-day", "International Students' Day", "🎓", R, "fixed:11-17", "Worldwide; Czechia and Slovakia (Struggle for Freedom and Democracy Day)",
"""On 17 November 1939, after student protests in Prague against the Nazi occupation, the Germans stormed Czech universities, executed nine student leaders, sent about 1,200 students to concentration camps and closed all Czech universities. Exiled students in London made the date International Students' Day in 1941.

Exactly 50 years later, on 17 November 1989, a student march in Prague to mark the anniversary was attacked by riot police. Outrage started the Velvet Revolution, which ended Communist rule in Czechoslovakia within six weeks.""",
"""Candles and flowers on Národní třída in Prague, and student events worldwide.""", tradition="Czech / Slovak")

H("latvia-independence", "Proclamation Day (Latvia)", "🇱🇻", N, "fixed:11-18", "Latvia",
"""On 18 November 1918, the People's Council of Latvia proclaimed an independent Republic of Latvia in the National Theatre in Riga, a week after the First World War ended. Latvia won its war of independence in 1920, lost its independence to Soviet occupation in 1940, and restored it in 1990–1991. The flag, carmine red with a white stripe, is said to go back to a 13th-century chronicle about a wounded chieftain wrapped in a white sheet.""",
"""Lighting candles along the Daugava embankment in Riga, a parade and fireworks.""", tradition="Latvian")

H("lebanon-independence", "Independence Day (Lebanon)", "🇱🇧", N, "fixed:11-22", "Lebanon",
"""In November 1943, the French authorities, who held Lebanon under a League of Nations mandate, arrested the new president Bechara El Khoury, prime minister Riad Al Solh and other ministers after parliament removed French privileges from the constitution. Mass protests and international pressure forced France to free them on 22 November 1943, which Lebanon celebrates as its independence. The last French troops left in 1946.""",
"""A military parade in Beirut.""", tradition="Lebanese")

H("labour-thanksgiving-japan", "Labour Thanksgiving Day (Japan)", "🌾", N, "fixed:11-23", "Japan",
"""Labour Thanksgiving Day (Kinrō Kansha no Hi) was created in 1948 under the US occupation to replace Niinamesai, an ancient imperial harvest festival on which the emperor offers the first rice of the year to the gods and tastes it himself. The emperor still performs Niinamesai privately on the same night. The holiday became a day to thank workers and celebrate production.""",
"""Children make thank-you cards for police officers and firefighters, and the emperor's private harvest rite.""", tradition="Japanese")

H("albania-flag-day", "Flag Day (Albania)", "🇦🇱", N, "fixed:11-28", "Albania, Kosovo's Albanians, and the Albanian diaspora",
"""On 28 November 1912, during the First Balkan War, Ismail Qemali raised the red flag with the black double-headed eagle in Vlorë and proclaimed Albania's independence from the Ottoman Empire. The date was chosen because it was the anniversary of the day in 1443 when the national hero Skanderbeg raised the same flag over Krujë at the start of his 25-year revolt against the Ottomans.

Panama celebrates its independence from Spain (1821) on the same date, and Mauritania became independent from France on 28 November 1960.""",
"""Flags everywhere and big gatherings in Tirana, Vlorë and Pristina.""", tradition="Albanian")

H("st-barbara", "St Barbara's Day", "🌸", K, "fixed:12-04", "Germany, Austria, Czechia, Poland, Lebanon; miners, artillerymen and firefighters",
"""According to legend, Barbara was a young Christian woman in the 3rd century whose pagan father locked her in a tower and, when she refused to give up her faith, beheaded her himself; he was then struck dead by lightning. That made her the patron saint of everyone who works with explosions and fire: miners, artillery and firefighters. Historians doubt she existed, and the Catholic Church removed her feast from the universal calendar in 1969.

In German-speaking countries, people cut cherry branches (Barbarazweige) on her day and put them in water; if they flower by Christmas Eve, it means luck in the coming year.""",
"""Cherry branches in a vase, miners' parades, and in Lebanon, a Halloween-like dress-up evening.""", tradition="Christian")

H("aviation-day", "International Civil Aviation Day", "🛫", I, "fixed:12-07", "Worldwide (UN)",
"""On 7 December 1944, 52 countries signed the Convention on International Civil Aviation in Chicago, which created the International Civil Aviation Organization (ICAO) and the basic rules for international flights. Denmark was among the signatories. The UN marked the day officially from 1996.

The same date is remembered in the US for Japan's attack on Pearl Harbor in 1941, "a date which will live in infamy", in Roosevelt's words.""",
"""Aviation events; in the US, Pearl Harbor Remembrance Day.""", tradition="UN")

H("anti-corruption-day", "International Anti-Corruption Day / Tanzania Independence", "🧾", I, "fixed:12-09", "Worldwide (UN); Tanzania",
"""On 9 December 2003, the UN Convention against Corruption opened for signature in Mérida, Mexico, and the UN made the date International Anti-Corruption Day. Denmark tops Transparency International's Corruption Perceptions Index, usually ranked the least corrupt country in the world.

The same date is Independence Day in Tanzania: Tanganyika became independent from Britain on 9 December 1961, under Julius Nyerere, a teacher known as "Mwalimu".""",
"""Anti-corruption campaigns; parades in Tanzania.""", tradition="UN / Tanzanian")
