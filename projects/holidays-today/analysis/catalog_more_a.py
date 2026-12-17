"""Second batch: days of the year that the first batch left empty (January to June)."""
from catalog_base import H
N, I, R, C, F, K = "National day", "International day", "Remembrance", "Folk & cultural", "Fun & quirky", "Religious"

H("myanmar-independence", "Independence Day (Myanmar)", "🇲🇲", N, "fixed:01-04", "Myanmar",
"""Burma became independent from Britain at 4:20 am on 4 January 1948, an hour chosen by astrologers as the most auspicious. The independence leader Aung San, father of Aung San Suu Kyi, did not live to see it: he and six members of his cabinet were assassinated in July 1947. Burma chose not to join the Commonwealth, unlike most former British colonies. The country was renamed Myanmar by its military government in 1989.""",
"""Flag raising, sports and traditional games, and in recent years a muted day under military rule.""", tradition="Burmese")

H("twelfth-night", "Twelfth Night", "👑", C, "fixed:01-05", "England, Ireland and the Christian world (the eve of Epiphany)",
"""Twelfth Night is the evening before Epiphany, the end of the Twelve Days of Christmas. In Tudor England it was the last and wildest party of the season, with a cake containing a hidden bean: whoever found it became the Lord of Misrule or King of the Bean and ruled the festivities, a custom that echoed Roman Saturnalia. Shakespeare's comedy Twelfth Night, or What You Will was probably written to be performed at this feast, around 1601.

In English tradition this is when decorations come down; leaving them up longer was said to bring bad luck.""",
"""Taking down the Christmas decorations, wassailing apple trees in the West Country, and in some places a Twelfth Night cake.""", tradition="Christian")

H("panama-martyrs", "Martyrs' Day (Panama)", "🇵🇦", R, "fixed:01-09", "Panama",
"""On 9 January 1964 about 200 Panamanian students marched into the US-controlled Panama Canal Zone to raise their country's flag beside the American one at Balboa High School, under an agreement that both flags should fly together. A scuffle with American students and Zone police tore the Panamanian flag, and several days of riots followed. About 20 Panamanians and 4 US soldiers died.

The events led Panama to break diplomatic relations with the US briefly and started negotiations that ended with the 1977 Torrijos–Carter Treaties, which handed the canal to Panama on 31 December 1999.""",
"""A day of mourning, with ceremonies at the Bridge of the Americas and the Legislative Palace.""", tradition="Panamanian")

H("zanzibar-revolution", "Zanzibar Revolution Day", "🇹🇿", N, "fixed:01-12", "Tanzania (Zanzibar)",
"""On 12 January 1964, a month after Zanzibar became independent from Britain as a constitutional sultanate, African revolutionaries led by John Okello overthrew the Sultan and the Arab-dominated government. Thousands of Arab and South Asian civilians were killed. Three months later Zanzibar united with mainland Tanganyika to form Tanzania, on 26 April 1964.""",
"""Parades and speeches in Zanzibar.""", tradition="Tanzanian")

H("tjugondag-knut", "Tjugondag Knut (St Knut's Day)", "🎄", C, "fixed:01-13", "Sweden and Finland",
"""Tjugondag Knut means "Knut's twentieth day", the 20th day after Christmas, and in Sweden it ends the Christmas season. The day honours Knud Lavard, a Danish duke murdered in 1131, whose feast was originally 7 January. The Swedes kept the name when the feast moved to 13 January in the 1680s, and the saying goes that "Tjugondag Knut dances Christmas out".

It is when Swedes "plunder" the Christmas tree (julgransplundring): children dance around it one last time, eat the edible decorations, and then the tree is thrown out, sometimes literally out of the window.""",
"""Christmas tree plundering parties, and dry trees in the street. IKEA once ran ads showing people throwing trees out of windows.""", tradition="Swedish")

H("old-new-year", "Old New Year", "🎆", C, "fixed:01-14", "Russia, Ukraine, Belarus, Serbia, Montenegro, North Macedonia, Georgia, and Swiss Appenzell (Alter Silvester, 13 January)",
"""Old New Year is New Year's Day in the Julian calendar, which runs 13 days behind the Gregorian. Russia switched to the Gregorian calendar only in 1918, after the revolution, but the Orthodox Church kept the old one, so people simply kept celebrating both. Since Orthodox Christmas is on 7 January, the Gregorian New Year falls during the Nativity fast, and Old New Year gives a second chance to celebrate after Christmas with a clean conscience.

In the Swiss canton of Appenzell, Silvesterchläuse in huge headdresses and bells go from farm to farm on 13 January, the old Silvester.""",
"""A second round of New Year dinners, and fireworks in Serbia.""", tradition="Orthodox")

H("wikipedia-day", "Wikipedia Day", "📖", F, "fixed:01-15", "Wikipedians worldwide",
"""Wikipedia went online on 15 January 2001, started by Jimmy Wales and Larry Sanger as a side project to Nupedia, a slow, expert-written encyclopedia. The idea was a wiki that anyone could edit. Within a few weeks Wikipedia had more articles than Nupedia had produced in a year. English Wikipedia passed 6 million articles in 2020, and the project exists in over 300 languages, including a Danish edition with hundreds of thousands of articles.""",
"""Edit-a-thons and birthday meetups.""", tradition="Internet")

H("st-anthony-animals", "St Anthony's Day (blessing of the animals)", "🐖", K, "fixed:01-17", "Spain, Italy, Mexico and much of the Catholic world",
"""Anthony the Great (about 251–356) was an Egyptian Christian who gave away his wealth and lived as a hermit in the desert for decades. He is seen as the founder of Christian monasticism. The order of the Hospital Brothers of St Anthony, founded in France around 1095, kept pigs that were allowed to roam the streets with bells around their necks, so Anthony became patron saint of pigs, and later of all domestic animals.

On his feast day, people bring their pets and livestock to church to be blessed. In Spain, bonfires are lit on the eve (the Sant Antoni fires on Mallorca are famous).""",
"""Blessing of animals in Madrid's San Antón church and across Latin America, and bonfires and devils on Mallorca.""", tradition="Christian")

H("grandparents-poland", "Grandmother's and Grandfather's Day (Poland)", "👵", C, "fixed:01-21", "Poland (21 and 22 January)",
"""Poland celebrates Dzień Babci, Grandmother's Day, on 21 January and Dzień Dziadka, Grandfather's Day, the next day. Grandmother's Day was popularised in 1964 by the magazine Kobieta i Życie and the actress Mira Zimińska-Sygietyńska; Grandfather's Day followed a year later.

Polish grandparents often play a big role in raising children, and the days are taken seriously: kindergartens and schools stage performances for grandparents.""",
"""School and kindergarten shows, cards, flowers and visits.""", days=2, tradition="Polish")

H("ukraine-unity-day", "Day of Unity of Ukraine", "🇺🇦", N, "fixed:01-22", "Ukraine",
"""On 22 January 1919 in Kyiv's St Sophia Square, the Ukrainian People's Republic and the West Ukrainian People's Republic signed the Unification Act, the Act Zluky, joining Ukrainian lands that had been split between the Russian and Austro-Hungarian empires. The union fell apart within months in the wars that followed.

On 21 January 1990, more than 300,000 people formed a human chain from Kyiv to Lviv and Ivano-Frankivsk to mark the anniversary, one of the big protests before independence in 1991.""",
"""Human chains across bridges in Kyiv and other cities.""", tradition="Ukrainian")

H("data-privacy-day", "Data Privacy Day", "🔒", I, "fixed:01-28", "Europe (Data Protection Day), US, Canada and others",
"""On 28 January 1981 the Council of Europe opened Convention 108 for signature, the first binding international treaty on protecting personal data. The Council of Europe launched Data Protection Day in 2007, and the US and Canada followed as Data Privacy Day in 2008. The EU's General Data Protection Regulation (GDPR), in force since 2018, built on the convention.""",
"""Talks about privacy, and a good day to check your cookie settings.""", tradition="Tech")

H("gandhi-martyrs-day", "Martyrs' Day (Gandhi's death)", "🕊️", R, "fixed:01-30", "India",
"""On 30 January 1948, Mahatma Gandhi was shot three times at close range by Nathuram Godse, a Hindu nationalist, as he walked to an evening prayer meeting at Birla House in New Delhi. He was 78. Godse blamed Gandhi for the partition of India and for being too accommodating to Muslims. Gandhi's death came five months after independence, during the violence of Partition, and Nehru told the nation, "The light has gone out of our lives".""",
"""Two minutes of silence at 11 am across India, and the president and prime minister lay wreaths at Raj Ghat, where Gandhi was cremated.""", tradition="Indian")

H("nauru-independence", "Independence Day (Nauru)", "🇳🇷", N, "fixed:01-31", "Nauru",
"""Nauru, a 21-square-kilometre island in the Pacific, became independent on 31 January 1968 from a joint trusteeship of Australia, New Zealand and Britain. It is the world's smallest republic. The date was chosen to mark the return of the Nauruan people from the island of Chuuk on 31 January 1946, where the Japanese had deported them during the Second World War.

Its phosphate deposits, made from ancient seabird droppings, briefly made Nauruans among the richest people per head in the world in the 1970s, but mining left about 80% of the island a barren moonscape.""",
"""Ceremonies, sports and fishing contests.""", tradition="Nauruan")

H("grenada-independence", "Independence Day (Grenada)", "🇬🇩", N, "fixed:02-07", "Grenada",
"""Grenada became independent from Britain on 7 February 1974 under Prime Minister Eric Gairy, amid strikes and protests. In 1979 the New Jewel Movement under Maurice Bishop took power in a coup; internal conflict led to Bishop's murder in October 1983 and a US-led invasion days later. Grenada is known as the "Spice Isle" for its nutmeg, which appears on its flag.""",
"""Parades at the national stadium in St George's.""", tradition="Grenadian")

H("lithuania-statehood", "Day of Restoration of the State of Lithuania", "🇱🇹", N, "fixed:02-16", "Lithuania",
"""On 16 February 1918, the Council of Lithuania, 20 men meeting in Vilnius, signed the Act of Independence, restoring a Lithuanian state for the first time since the Polish-Lithuanian Commonwealth was carved up in 1795. The original document was lost for decades until a historian found it in a German diplomatic archive in Berlin in 2017.

Lithuania also celebrates 11 March 1990, when it became the first Soviet republic to declare independence, and 6 July, the coronation of its only king, Mindaugas, in 1253.""",
"""Flags, the relay of the national flag, and concerts in Vilnius.""", tradition="Lithuanian")

H("kosovo-independence", "Independence Day (Kosovo)", "🇽🇰", N, "fixed:02-17", "Kosovo",
"""On 17 February 2008, Kosovo's parliament declared independence from Serbia, nine years after NATO's bombing campaign ended the Kosovo War and put the territory under UN administration. About 100 countries, including Denmark and the US, recognise it; Serbia, Russia, China and several EU members, including Spain, do not. In 2010 the International Court of Justice gave an advisory opinion that the declaration did not violate international law.""",
"""Celebrations around the 'NEWBORN' monument in Pristina, which is repainted every year.""", tradition="Kosovar")

H("gambia-independence", "Independence Day (The Gambia)", "🇬🇲", N, "fixed:02-18", "The Gambia",
"""The Gambia, a thin strip of land along the Gambia River surrounded by Senegal, became independent from Britain on 18 February 1965. Its odd shape traces back to the colonial borders between British and French territories, said to be drawn according to the range of British gunboats on the river. Dawda Jawara led the country until a 1994 coup.""",
"""Parades in Banjul, and celebrations of Gambian music and culture.""", tradition="Gambian")

H("social-justice-day", "World Day of Social Justice", "⚖️", I, "fixed:02-20", "Worldwide (UN)",
"""The UN General Assembly proclaimed 20 February as World Day of Social Justice in 2007, building on the 1995 World Summit for Social Development in Copenhagen, where governments committed to fighting poverty and promoting full employment. In 2008 the International Labour Organization adopted its Declaration on Social Justice for a Fair Globalization.""",
"""Events on decent work, poverty and inequality.""", tradition="UN")

H("saudi-founding-day", "Founding Day (Saudi Arabia)", "🇸🇦", N, "fixed:02-22", "Saudi Arabia",
"""Founding Day marks the start of Imam Muhammad bin Saud's reign in Diriyah in 1727, which Saudi Arabia counts as the founding of the first Saudi state. That state was destroyed by Ottoman-Egyptian forces in 1818, and a second Saudi state rose and fell in the 19th century, before King Abdulaziz founded the current kingdom. King Salman created the holiday by decree in 2022, partly to put the state's origins before its 18th-century alliance with the cleric Muhammad ibn Abd al-Wahhab.""",
"""Traditional dress, the ardah sword dance, and heritage events in Diriyah.""", tradition="Saudi")

H("defender-day", "Defender of the Fatherland Day", "🎖️", N, "fixed:02-23", "Russia, Belarus, Kyrgyzstan, Tajikistan",
"""The day began as Red Army Day, marking the mass recruitment for the new Red Army in February 1918, when the Bolsheviks faced the German advance. It was renamed Soviet Army and Navy Day after the war, and Defender of the Fatherland Day in 1993. In practice it has become a "men's day", the counterpart to Women's Day on 8 March: men and boys get small gifts like socks, razors or aftershave from colleagues and classmates.""",
"""Gifts for men, military events, and a public holiday in Russia.""", tradition="Russian")

H("brunei-national-day", "National Day (Brunei)", "🇧🇳", N, "fixed:02-23", "Brunei",
"""Brunei became fully independent from Britain on 1 January 1984, but the national day is celebrated on 23 February, to avoid clashing with New Year and the Lunar New Year and to give time for preparation. The Sultanate, ruled by the same dynasty for six centuries, was once a powerful empire covering much of Borneo. Sultan Hassanal Bolkiah, on the throne since 1967, is one of the world's longest-reigning monarchs.""",
"""A big parade and mass displays in Bandar Seri Begawan in front of the sultan.""", tradition="Bruneian")

H("kuwait-national-day", "National Day and Liberation Day (Kuwait)", "🇰🇼", N, "fixed:02-25", "Kuwait (25 and 26 February)",
"""Kuwait's National Day on 25 February marks the accession of Sheikh Abdullah Al-Salim Al-Sabah in 1950, under whom Kuwait became independent from Britain in 1961. The next day, 26 February, is Liberation Day: in 1991, a US-led coalition drove out the Iraqi army that Saddam Hussein had sent to invade and annex Kuwait in August 1990. As they retreated, Iraqi troops set fire to more than 600 oil wells; the last was put out in November 1991.""",
"""Water-balloon fights in the streets (some years banned), flags, and fireworks over the Kuwait Towers.""", days=2, tradition="Kuwaiti")

H("dominican-independence", "Independence Day (Dominican Republic)", "🇩🇴", N, "fixed:02-27", "Dominican Republic",
"""On 27 February 1844, a secret society called La Trinitaria, founded by Juan Pablo Duarte, declared the eastern part of the island of Hispaniola independent from Haiti, which had ruled it since 1822. Unusually, the Dominican Republic celebrates independence from a neighbour rather than from a European power; it also marks Restoration Day on 16 August, when its war against renewed Spanish rule began in 1863.""",
"""Military parades on the Malecón in Santo Domingo, and the end of carnival season.""", tradition="Dominican")

H("rare-disease-day", "Rare Disease Day", "🦓", I, "fn:rare_disease", "Worldwide (last day of February)",
"""Rare Disease Day was launched in 2008 by EURORDIS, the European rare disease alliance, on 29 February, a rare day. In other years it is held on 28 February. In the EU a disease is rare if it affects fewer than 1 in 2,000 people, but there are more than 6,000 rare diseases, so together they affect around 300 million people worldwide. The zebra is the symbol, from the medical saying "when you hear hoofbeats, think horses, not zebras".""",
"""Awareness campaigns and landmarks lit up in the campaign colours.""", tradition="Health")

H("adwa-victory", "Adwa Victory Day", "🇪🇹", N, "fixed:03-02", "Ethiopia",
"""On 1 March 1896 (23 Yekatit in the Ethiopian calendar, which is 2 March in most years), Emperor Menelik II's army defeated an invading Italian force at Adwa in northern Ethiopia. About 100,000 Ethiopians, including forces led by Empress Taytu, crushed an army of about 17,000 Italian and Eritrean soldiers. Italy had to recognise Ethiopia's independence. It was the biggest defeat of a European colonial army in Africa, and Ethiopia became a symbol of African independence; its green, yellow and red colours were adopted by many African states.""",
"""Celebrations in Adwa and Addis Ababa, with people in period costume.""", tradition="Ethiopian")

H("tibetan-uprising-day", "Tibetan Uprising Day", "🏔️", R, "fixed:03-10", "Tibetans in exile and supporters worldwide",
"""On 10 March 1959, thousands of Tibetans surrounded the Norbulingka palace in Lhasa to protect the Dalai Lama, fearing that an invitation to a Chinese army theatre show was a plan to arrest him. China had taken control of Tibet in 1950. A week later the Dalai Lama fled across the Himalayas to India, and the Chinese army crushed the uprising, killing thousands. He has led a government in exile from Dharamshala since.""",
"""Protests in Dharamshala, Delhi and outside Chinese embassies, and Tibetan flags.""", tradition="Tibetan")

H("lithuania-1990", "Independence Restoration Day (Lithuania)", "🇱🇹", N, "fixed:03-11", "Lithuania",
"""On 11 March 1990, Lithuania's newly elected Supreme Council, chaired by Vytautas Landsbergis, declared the restoration of Lithuania's independence, the first Soviet republic to do so. Moscow responded with an economic blockade, and in January 1991 Soviet troops stormed the Vilnius TV tower, killing 14 unarmed civilians. Iceland was the first country to recognise Lithuania, in February 1991.""",
"""Concerts, a march along Gediminas Avenue, and flags.""", tradition="Lithuanian")

H("mauritius-independence", "Independence and Republic Day (Mauritius)", "🇲🇺", N, "fixed:03-12", "Mauritius",
"""Mauritius became independent from Britain on 12 March 1968, under Prime Minister Seewoosagur Ramgoolam, and became a republic on the same date in 1992. The island had no native population; it was settled by the Dutch, French and British, who brought enslaved Africans and later indentured labourers from India, whose descendants are now the majority. It was the only home of the dodo, extinct by about 1690.""",
"""Flag raising at the Champ de Mars in Port Louis, and cultural shows.""", tradition="Mauritian")

H("pakistan-day", "Pakistan Day", "🇵🇰", N, "fixed:03-23", "Pakistan",
"""On 23 March 1940, the All-India Muslim League, meeting in Lahore, passed the Lahore Resolution, which called for independent states in the Muslim-majority areas of British India. It became the founding demand for Pakistan. On 23 March 1956 Pakistan also adopted its first constitution and became an Islamic republic. The Minar-e-Pakistan tower in Lahore stands where the resolution was passed.""",
"""A military parade in Islamabad, and the president awarding honours.""", tradition="Pakistani")

H("tb-day", "World Tuberculosis Day", "🫁", I, "fixed:03-24", "Worldwide (WHO)",
"""On 24 March 1882, the German doctor Robert Koch announced in Berlin that he had found the bacterium that causes tuberculosis, Mycobacterium tuberculosis. At the time TB killed one in seven people in Europe and America. He won the Nobel Prize in 1905. TB is still one of the world's deadliest infectious diseases, killing more than a million people a year.""",
"""Campaigns for testing and treatment.""", tradition="WHO")

H("bangladesh-independence", "Independence Day (Bangladesh)", "🇧🇩", N, "fixed:03-26", "Bangladesh",
"""In the night of 25 March 1971, the Pakistani army launched Operation Searchlight, a brutal crackdown on the Bengali independence movement in East Pakistan. Sheikh Mujibur Rahman was arrested, and the declaration of independence was proclaimed in his name; the army officer Ziaur Rahman read it over the radio from Chittagong on 27 March. The nine-month Liberation War that followed ended with Pakistan's surrender on 16 December 1971.""",
"""Flowers at the National Martyrs' Memorial in Savar at dawn, a 31-gun salute and cultural programmes.""", tradition="Bangladeshi")

H("cesar-chavez-day", "César Chávez Day", "🍇", R, "fixed:03-31", "United States (a state holiday in California, Colorado and Texas observances)",
"""César Chávez (1927–1993) was a Mexican-American farm worker who co-founded the National Farm Workers Association, later the United Farm Workers, with Dolores Huerta in 1962. He led the Delano grape strike and a national boycott of California table grapes from 1965 to 1970, which won the first union contracts for farm workers, and he fasted for weeks at a time in protest. "Sí, se puede" ("Yes, we can") was the UFW's slogan. His birthday became a California state holiday in 2000.""",
"""Service projects, marches, and school lessons about farm workers.""", tradition="American")

H("senegal-independence", "Independence Day (Senegal)", "🇸🇳", N, "fixed:04-04", "Senegal",
"""On 4 April 1960, Senegal and French Sudan signed an agreement with France to become independent as the Mali Federation. The federation broke up in August 1960, and Senegal went its own way with the poet Léopold Sédar Senghor as its first president, one of the founders of the Négritude movement. Senegal is one of the few African countries never to have had a military coup.""",
"""A parade on Dakar's Boulevard du Général de Gaulle.""", tradition="Senegalese")

H("hana-matsuri", "Hana Matsuri (Buddha's birthday in Japan)", "🌸", K, "fixed:04-08", "Japan",
"""Japan celebrates the birth of the Buddha on 8 April, the Gregorian date that replaced the 8th day of the 4th lunar month when Japan adopted the Western calendar in 1873. It is called Hana Matsuri, the Flower Festival, because the Buddha was born in the Lumbini garden among blossoms and because it coincides with cherry-blossom season.

Temples set up a small flower-decked shrine with a statue of the baby Buddha pointing up and down, and visitors pour sweet hydrangea tea (amacha) over it, remembering the legend that dragons poured fragrant rain on the newborn.""",
"""Pouring amacha over the baby Buddha, and children's processions with a white elephant float.""", tradition="Buddhist")

H("denmark-occupation", "9 April: Germany's occupation of Denmark", "🇩🇰", R, "fixed:04-09", "Denmark (flags at half mast until noon); also Norway",
"""At 4:15 am on 9 April 1940, German troops crossed the border into Jutland and landed in Copenhagen harbour from a ship that sailed right up to the citadel. Within hours the Danish government accepted occupation to avoid a hopeless war; 16 Danish soldiers were killed. Norway, invaded on the same day, fought back for two months. Denmark's occupation lasted five years, until 5 May 1945.

On 9 April Danes fly the flag at half mast until noon, then hoist it to the top.""",
"""Flags at half mast in the morning, and wreaths at resistance memorials.""", tradition="Danish")

H("queen-margrethe-birthday", "Queen Margrethe's birthday", "👑", N, "fixed:04-16", "Denmark (official flag day)",
"""Margrethe II was born on 16 April 1940, a week after Germany occupied Denmark, and her birth was a symbol of hope for the occupied country. In 1953 a referendum changed the Act of Succession so that a woman could inherit the throne, and she became queen in 1972. Known for her chain-smoking, her designs for theatre and ballet, and her illustrations for The Lord of the Rings, she reigned for 52 years before abdicating on 14 January 2024 in favour of her son, Frederik X. Her birthday is still a flag day.""",
"""Flags on buses and buildings, and in earlier years crowds singing outside Marselisborg or Amalienborg.""", tradition="Danish")

H("syria-evacuation-day", "Evacuation Day (Syria)", "🇸🇾", N, "fixed:04-17", "Syria",
"""On 17 April 1946, the last French troops left Syria, ending the French Mandate that the League of Nations had granted after the collapse of the Ottoman Empire in the First World War. Syria had declared independence in 1941 and been recognised in 1944, but French forces stayed on and even shelled Damascus in May 1945 before British pressure forced them out. The day is called Jalaa, "evacuation".""",
"""Official ceremonies and a public holiday.""", tradition="Syrian")

H("zimbabwe-independence", "Independence Day (Zimbabwe)", "🇿🇼", N, "fixed:04-18", "Zimbabwe",
"""Rhodesia's white minority government declared independence from Britain in 1965 to avoid majority rule. A guerrilla war followed, and after the 1979 Lancaster House talks in London, elections were held and Zimbabwe became independent on 18 April 1980 with Robert Mugabe as prime minister. Bob Marley performed at the independence ceremony in Harare, singing his song "Zimbabwe".""",
"""Celebrations at the national stadium in Harare, and the lighting of a flame.""", tradition="Zimbabwean")

H("natale-di-roma", "Natale di Roma (Birthday of Rome)", "🐺", "Historical", "fixed:04-21", "Rome",
"""According to legend, Romulus founded Rome on 21 April 753 BC, ploughing a furrow around the Palatine Hill to mark the city's boundary. He then killed his twin brother Remus for jumping over it. The date was worked out in the 1st century BC by the scholar Marcus Terentius Varro, and it coincided with the ancient shepherds' festival of Parilia. Archaeology shows huts on the Palatine from around that time.""",
"""Parades of Roman legionaries and senators in costume around the Circus Maximus, and free entry to some museums.""", tradition="Roman")

H("armenian-genocide-day", "Armenian Genocide Remembrance Day", "🌼", R, "fixed:04-24", "Armenia and the Armenian diaspora",
"""On the night of 24 April 1915, Ottoman authorities arrested about 250 Armenian intellectuals and community leaders in Constantinople; most were later killed. It marked the start of the deportations and mass killings in which an estimated 600,000 to 1.5 million Armenians died. The Polish lawyer Raphael Lemkin, who coined the word "genocide" in 1944, cited the Armenian case. Turkey disputes that it was genocide.""",
"""A march to the Tsitsernakaberd memorial in Yerevan with flowers for the eternal flame.""", tradition="Armenian")

H("chernobyl-day", "International Chernobyl Disaster Remembrance Day", "☢️", R, "fixed:04-26", "Worldwide (UN), especially Ukraine and Belarus",
"""At 1:23 am on 26 April 1986, reactor No. 4 at the Chernobyl nuclear power plant in Soviet Ukraine exploded during a safety test. Radioactive fallout spread across Europe; it was first detected outside the USSR in Sweden, two days later, which forced Moscow to admit the accident. The town of Pripyat was evacuated, and a 30-km exclusion zone remains. The UN proclaimed the remembrance day in 2016, on the 30th anniversary.""",
"""Memorial services in Kyiv and Slavutych at the hour of the explosion.""", tradition="UN")

H("workers-memorial-day", "Workers' Memorial Day", "⛑️", R, "fixed:04-28", "Worldwide (trade unions); World Day for Safety and Health at Work (ILO)",
"""Canadian unions started a day of mourning for workers killed and injured on the job in 1984, and Canada made it official in 1991; the date marks the passing of Ontario's first comprehensive workers' compensation act on 28 April 1914. Unions worldwide adopted it, and the International Labour Organization made the same date the World Day for Safety and Health at Work in 2003. The ILO estimates that nearly 3 million people die each year from work-related accidents and diseases.""",
"""Minute's silences and union memorials.""", tradition="Labour movement")

H("hidirellez", "Hıdırellez", "🌹", C, "fixed:05-06", "Turkey, the Balkans, Roma communities (Ederlezi), Crimean Tatars; Đurđevdan (St George's Day, Orthodox) on the same date",
"""Hıdırellez celebrates the meeting on earth of the prophets Hızır (Khidr) and İlyas (Elijah), immortal figures who, according to folk tradition, bring abundance and health to nature and people. It marks the start of summer in the old calendar, which divided the year into "days of Kasım" (winter) and "days of Hızır". UNESCO listed it in 2017. In the Balkans the same day is the Orthodox St George's Day (6 May in the Gregorian calendar), and for the Roma it is Ederlezi, made famous by Goran Bregović's song in Emir Kusturica's 1988 film Time of the Gypsies.""",
"""Picnics, jumping over fires, and writing wishes on paper that is tied to a rose tree or thrown into the sea.""", tradition="Turkish")

H("ve-day", "Victory in Europe Day", "🕊️", R, "fixed:05-08", "UK, France, the Czech Republic, Slovakia and much of Western Europe (Germany: Day of Liberation)",
"""On 7 May 1945 in Reims, France, General Alfred Jodl signed Germany's unconditional surrender; it took effect at 23:01 Central European Time on 8 May, and a second signing was held in Berlin at Stalin's insistence. Crowds filled the streets of London, Paris and New York; Princesses Elizabeth and Margaret slipped out of Buckingham Palace to join them. The war in the Pacific went on until Japan's surrender in August.""",
"""Ceremonies and a public holiday in France and the Czech Republic, and two minutes of silence in the UK.""", tradition="WWII")

H("nurses-day", "International Nurses Day", "🩺", I, "fixed:05-12", "Worldwide",
"""12 May is the birthday of Florence Nightingale (1820–1910), the British nurse who led a team of nurses to the military hospital at Scutari during the Crimean War. There she cut death rates through sanitation and, as a pioneering statistician, used her famous "rose diagrams" to show that more soldiers died from disease than from wounds. She founded the first secular nursing school at St Thomas' Hospital in London in 1860. The International Council of Nurses has marked the day since 1974.""",
"""Thanks for nurses, and the 'Lamp' ceremony at Westminster Abbey.""", tradition="Health")

H("families-nakba-day", "International Day of Families / Nakba Day", "🗝️", I, "fixed:05-15", "Worldwide (UN Families Day); Palestinians (Nakba Day)",
"""Two very different observances fall on 15 May. The UN General Assembly made it the International Day of Families in 1993, to draw attention to issues affecting families.

For Palestinians it is Nakba Day, "the catastrophe", remembering the displacement of about 700,000 Palestinians who fled or were expelled from their homes in the 1947–1949 war around the founding of Israel, proclaimed on 14 May 1948. Many keep the keys of the houses they left as a symbol of the right of return. The UN held its first official Nakba commemoration in 2023.""",
"""For Nakba Day, marches with keys and Palestinian flags, and a minute's silence. For Families Day, UN events.""", tradition="UN / Palestinian")

H("museum-day", "International Museum Day", "🏛️", I, "fixed:05-18", "Worldwide",
"""The International Council of Museums (ICOM) created International Museum Day in 1977. More than 35,000 museums in about 150 countries take part, many with free entry, special tours or night openings; the European 'Night of Museums' often falls on the nearest Saturday.""",
"""Free admission and night openings.""", tradition="Culture")

H("ataturk-youth-day", "Atatürk, Youth and Sports Day", "🇹🇷", N, "fixed:05-19", "Turkey",
"""On 19 May 1919, Mustafa Kemal (later Atatürk) landed at Samsun on the Black Sea coast, officially as an Ottoman army inspector, but in fact to organise resistance against the Allied occupation after the First World War. Turks see it as the start of the War of Independence that led to the republic in 1923. Atatürk, who later said he was born on that day, dedicated it to the country's youth.""",
"""Sports displays in stadiums, and young people carrying a flag relay from Samsun to Ankara.""", tradition="Turkish")

H("cultural-diversity-day", "World Day for Cultural Diversity", "🌐", I, "fixed:05-21", "Worldwide (UN)",
"""The UN proclaimed the World Day for Cultural Diversity for Dialogue and Development in 2002, after UNESCO adopted its Universal Declaration on Cultural Diversity in November 2001. The declaration was adopted shortly after the 9/11 attacks, at a time of fears of a "clash of civilisations", and calls cultural diversity "as necessary for humankind as biodiversity is for nature".""",
"""Cultural festivals and events.""", tradition="UNESCO")

H("cyril-methodius", "Day of Saints Cyril and Methodius", "🔠", K, "fixed:05-24", "Bulgaria, North Macedonia (24 May); Czechia and Slovakia (5 July); Russia (Slavonic Literature Day)",
"""Cyril and Methodius were brothers from Thessaloniki, Byzantine missionaries sent to Great Moravia in 863 to preach in the Slavic language. Cyril invented the Glagolitic alphabet to write Old Church Slavonic, and their students in Bulgaria later developed the Cyrillic alphabet, named in his honour, which is now used by about 250 million people. In Bulgaria, 24 May is a beloved holiday of education and culture.""",
"""In Bulgaria, students and teachers march with flowers and portraits of the brothers. In Czechia and Slovakia, a public holiday on 5 July.""", tradition="Orthodox")

H("azerbaijan-independence", "Independence Day (Azerbaijan)", "🇦🇿", N, "fixed:05-28", "Azerbaijan",
"""On 28 May 1918 in Tbilisi, the Azerbaijani National Council proclaimed the Azerbaijan Democratic Republic, the first secular democratic republic in the Muslim world. It gave women the vote in 1918, before the US or the UK. The Red Army ended it in April 1920. When Azerbaijan became independent again in 1991, it saw itself as the heir of the 1918 republic; the day was renamed Independence Day in 2021.""",
"""Ceremonies at the Independence Monument in Baku, and concerts.""", tradition="Azerbaijani")

H("peacekeepers-day", "International Day of UN Peacekeepers", "🪖", I, "fixed:05-29", "Worldwide (UN)",
"""On 29 May 1948 the UN Security Council created its first peacekeeping mission, the UN Truce Supervision Organization (UNTSO), to monitor the ceasefire after the first Arab-Israeli war; it still operates. More than two million soldiers, police and civilians have served in UN missions since, and more than 4,000 have died. UN peacekeepers won the Nobel Peace Prize in 1988. Denmark has sent soldiers to UN missions since the 1950s, including Cyprus for nearly 30 years.

By coincidence, 29 May is also the day Edmund Hillary and Tenzing Norgay reached the summit of Everest in 1953; Nepal marks it as International Everest Day.""",
"""Medals for fallen peacekeepers at UN headquarters, and Everest Day in Kathmandu.""", tradition="UN")

H("childrens-day-june", "International Children's Day (1 June)", "🎈", I, "fixed:06-01", "China, Russia, Eastern Europe, Central Asia, Vietnam, Portugal and many others",
"""1 June as Children's Day goes back to a 1925 World Conference on Child Welfare in Geneva, and was promoted after the Second World War by the Women's International Democratic Federation, which held the first International Children's Day on 1 June 1950. It spread across the Soviet bloc and China. Western countries mostly use the UN's World Children's Day on 20 November, while many countries have their own dates.""",
"""Presents, fairs and free entry to parks and museums for children. In China, a half day off school.""", tradition="International")

H("portugal-day", "Portugal Day", "🇵🇹", N, "fixed:06-10", "Portugal and Portuguese communities worldwide",
"""Dia de Portugal, de Camões e das Comunidades Portuguesas marks the death of Luís de Camões on 10 June 1580. He was Portugal's national poet, author of the epic Os Lusíadas (1572), which tells the story of Vasco da Gama's voyage to India. Camões lost an eye fighting in Morocco, and legend has him swimming to shore from a shipwreck off the Mekong holding his manuscript above the water. Under the Salazar dictatorship the day was the "Day of the Race"; it was renamed after the 1974 revolution.""",
"""Military ceremonies, honours, and celebrations among Portuguese emigrants around the world.""", tradition="Portuguese")

H("kamehameha-day", "King Kamehameha Day", "🌺", N, "fixed:06-11", "Hawaii, United States",
"""Kamehameha I united the Hawaiian Islands by conquest and diplomacy between 1795 and 1810 and founded the Kingdom of Hawaii, which lasted until American businessmen overthrew Queen Liliʻuokalani in 1893. In 1871 his great-grandson Kamehameha V proclaimed 11 June a day in his honour. It was one of the first holidays the new US state kept in 1959.""",
"""Draping the Kamehameha statue in Honolulu with long flower leis, and a floral parade.""", tradition="Hawaiian")

H("blood-donor-day", "World Blood Donor Day", "🩸", I, "fixed:06-14", "Worldwide (WHO)",
"""14 June is the birthday of Karl Landsteiner (1868–1943), the Austrian doctor who discovered the ABO blood groups in 1900, which made safe blood transfusion possible. He won the Nobel Prize in 1930. The WHO and the Red Cross started World Blood Donor Day in 2004 to thank voluntary donors.""",
"""Donation drives and thanks for donors.""", tradition="WHO")

H("mozambique-independence", "Independence Day (Mozambique)", "🇲🇿", N, "fixed:06-25", "Mozambique",
"""After a ten-year war of liberation led by FRELIMO against Portuguese colonial rule, and the Carnation Revolution that toppled Portugal's dictatorship in 1974, Mozambique became independent on 25 June 1975 with Samora Machel as president. Its flag is the only national flag in the world with a modern rifle on it, an AK-47.""",
"""Ceremonies in Maputo and a public holiday.""", tradition="Mozambican")

H("madagascar-independence", "Independence Day (Madagascar)", "🇲🇬", N, "fixed:06-26", "Madagascar",
"""Madagascar became independent from France on 26 June 1960. The French had taken the island in 1895–1897, exiling the last queen, Ranavalona III. A nationalist uprising in 1947 was crushed, at the cost of tens of thousands of lives. Madagascar is the world's fourth-largest island, and about 90% of its wildlife, from lemurs to chameleons, is found nowhere else.""",
"""Lantern parades (arendrina) on the eve, fireworks and military parades in Antananarivo.""", tradition="Malagasy")

H("djibouti-independence", "Independence Day (Djibouti)", "🇩🇯", N, "fixed:06-27", "Djibouti",
"""Djibouti became independent from France on 27 June 1977, the last French colony in mainland Africa, after referendums in 1958 and 1967 had kept it French. Because of its position at the mouth of the Red Sea, it now hosts military bases of the US, France, Japan, Italy and, since 2017, China's first overseas military base.""",
"""Parades and celebrations in Djibouti City.""", tradition="Djiboutian")

H("stonewall-pride", "Stonewall anniversary (Pride Day)", "🏳️‍🌈", R, "fixed:06-28", "LGBTQ+ communities worldwide",
"""In the early hours of 28 June 1969, police raided the Stonewall Inn, a gay bar in Greenwich Village, New York. Raids were routine, but this time the patrons and people from the neighbourhood fought back, and protests went on for several nights. A year later, on 28 June 1970, the first Pride marches were held in New York, Los Angeles and Chicago to mark the anniversary, which is why June is Pride Month. Denmark became the first country to recognise same-sex registered partnerships in 1989.""",
"""Pride marches around the end of June, and rainbow flags.""", tradition="LGBTQ+")

H("peter-and-paul", "Feast of Saints Peter and Paul", "🗝️", K, "fixed:06-29", "Rome (a holiday in the city), Malta (Mnarja), Peru, Chile, and Catholic and Orthodox churches",
"""The feast honours the two great apostles, who according to tradition were both martyred in Rome under Emperor Nero, around AD 64–68: Peter crucified upside down at his own request, Paul, a Roman citizen, beheaded. A feast for both on 29 June is recorded from 258. St Peter's Basilica and St Paul Outside the Walls stand over their traditional tombs.

Peter, the fisherman, is patron of fishermen, so Peru and Chile celebrate fishermen on this day. In Malta, Mnarja is a harvest feast with folk music in the Buskett gardens.""",
"""In Rome, the pope gives the pallium to new archbishops. Processions of fishing boats in Latin America.""", tradition="Christian")

H("belarus-independence", "Independence Day (Belarus)", "🇧🇾", N, "fixed:07-03", "Belarus",
"""Belarus celebrates 3 July 1944, when the Red Army drove the German army out of Minsk during Operation Bagration. Belarus suffered terribly in the Second World War; about a quarter of its population died. The day was chosen in a 1996 referendum under President Alexander Lukashenko, replacing 27 July, the date of the 1990 declaration of sovereignty from the Soviet Union, which shows how the official story looks back to the Soviet era.""",
"""A military parade in Minsk and fireworks.""", tradition="Belarusian")
