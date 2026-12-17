from catalog_base import H
K = "Religious"
J, I, HI, SI, JA, B = "Jewish", "Islamic", "Hindu", "Sikh", "Jain", "Buddhist"
HEB = "Jewish days begin at sundown, so the holiday starts on the evening before the date shown."
ISL = "Islamic months begin with the sighting of the new moon, so the actual day can differ by a day between countries. Dates here follow Saudi Arabia's Umm al-Qura calendar, and the holiday begins at sunset the evening before."
HIN = "Hindu festivals follow a lunisolar calendar, and regions sometimes observe them a day apart. Dates follow Indian civil practice."

# ---------------- Jewish ----------------
H("rosh-hashanah", "Rosh Hashanah", "🍎", K, "hebrew:7-1", "Jews worldwide; a public holiday in Israel",
"""Rosh Hashanah, "head of the year", is the Jewish New Year, on the first and second days of the month of Tishrei. The Torah calls it simply a day of "blowing the horn" in the seventh month, and only in the rabbinic period, around the 2nd century, did it come to be seen as the start of the year and the anniversary of the creation of the world. The year counted from creation is now in the 5780s.

It starts the Ten Days of Awe, a period of reflection that ends on Yom Kippur. The tradition says that on Rosh Hashanah God writes each person's fate for the coming year in the Book of Life, and on Yom Kippur the book is sealed.""",
"""The shofar, a ram's horn, is blown in synagogue. People dip apple in honey for a sweet year and eat a round challah. Some go to running water for tashlich, symbolically throwing their sins into it as breadcrumbs.""",
note=HEB, days=2, tradition=J)

H("yom-kippur", "Yom Kippur", "🕍", K, "hebrew:7-10", "Jews worldwide; in Israel the whole country stops",
"""Yom Kippur, the Day of Atonement, is the holiest day of the Jewish year. Leviticus 16 describes the ritual in the Temple in Jerusalem: once a year the high priest entered the Holy of Holies, and a goat was sent into the desert carrying the sins of the people. That is where the word "scapegoat" comes from. After the Romans destroyed the Second Temple in AD 70, the day became one of prayer, fasting and repentance instead.

Jews fast for about 25 hours, with no food or water, and many wear white. The day ends with the Ne'ilah prayer, "the closing of the gates", and one long blast of the shofar.""",
"""A full fast and most of the day in synagogue. In Israel there are no cars on the roads, radio and TV go silent, and children ride bikes on the empty motorways.""",
"Egypt and Syria launched a surprise attack on Israel on Yom Kippur 1973, which is why that war is named after the day.", note=HEB, tradition=J)

H("sukkot", "Sukkot", "🌿", K, "hebrew:7-15", "Jews worldwide",
"""Sukkot, the Feast of Booths or Tabernacles, has two roots. It was an autumn harvest festival, one of the three pilgrimage festivals when Israelites went up to the Temple in Jerusalem. The Torah also ties it to the 40 years in the desert after the Exodus, when the Israelites lived in temporary huts.

For seven days observant Jews eat, and some sleep, in a sukkah, a hut with a roof of branches through which you should be able to see the stars. They also wave the "four species" together: a palm frond (lulav), myrtle, willow and a citron (etrog).""",
"""Building and decorating sukkah huts in gardens and on balconies, and inviting guests to meals in them.""",
note=HEB, days=7, tradition=J)

H("simchat-torah", "Simchat Torah", "📜", K, "hebrew:7-23", "Jews worldwide (one day earlier in Israel)",
"""Simchat Torah, "rejoicing in the Torah", marks the end of the yearly cycle of reading the Five Books of Moses aloud in synagogue, a portion each week. The last verses of Deuteronomy are read, and straight away the first verses of Genesis, so the reading never stops. The custom grew up in medieval Babylonia and Europe and is not mentioned in the Bible.

All the Torah scrolls are taken out of the ark and carried around the synagogue in seven circuits (hakafot) with singing and dancing, often spilling out into the street.""",
"""Dancing with the scrolls. Children get sweets and flags. Everyone is called up to the Torah.""",
note=HEB, tradition=J)

H("hanukkah", "Hanukkah", "🕎", K, "hebrew:9-25", "Jews worldwide",
"""In 167 BC the Seleucid Greek king Antiochus IV banned Jewish practice and put a statue of Zeus in the Temple in Jerusalem. A rebellion led by the priest Mattathias and his son Judah the Maccabee ("the hammer") drove the Seleucid army out of Jerusalem, and in 164 BC the Temple was cleaned and rededicated. Hanukkah means "dedication". The books of Maccabees describe an eight-day celebration.

The famous miracle story, that only one jar of pure oil was found and it burned for eight days, is first told in the Talmud several centuries later. Hanukkah is a minor holiday in religious terms, but because it falls near Christmas it has grown much bigger in the diaspora, especially in North America.""",
"""Lighting one more candle on the menorah (hanukkiah) each night, until all eight burn. Eating food fried in oil: latkes and sufganiyot doughnuts. Playing dreidel, a spinning top, for chocolate coins.""",
note=HEB, days=8, tradition=J)

H("tu-bishvat", "Tu BiShvat", "🌳", K, "hebrew:11-15", "Jews worldwide; Israel",
"""Tu BiShvat, the 15th of the month of Shevat, started as a tax deadline. The Mishnah calls it the "new year for trees": the date from which a tree's age was counted for tithes on fruit, and the point when, in the Land of Israel, the rains are over and the sap begins to rise.

16th-century Kabbalists in Safed made it a mystical feast with a seder of fruits and four cups of wine, and Zionist pioneers turned it into an Arbor Day. Since 1908 Israeli schoolchildren have planted trees on this day.""",
"""Eating fruits from Israel (figs, dates, pomegranates, olives, carob) and planting trees. It has also become a kind of Jewish environmental day.""",
note=HEB, tradition=J)

H("purim", "Purim", "🎭", K, "hebrew:12-14", "Jews worldwide",
"""Purim tells the story of the Book of Esther. In the Persian empire, the king's chief minister Haman plots to kill all the Jews and casts lots (purim) to choose the day. Queen Esther, who has kept her Jewish identity hidden, risks her life to go to King Ahasuerus (often identified with Xerxes I) without being called and exposes the plot. Haman is hanged on the gallows he had built for Esther's cousin Mordecai.

The book never mentions God, and historians see it as a novella rather than history. It is the most carnival-like Jewish holiday. The Talmud even says people should drink until they cannot tell "cursed be Haman" from "blessed be Mordecai".""",
"""Reading the Megillah (Esther scroll) in synagogue and drowning out Haman's name with noise-makers. Costumes. Sending food parcels to friends and gifts to the poor. Eating hamantaschen, triangular cookies.""",
note=HEB + " In Jerusalem it is celebrated a day later, as Shushan Purim.", tradition=J)

H("passover", "Passover (Pesach)", "🍷", K, "hebrew:1-15", "Jews worldwide; Israel",
"""Passover remembers the Exodus: the Israelites' escape from slavery in Egypt led by Moses. According to the Book of Exodus, God sent ten plagues on Egypt, and in the last one the firstborn of Egypt died while the angel of death "passed over" the Israelite houses marked with lamb's blood. The Israelites left in such a hurry that their bread had no time to rise, so for the eight days of the festival (seven in Israel) Jews eat no leavened bread, only matzah.

Historians find no archaeological evidence of a mass exodus, but the story has defined Jewish identity for nearly three thousand years. The Last Supper of Jesus was, according to the first three Gospels, a Passover meal, which is why Easter is tied to Passover.""",
"""The Seder meal on the first evening (and second evening outside Israel), with the Haggadah, four cups of wine, bitter herbs and the youngest child asking the Four Questions. Homes are cleared of all leavened food beforehand.""",
"The Seder ends with the hope 'Next year in Jerusalem!'.", note=HEB, days=8, tradition=J)

H("yom-hashoah", "Yom HaShoah (Holocaust Remembrance Day)", "🕯️", "Remembrance", "hebrew:1-27", "Israel and Jewish communities worldwide",
"""Israel's Knesset set Yom HaShoah in 1951 on 27 Nisan. The date falls between the anniversary of the Warsaw Ghetto Uprising, which began on 19 April 1943, the eve of Passover, and Israel's Memorial Day. It honours the six million Jews murdered in the Holocaust and the resistance.

At 10 am an air-raid siren sounds across Israel for two minutes. Traffic stops on the motorways, and drivers get out and stand still. The date moves by a day or so if it would fall next to the Sabbath. The UN's International Holocaust Remembrance Day is on 27 January, the day Auschwitz was liberated in 1945.""",
"""Two minutes of silence across Israel, a ceremony at Yad Vashem, and the 'March of the Living' at Auschwitz.""",
note=HEB, tradition=J)

H("lag-baomer", "Lag BaOmer", "🔥", K, "hebrew:2-18", "Jews worldwide; Israel",
"""Jews count 49 days, the Omer, from Passover to Shavuot. That period became one of semi-mourning, with no weddings or haircuts, which tradition links to a plague that killed 24,000 students of Rabbi Akiva in the 2nd century. On the 33rd day (lag in Hebrew numerals, written with letters worth 30 and 3) the deaths are said to have stopped, so the mourning lifts for the day.

Kabbalists also hold that this is the anniversary of the death of Rabbi Shimon bar Yochai, traditionally named as the author of the Zohar. He is said to have filled the day with light, which is the origin of the bonfires.""",
"""Bonfires all over Israel, a huge pilgrimage to Rabbi Shimon's tomb at Meron, weddings, and the first haircuts of three-year-old boys.""",
note=HEB, tradition=J)

H("shavuot", "Shavuot", "🧀", K, "hebrew:3-6", "Jews worldwide",
"""Shavuot, the Feast of Weeks, falls seven weeks after Passover. It started as a wheat harvest festival, when first fruits were brought to the Temple. In rabbinic tradition it became the anniversary of God giving the Torah to Moses on Mount Sinai. Christian Pentecost comes from it: Acts says the apostles were in Jerusalem for this festival when the Holy Spirit came.

It is traditional to stay up all night studying Torah (Tikkun Leil Shavuot). The Book of Ruth is read because it is set at harvest time.""",
"""Dairy foods: cheesecake and blintzes. Some say it is because the newly given dietary laws meant that meat could not be prepared at first. Synagogues are decorated with greenery.""",
note=HEB, days=2, tradition=J)

H("tisha-bav", "Tisha B'Av", "🕯️", K, "hebrew:5-9", "Jews worldwide",
"""The 9th of the month of Av is the saddest day in the Jewish calendar. Tradition says that both the First Temple (destroyed by the Babylonians in 587/586 BC) and the Second Temple (by the Romans in AD 70) fell on this date. Over time other catastrophes became linked to it, including the defeat of the Bar Kokhba revolt in 135 and, according to tradition, the expulsion of the Jews from Spain in 1492.

It is a 25-hour fast like Yom Kippur. People sit on low stools or the floor, as mourners do, and read the Book of Lamentations by dim light.""",
"""Fasting and reading Lamentations. Tens of thousands gather at the Western Wall in Jerusalem.""",
note=HEB, tradition=J)

# ---------------- Islamic ----------------
H("islamic-new-year", "Islamic New Year (Hijri New Year)", "🌙", K, "islamic:1-1", "Muslims; a public holiday in many Muslim-majority countries",
"""The Islamic calendar counts from the Hijra, the Prophet Muhammad's migration from Mecca to Medina in AD 622, when his followers first formed their own community. The Caliph Umar chose that starting point about 17 years later. The calendar is purely lunar: 12 months of 29 or 30 days, about 354 days in total, so Islamic dates move 10 to 11 days earlier each year against the solar calendar and pass through all the seasons in about 33 years.

1 Muharram is the start of the year. Unlike many new years elsewhere, it is a quiet day of reflection, not of parties.""",
"""Sermons and reflection on the Hijra. It is a public holiday in many countries, but most of the celebrating is low-key.""",
note=ISL, tradition=I)

H("ashura", "Ashura", "🖤", K, "islamic:1-10", "Shia Muslims (mourning); Sunni Muslims (voluntary fast)",
"""The 10th of Muharram means two very different things in Islam. For Sunni Muslims it is a voluntary day of fasting. A hadith says that when the Prophet came to Medina he found the Jews fasting to mark the day God saved Moses from Pharaoh, and he told Muslims to fast too.

For Shia Muslims it is the most important day of mourning of the year. On 10 Muharram in AD 680, Husayn, the Prophet's grandson, was killed with about 70 of his family and supporters at Karbala in Iraq by the army of the Umayyad caliph Yazid. Husayn's martyrdom became central to Shia identity as a symbol of standing against injustice.""",
"""Shia processions, passion plays (ta'zieh) and pilgrimage to Karbala, and in some places self-flagellation. Sunni Muslims fast on the 9th and 10th, or the 10th and 11th. In Turkey people make aşure, 'Noah's pudding', said to be made from what was left on the ark.""",
note=ISL, tradition=I)

H("mawlid", "Mawlid an-Nabi (Prophet's Birthday)", "🕌", K, "islamic:3-12", "Public holiday in most Muslim-majority countries (not Saudi Arabia or Qatar)",
"""Mawlid celebrates the birth of the Prophet Muhammad in Mecca, traditionally dated to 12 Rabi' al-Awwal in about AD 570, the "Year of the Elephant". Shia Muslims usually mark it on the 17th. The Prophet's companions did not celebrate his birthday. Public celebrations appear first under the Fatimids in Egypt in the 11th and 12th centuries and spread widely in the 13th century, starting in Erbil under the ruler Gökböri.

Whether it is legitimate is still debated. Most Muslims see it as a loving remembrance, while Salafi and Wahhabi scholars reject it as an innovation (bid'a), which is why Saudi Arabia does not keep it as a holiday.""",
"""Poems in praise of the Prophet (such as the Burda), processions, lights and sweets. In Egypt there are sugar dolls and horses called arousat al-mawlid.""",
note=ISL, tradition=I)

H("isra-miraj", "Isra and Mi'raj", "✨", K, "islamic:7-27", "Muslims; a public holiday in Indonesia, Brunei, Jordan, Kuwait, Oman and others",
"""Isra and Mi'raj remembers the Night Journey. According to Islamic tradition, in one night the Prophet Muhammad was carried from Mecca to "the farthest mosque", understood as Jerusalem, on the winged steed Buraq (the Isra). From there he rose through the seven heavens, met earlier prophets including Abraham, Moses and Jesus, and came into God's presence (the Mi'raj). The Quran alludes to the journey in sura 17.

It was on this journey that the five daily prayers were set. The story is that the number started at 50, and Moses advised Muhammad to go back and ask for fewer. This journey is also why Jerusalem's Al-Aqsa and the Dome of the Rock are among Islam's holiest sites.""",
"""Night prayers, mosques lit up and readings of the story.""",
note=ISL, tradition=I)

H("shab-e-barat", "Shab-e-Barat (Mid-Sha'ban)", "🪔", K, "islamic:8-15", "South Asia (Pakistan, Bangladesh, India), Iran, Iraq, Central Asia; a public holiday in Bangladesh",
"""Laylat al-Bara'ah, the "night of forgiveness" or "night of records", falls on the night of 15 Sha'ban, two weeks before Ramadan. A popular belief holds that on this night God records each person's fate for the coming year and forgives those who ask. The hadiths on it are considered weak by many scholars, and its importance varies a lot between regions. In Shia Islam it is also the birthday of the 12th Imam, Muhammad al-Mahdi.

In South Asia it became a major festival of lights.""",
"""Night-long prayers, visiting graves, giving to the poor, lights and fireworks. Halwa sweets are shared with neighbours.""",
note=ISL, tradition=I)

H("ramadan", "Ramadan begins", "🌙", K, "islamic:9-1", "About 1.9 billion Muslims worldwide",
"""Ramadan is the ninth month of the Islamic calendar. According to tradition, the Quran was first revealed to Muhammad in a cave on Mount Hira near Mecca in this month in AD 610. Fasting (sawm) during Ramadan is one of the Five Pillars of Islam: from dawn to sunset adult Muslims abstain from food, drink, smoking and sex. The sick, travellers, pregnant women and others are exempt.

The month begins when the new crescent moon is sighted, so the start differs by a day across countries. Because the lunar year is 11 days shorter than the solar year, Ramadan moves through the seasons. In summer, Muslims in northern places like Denmark can fast for 18 to 19 hours, while in winter the fast is under 8 hours.""",
"""Suhoor before dawn and iftar at sunset, usually opened with dates and water. Tarawih prayers at night, more charity (zakat), and in many cities lanterns and night markets.""",
note=ISL, days=30, tradition=I)

H("laylat-al-qadr", "Laylat al-Qadr (Night of Power)", "⭐", K, "islamic:9-27", "Muslims worldwide",
"""The Night of Power or Decree is the night on which, according to Islamic tradition, the Quran was first revealed to the Prophet Muhammad. The Quran's short 97th sura says the night is "better than a thousand months": worship on it is worth more than worship over 83 years.

The exact night is not known. Hadiths point to one of the odd-numbered nights in the last ten days of Ramadan, and the 27th is the most commonly observed. Many Muslims spend the last ten nights in extra prayer, and some withdraw into the mosque (i'tikaf).""",
"""Prayer through the night, reciting the Quran, and mosques packed until dawn. Mecca draws enormous crowds.""",
note=ISL, tradition=I)

H("eid-al-fitr", "Eid al-Fitr", "🎉", K, "islamic:10-1", "Muslims; a public holiday in about 50 countries",
"""Eid al-Fitr, the "festival of breaking the fast", celebrates the end of Ramadan on the first day of the month of Shawwal. According to tradition, the Prophet Muhammad started it after moving to Medina, where he found people celebrating two pre-Islamic festivals and replaced them with two Eids. Fasting on this day is forbidden.

Before the Eid prayer every Muslim who can afford it pays zakat al-fitr, a small charity of food or money, so that the poor can celebrate too. The day starts with a special prayer in the open air or in the mosque.""",
"""New clothes, visits to relatives, sweets and gifts of money for children. It is called Şeker Bayramı ('sugar festival') in Turkey and Lebaran in Indonesia, where tens of millions travel home in the mudik migration. The greeting is 'Eid Mubarak'.""",
note=ISL, days=3, tradition=I)

H("arafah", "Day of Arafah", "⛰️", K, "islamic:12-9", "Muslims; Hajj pilgrims",
"""The Day of Arafah is the high point of the Hajj, the pilgrimage to Mecca that every able Muslim should make once in their life. On the 9th of Dhu al-Hijjah, about two million pilgrims gather on the plain of Arafat and the Mount of Mercy, about 20 km east of Mecca, and stand in prayer from noon until sunset. It was there that the Prophet Muhammad gave his Farewell Sermon in AD 632.

Muslims who are not on the Hajj are encouraged to fast on this day. A hadith says the fast wipes out the sins of the previous year and the next.""",
"""Pilgrims in simple white garments standing in prayer. Elsewhere, fasting and the eve of Eid al-Adha.""",
note=ISL, tradition=I)

H("eid-al-adha", "Eid al-Adha", "🐑", K, "islamic:12-10", "Muslims; the biggest holiday of the year in many Muslim countries",
"""Eid al-Adha, the "festival of sacrifice", remembers Abraham's (Ibrahim's) willingness to sacrifice his son at God's command. In the Islamic tradition the son is usually understood to be Ishmael, and God provides a ram in his place. The same story, with Isaac, is in Genesis. It falls on the 10th of Dhu al-Hijjah, while the Hajj is going on.

Families who can afford it sacrifice a sheep, goat, cow or camel. Traditionally the meat is split three ways: a third for the family, a third for relatives and friends, and a third for the poor. It lasts three to four days.""",
"""Eid prayer, sacrifice, sharing meat, and family visits. Turks call it Kurban Bayramı. In West Africa it is Tabaski.""",
note=ISL, days=4, tradition=I)

# ---------------- Hindu, Sikh, Jain ----------------
H("diwali", "Diwali (Deepavali)", "🪔", K, "hindu:diwali", "Hindus, Sikhs and Jains; a public holiday in India, Nepal, Sri Lanka, Malaysia, Singapore, Fiji, Mauritius, Trinidad and Tobago, Guyana, Suriname",
"""Diwali, from the Sanskrit "deepavali", "row of lights", is the festival of light winning over darkness. Different regions tell different stories. In North India it marks the return of Rama to his kingdom of Ayodhya after 14 years in exile and his defeat of the demon king Ravana, and people lit lamps to welcome him home. In South India it celebrates Krishna killing the demon Narakasura. Everywhere it honours Lakshmi, the goddess of wealth, and for many businesses it is the start of the financial year.

Sikhs celebrate Bandi Chhor Divas on the same day, remembering Guru Hargobind's release from Mughal imprisonment in Gwalior in 1619. For Jains it marks the moksha (liberation) of Mahavira in 527 BC.""",
"""Clay lamps (diyas) and fairy lights, rangoli patterns at the door, fireworks, new clothes, gifts of sweets and Lakshmi puja. The festival lasts five days.""",
"Diwali fireworks are a big cause of Delhi's worst smog days, and courts have repeatedly restricted them.", note=HIN, days=5, tradition=HI)

H("holi", "Holi", "🎨", K, "hindu:holi", "India, Nepal, and Hindu communities worldwide",
"""Holi, the festival of colours, celebrates spring and good winning over evil. Its main legend tells of the demon king Hiranyakashipu, who demanded to be worshipped. His son Prahlad stayed devoted to Vishnu. The king's sister Holika, who was supposed to be immune to fire, sat with Prahlad on a pyre, but she burned and he walked out unharmed. Holika Dahan, the bonfire on the evening before Holi, re-enacts that.

The throwing of colours is linked to Krishna. Legend says he was jealous of Radha's fair skin, and his mother suggested he colour her face. In Braj, where Krishna grew up, Holi lasts for weeks. Nobody knows exactly how old the festival is, but it is mentioned in poetry from the 4th century and in a 7th-century play by King Harsha.""",
"""Throwing coloured powder (gulal) and water at everyone, regardless of caste or rank. Bhang, a cannabis drink, and gujiya pastries. In Barsana, women 'beat' men with sticks in Lathmar Holi.""",
note=HIN, tradition=HI)

H("navratri", "Navratri / Durga Puja begins", "🔱", K, "hindu:sharad_navratri", "India, Nepal (Dashain), Bangladesh, Hindu diaspora",
"""Navratri, "nine nights", celebrates the goddess Durga in her nine forms. The central myth is from the Devi Mahatmya, about 1,500 years old: the buffalo-demon Mahishasura could not be killed by any man or god, so the gods combined their powers to create the warrior goddess Durga. She fought him for nine days and killed him on the tenth.

Each region celebrates differently. In Gujarat, nights of garba and dandiya dances go on until dawn. In Bengal, Durga Puja is the biggest festival of the year. Huge painted clay idols of Durga are worshipped in thousands of elaborate pavilions (pandals), then put into rivers. UNESCO listed Kolkata's Durga Puja as intangible heritage in 2021.""",
"""Fasting, dancing in Gujarat, pandal-hopping in Kolkata, and Ramlila plays re-enacting the Ramayana in North India.""",
note=HIN, days=9, tradition=HI)

H("dussehra", "Dussehra (Vijayadashami)", "🏹", K, "hindu:dussehra", "India, Nepal (Dashain), Bangladesh, Hindu diaspora",
"""Dussehra, also called Vijayadashami, "victory on the tenth", is the day after Navratri. In North India it marks Rama's victory over the ten-headed demon king Ravana, who had kidnapped Rama's wife Sita. The story is told in the Ramayana, which is probably more than 2,000 years old. In East India it is the day Durga triumphed over Mahishasura, and her idols are put into the water.

In Nepal it falls inside Dashain, the country's biggest festival, when elders put red tika on younger relatives' foreheads.""",
"""Huge effigies of Ravana, often stuffed with fireworks, are burned in public at sunset. Many people start new ventures or worship their tools and books on this day.""",
note=HIN, tradition=HI)

H("janmashtami", "Krishna Janmashtami", "🦚", K, "hindu:janmashtami", "India, Nepal, Bangladesh, Hindu diaspora",
"""Janmashtami celebrates the birth of Krishna, an avatar of Vishnu. According to the Puranas he was born at midnight on the eighth day of the dark fortnight of the month of Bhadrapada in a prison cell in Mathura. His wicked uncle King Kamsa had been told that Devaki's eighth child would kill him, so his father Vasudeva carried the newborn across the flooded Yamuna in a basket to be raised in secret by cowherds in Gokul.

Krishna is one of the most loved Hindu gods: the playful child who steals butter, the flute-playing cowherd and Radha's lover, and the divine charioteer who speaks the Bhagavad Gita.""",
"""Fasting until midnight, then celebrating the birth. Dahi handi in Maharashtra: human pyramids climb to break a pot of curd hung high up, re-enacting Krishna's butter thefts.""",
note=HIN, tradition=HI)

H("ganesh-chaturthi", "Ganesh Chaturthi", "🐘", K, "hindu:ganesh_chaturthi", "India (above all Maharashtra, Goa, Karnataka, Telangana), Nepal, the diaspora",
"""Ganesh Chaturthi celebrates the birth of Ganesha, the elephant-headed god of beginnings, wisdom and the remover of obstacles. In the best-known myth Parvati made a boy from turmeric paste and set him to guard her door. Her husband Shiva did not recognise him and cut off his head, and to make up for it gave him the head of the first creature he found, an elephant.

Household worship is old, but the huge public festival is modern. In 1893 the freedom fighter Bal Gangadhar Tilak promoted public Ganesh festivals in Pune as a way to gather Hindus across castes when the British restricted political meetings.""",
"""Clay Ganesha statues in homes and pandals, modak sweets (his favourite) and after 1.5 to 10 days a procession to put the statues into the sea or rivers, chanting 'Ganpati Bappa Morya!'. Mumbai stops for it.""",
note=HIN, days=10, tradition=HI)

H("maha-shivaratri", "Maha Shivaratri", "🔱", K, "hindu:maha_shivaratri", "India, Nepal, Mauritius, Hindu diaspora",
"""Maha Shivaratri, "the great night of Shiva", falls on the 14th night of the dark half of the month of Phalguna, just before the new moon. Several stories explain it. In one it is the night Shiva performed his cosmic dance of creation and destruction (the Tandava). In another it is the anniversary of Shiva's marriage to Parvati. A third tells how Shiva drank the poison churned up from the cosmic ocean to save the world, and the gods kept him awake all night.

Unlike most Hindu festivals, it is solemn: a night of fasting, meditation and staying awake.""",
"""All-night vigils in temples, pouring milk and water over the lingam, and fasting. Hundreds of thousands of sadhus gather at Pashupatinath in Kathmandu.""",
note=HIN, tradition=HI)

H("raksha-bandhan", "Raksha Bandhan", "🧵", K, "hindu:raksha_bandhan", "India, Nepal, Hindu and Sikh diaspora",
"""Raksha Bandhan means "the bond of protection". On the full moon of the month of Shravana, sisters tie a rakhi, a decorated thread, around their brothers' wrists, and the brothers promise to protect them and give a gift. Its legends include Draupadi tearing her sari to bandage Krishna's bleeding finger, and Krishna later protecting her in return. A popular story, of doubtful historicity, says Queen Karnavati of Chittor sent a rakhi to the Mughal emperor Humayun in 1535 to ask for help.

In 1905 Rabindranath Tagore used Raksha Bandhan to protest the British partition of Bengal, getting Hindus and Muslims to tie rakhis on each other.""",
"""Tying rakhis, sweets and gifts. Today cousins, friends and sometimes soldiers at the border get rakhis too.""",
note=HIN, tradition=HI)

H("ram-navami", "Ram Navami", "🏹", K, "hindu:ram_navami", "India, Nepal, Hindu diaspora",
"""Ram Navami celebrates the birth of Rama, the seventh avatar of Vishnu and hero of the Ramayana, on the ninth day of the bright half of the month of Chaitra. According to the epic he was born in Ayodhya to King Dasharatha after the king performed a great sacrifice to get an heir. Rama is the model of the righteous king, son and husband, and "Ram Rajya", the rule of Rama, is still a phrase for ideal government in India.

It is also the last day of the spring Chaitra Navratri.""",
"""Readings of the Ramayana, processions with chariots, fasting, and large gatherings in Ayodhya.""",
note=HIN, tradition=HI)

H("makar-sankranti", "Makar Sankranti / Pongal", "🪁", K, "hindu:makar_sankranti", "India (as Makar Sankranti, Pongal, Lohri, Bihu, Uttarayan), Nepal (Maghe Sankranti), Bangladesh",
"""Makar Sankranti is one of the few Hindu festivals set by the solar calendar, so it almost always falls on 14 or 15 January. It marks the sun entering the sign of Capricorn (Makara) in the sidereal zodiac used in Indian astronomy. That event drifted away from the winter solstice over the centuries because of the precession of the Earth's axis. It celebrates the start of Uttarayana, the sun's "northward journey", and the harvest.

Each region has its own form. Tamil Nadu celebrates Pongal over four days, boiling the new rice with milk and jaggery until it overflows. Punjab has Lohri bonfires the night before, Assam has Magh Bihu, and Gujarat has a kite festival, Uttarayan.""",
"""Kite fights over Ahmedabad and Jaipur, sesame and jaggery sweets, ritual baths in the Ganges, and in Tamil Nadu pots of pongal rice. Every 12 years it opens the Kumbh Mela.""",
note=HIN, days=4, tradition=HI)

H("onam", "Onam", "🌼", K, "hindu:onam", "Kerala, India (and Malayali people worldwide)",
"""Onam is Kerala's harvest festival. Its legend is about Mahabali, a generous demon (asura) king whose rule over Kerala was so just and prosperous that the gods felt threatened. Vishnu came as Vamana, a dwarf Brahmin, and asked Mahabali for as much land as he could cover in three steps. Then he grew to cosmic size, covered heaven and earth in two steps, and with the third pushed the king down into the underworld. In return for his devotion, Mahabali may visit his people once a year, and Onam welcomes him.

The festival lasts ten days in the Malayalam month of Chingam. Christians and Muslims in Kerala celebrate it too.""",
"""Flower carpets (pookalam), the Onasadya feast of 20 or more dishes served on a banana leaf, and snake-boat races with 100 rowers on the backwaters.""",
note=HIN, days=10, tradition=HI)

H("karwa-chauth", "Karva Chauth", "🌕", K, "hindu:karwa_chauth", "North India (Punjab, Rajasthan, Uttar Pradesh, Delhi)",
"""On Karva Chauth, married Hindu women in North India fast from sunrise until moonrise, without food or water, for the long life and safety of their husbands. One theory links the custom to the wives of soldiers and traders who were away during the autumn campaign and trading season. It falls on the fourth day after the full moon in the month of Kartika.

The fast is broken by looking at the moon, then the husband, through a sieve, and taking the first sip of water from his hand. Bollywood films have made the festival much more popular, and today some husbands fast too.""",
"""Mehndi, red saris, a gathering in the afternoon for the story, and anxious waiting for the moon.""",
note=HIN, tradition=HI)

H("chhath", "Chhath Puja", "🌅", K, "hindu:chhath_puja", "Bihar, eastern Uttar Pradesh, Jharkhand, Nepal's Terai, and the Bihari diaspora",
"""Chhath is one of the few Hindu festivals devoted to the sun god Surya, and to his sister Chhathi Maiya. It is held six days after Diwali. Over four days, devotees fast, including a 36-hour fast without water, and make offerings to the setting sun and then the rising sun while standing waist-deep in rivers and ponds. There are no idols or priests. The sun itself is worshipped directly.

Some trace it back to the Vedic sun worship of the Rigveda. Legends link it to Sita, and to Karna of the Mahabharata, who was a son of Surya.""",
"""Huge crowds on river banks at sunset and dawn, bamboo baskets of fruit and thekua sweets, and folk songs. Millions of migrant workers travel home to Bihar for it.""",
note=HIN, days=4, tradition=HI)

H("basant-panchami", "Basant Panchami / Saraswati Puja", "💛", K, "hindu:basant_panchami", "India, Nepal, Bangladesh; kite-flying tradition in Punjab",
"""Basant Panchami, on the fifth day of the month of Magha, welcomes spring (vasant). It honours Saraswati, goddess of knowledge, music and the arts, and yellow is everywhere: clothes, sweets and the mustard fields in bloom. It is a lucky day for children to write their first letters (vidyarambh), and students put their books in front of the goddess.

In Punjab, on both sides of the border, it became a great kite festival. Lahore's kite festival was famous until Pakistan's courts banned kite-flying in 2007 after deaths from glass-coated kite strings.""",
"""Wearing yellow, Saraswati puja in schools and kite-flying.""",
note=HIN, tradition=HI)

H("guru-purnima", "Guru Purnima", "🙏", K, "hindu:guru_purnima", "Hindus, Buddhists and Jains in India and Nepal",
"""On the full moon of the month of Ashadha, students honour their teachers. For Hindus it is the birthday of Vyasa, the legendary sage who is said to have compiled the Vedas and written the Mahabharata, which is why it is also called Vyasa Purnima. For Buddhists it is the day the Buddha gave his first sermon at Sarnath after his enlightenment. For Jains it is when Mahavira took his first disciple.""",
"""Students and disciples honour their gurus. Schools, music teachers and yoga teachers all mark it.""",
note=HIN, tradition=HI)

H("thaipusam", "Thaipusam", "🦚", K, "hindu:thaipusam", "Tamil Hindus in Malaysia, Singapore, Mauritius, Sri Lanka and Tamil Nadu",
"""Thaipusam falls on the full moon (Pusam star) in the Tamil month of Thai. It celebrates the day the goddess Parvati gave her son Murugan, the god of war, a divine spear (vel) to defeat the demon Surapadman. Devotees pay vows by carrying a kavadi, a burden, which can be a simple pot of milk or an elaborate frame fixed to the body with dozens of hooks and skewers through the skin.

It is celebrated most dramatically in Malaysia, where more than a million people climb the 272 steps to the Batu Caves outside Kuala Lumpur.""",
"""Processions of kavadi carriers in trance, piercings, shaved heads and offerings of milk.""",
note=HIN, tradition=HI)

H("vaisakhi", "Vaisakhi", "🌾", K, "hindu:vaisakhi", "Punjab (India and Pakistan), Sikhs worldwide; also a solar new year in much of South Asia",
"""Vaisakhi was the spring harvest festival of Punjab and a solar new year long before Sikhism. For Sikhs it gained new meaning in 1699, when the tenth Guru, Gobind Singh, gathered followers at Anandpur Sahib. According to tradition he came out of a tent with a bloody sword and asked for someone willing to give their head. Five men stepped forward one by one. They came back alive in saffron robes as the Panj Pyare, the Five Beloved, the first members of the Khalsa, the community of initiated Sikhs who wear the five Ks.

It also has a dark memory: on Vaisakhi 1919, British troops under General Dyer fired on an unarmed crowd in Jallianwala Bagh in Amritsar and killed hundreds.""",
"""Nagar kirtan processions, bhangra, langar (free kitchens), and harvest fairs.""",
tradition=SI)

H("guru-nanak", "Guru Nanak Gurpurab", "🪯", K, "hindu:guru_nanak_jayanti", "Sikhs worldwide; a public holiday in India",
"""Guru Nanak (1469–1539), the founder of Sikhism, was born in Talwandi, now Nankana Sahib in Pakistan. At about 30 he disappeared while bathing in a river and came back three days later saying "There is no Hindu, there is no Muslim". He spent decades travelling across South Asia and possibly as far as Mecca and Baghdad, preaching one God, equality of all people and honest work, and he set up the shared kitchen, langar.

His birthday is celebrated on the full moon of the month of Kartik, in November, even though some early sources point to April.""",
"""A 48-hour unbroken reading of the Guru Granth Sahib (akhand path), processions, langar for all, and gurdwaras lit up. Pilgrims cross into Pakistan via the Kartarpur Corridor.""",
tradition=SI)

H("mahavir-jayanti", "Mahavir Jayanti", "🤲", K, "hindu:mahavir_jayanti", "Jains in India and worldwide",
"""Mahavira was the 24th and last tirthankara ("ford-maker") of Jainism. He was born as Prince Vardhamana in Bihar around 599 BC by tradition, though many historians place him about a century later. At 30 he gave up his throne and everything he owned and spent 12 years in silent meditation and strict asceticism before reaching enlightenment.

His teaching rests on ahimsa, non-violence to every living being, taken so far that monks sweep the path in front of them to avoid treading on insects, and on aparigraha, non-attachment. Gandhi was heavily influenced by Jain ideas of non-violence.""",
"""Processions with an idol of Mahavira, temple rituals, charity and fasting. Many animal-protection charities run events.""",
tradition=JA)

H("paryushana", "Samvatsari (Paryushana)", "🙏", K, "hindu:samvatsari_parva", "Jains",
"""Paryushana is the Jains' most important annual festival, 8 or 10 days of fasting, study and reflection during the monsoon season. The monsoon was when wandering Jain monks stayed in one place so they would not harm the many small creatures that come out with the rain.

It ends on Samvatsari, the day of universal forgiveness. Jains ask everyone they may have hurt during the year for forgiveness with the words "Micchami Dukkadam", "may all my wrongs be forgiven".""",
"""Fasting, the confession ritual pratikraman, and sending 'Micchami Dukkadam' to friends and family.""",
tradition=JA)

H("pohela-boishakh", "Pohela Boishakh (Bengali New Year)", "🐟", "Folk & cultural", "fixed:04-14", "Bangladesh (14 April), West Bengal and Tripura in India (14 or 15 April)",
"""Pohela Boishakh, the first day of the month of Boishakh, starts the Bengali year. A popular account says the Mughal emperor Akbar introduced the Bengali calendar in the 1580s to collect land taxes after the spring harvest, combining the Islamic lunar year with the Indian solar year. Merchants opened new account books (haal khata) and gave sweets to customers.

In Bangladesh it became a celebration of a secular Bengali identity shared by Muslims and Hindus. Since 1989 Dhaka University's art students have led the Mangal Shobhajatra procession with giant masks of animals and folk figures. UNESCO listed it in 2016. In 2025 it was renamed Barsha Baran Ananda Shobhajatra.""",
"""White and red clothes, panta bhat (soaked rice) with hilsa fish, the procession in Dhaka, and fairs everywhere.""",
tradition="Bengali")

H("vishu-puthandu", "Puthandu & Vishu (Tamil and Malayali New Year)", "🌼", "Folk & cultural", "hindu:puthandu", "Tamil Nadu, Sri Lanka's Tamils, Kerala (Vishu), Malaysia, Singapore",
"""Many South and Southeast Asian calendars start the new year when the sun enters Aries (Mesha) in the sidereal zodiac, around 13 to 15 April. Tamils call the day Puthandu. In Kerala it is Vishu, Assam has Bohag Bihu, Punjab Vaisakhi, Sri Lanka Aluth Avurudda, and Thailand, Laos, Cambodia and Myanmar have their water festivals.

In Kerala the first sight of the new year is meant to set the luck for the year. The night before, families set up the Vishukkani, an arrangement of rice, fruit, gold, coins, a mirror and golden konna flowers. At dawn everyone is led to it with their eyes closed, so that it is the first thing they see.""",
"""The Vishukkani and gifts of money to children (Vishukkaineetam) in Kerala. Kolam drawings and mango-pachadi in Tamil Nadu. The pachadi is a dish that is sweet, sour, bitter and salty, like life.""",
tradition=HI)

# ---------------- Buddhist ----------------
H("vesak", "Vesak (Buddha Day)", "☸️", K, "buddhist:vesak", "Buddhists; a public holiday in Sri Lanka, Thailand, Myanmar, Malaysia, Singapore, Indonesia, Nepal, India (Buddha Purnima), South Korea and elsewhere",
"""Vesak commemorates three events that Theravada tradition says all fell on the full moon of the month of Vesakha: the birth of Siddhartha Gautama in Lumbini, Nepal, his enlightenment under the Bodhi tree at Bodh Gaya, and his death and final nirvana (parinirvana) at Kushinagar at the age of 80. Historians date his life to roughly the 5th century BC.

In 1950 the World Fellowship of Buddhists, meeting in Sri Lanka, agreed to celebrate Vesak as the Buddha's birthday everywhere, and the UN recognised it in 1999. In practice countries still use different calendars, so the date varies. In East Asia, the Buddha's birthday is celebrated separately on the 8th day of the 4th lunar month.""",
"""Lanterns and pandals in Sri Lanka, temples where people bathe statues of the baby Buddha, releasing caged birds, vegetarian food, and free food stalls (dansal).""",
tradition=B)

H("buddha-birthday-ea", "Buddha's Birthday (East Asia)", "🏮", K, "chinese:4-8", "South Korea, Hong Kong, Macau, Taiwan, Vietnam (Phật Đản)",
"""In Mahayana countries the Buddha's birth is celebrated on the 8th day of the 4th lunar month, separately from his enlightenment. The legend says the newborn prince stood up, took seven steps with a lotus blooming under each, pointed one hand to heaven and the other to the earth, and said "I alone am the World-Honoured One". Nine dragons then bathed him with water from the sky.

That is why statues of the baby Buddha are bathed with sweet tea or scented water on this day.""",
"""In Seoul, the Yeondeunghoe lantern festival fills the streets with thousands of lotus lanterns. UNESCO listed it in 2020.""",
tradition=B)

H("bodhi-day", "Bodhi Day (Rōhatsu)", "🌳", K, "fixed:12-08", "Zen and other Mahayana Buddhists, especially in Japan",
"""Bodhi Day marks the Buddha's enlightenment. Tradition says that Siddhartha, after six years of extreme asceticism that nearly killed him, sat down under a pipal tree at Bodh Gaya and vowed not to rise until he understood the cause of suffering. After a night of meditation, and of resisting the demon Mara's temptations, he reached awakening as the morning star rose.

When Japan adopted the Gregorian calendar in 1873, it moved the traditional date, the 8th day of the 12th lunar month, to 8 December. In Zen monasteries the week before is the toughest retreat (sesshin) of the year.""",
"""Meditation, sometimes all night, readings, and decorating a ficus tree with lights. In Japan: Rōhatsu sesshin.""",
tradition=B)

H("losar", "Losar (Tibetan New Year)", "🏔️", K, "tibetan:losar", "Tibet, Bhutan, Nepal's Sherpa and Tibetan communities, Ladakh, Sikkim and Mongolian-influenced regions",
"""Losar is the Tibetan New Year on the Tibetan lunisolar calendar, usually in February. It is older than Buddhism in Tibet. It goes back to winter incense-burning ceremonies of the Bon religion, which over centuries merged with a harvest festival and Buddhist ritual. The calendar uses a 60-year cycle of 12 animals and five elements, like the Chinese one.

Before the new year, monasteries perform cham dances to drive away the evil of the old year, and homes are cleaned. On the second-to-last day people eat guthuk, a dumpling soup with hidden objects inside that tell your fortune: chilli for a sharp tongue, salt for laziness.""",
"""Prayer flags renewed, offerings, visits to monasteries, and the drink changkol made from chhaang (barley beer).""",
days=3, tradition=B)

H("tsagaan-sar", "Tsagaan Sar (Mongolian Lunar New Year)", "🐎", "Folk & cultural", "mongolian:tsagaan_sar", "Mongolia, Buryatia, Inner Mongolia",
"""Tsagaan Sar, the "white month" or "white moon", is Mongolia's lunar new year. It may go back to Genghis Khan's time or earlier. White food, dairy above all, stands for purity and a fresh start. Under the Mongolian People's Republic the Communist authorities discouraged it and tried to rename it as the herders' collective day, "Negdelchdiin bayar", but it was never abandoned, and it came back in full after 1990.

Elders are greeted with the zolgokh greeting: the younger person holds up their arms under the elder's elbows to show support, often holding a blue silk scarf (khadag).""",
"""Mountains of buuz (steamed dumplings), a ritual sheep's back, layered biscuits (ul boov), and visiting relatives, starting with the eldest.""",
days=3, tradition="Mongolian")

H("loy-krathong", "Loy Krathong", "🪷", "Folk & cultural", "thai:loy_krathong", "Thailand; similar festivals in Laos and Myanmar",
"""On the full moon of the twelfth Thai lunar month, Thais float a krathong, a small raft of banana leaves with flowers, candles and incense, on rivers and canals. The ritual thanks the water goddess Phra Mae Khongkha and lets go of grudges and bad luck. People often add a fingernail or a lock of hair.

Thai legend credits it to Nang Noppamas, a consort of a 13th-century Sukhothai king, but historians think that story was written in the 19th century. In Chiang Mai the festival merges with Yi Peng, when thousands of paper lanterns are released into the sky.""",
"""Floating krathongs, lanterns in the north, beauty contests named after Nang Noppamas, and fireworks.""",
tradition="Thai")

H("makha-bucha", "Makha Bucha", "🕯️", K, "thai:makha_bucha", "Thailand, Laos, Cambodia, Myanmar (Theravada Buddhists)",
"""Makha Bucha falls on the full moon of the third Thai lunar month. According to tradition, on that night 1,250 enlightened monks (arahants), all ordained by the Buddha himself, gathered spontaneously at the Veluvana monastery near Rajagaha without being summoned. The Buddha then gave them the Ovada Patimokkha, a summary of his teaching: avoid evil, do good, purify the mind.

King Mongkut (Rama IV) made it a royal ceremony in the 19th century, and it spread into a public holiday in Thailand.""",
"""Wian tian: walking three times clockwise around a temple at night with candles, flowers and incense. Merit-making and no alcohol sales.""",
tradition=B)

H("obon", "Obon", "🏮", "Folk & cultural", "fixed:08-13", "Japan (mid-August in most regions, July in Tokyo)",
"""Obon is the Japanese Buddhist festival of the ancestors, from the Sanskrit "ullambana". The story behind it is from the Ullambana Sutra. The monk Maudgalyayana (Mokuren), a disciple of the Buddha, used his powers to see his dead mother and found her suffering among the hungry ghosts. The Buddha told him to make offerings to the monks at the end of their summer retreat. His mother was freed, and he danced with joy, which is said to be the origin of the bon odori dance.

Spirits of the ancestors are believed to come home for three days. Families light welcome fires, visit graves and then send the spirits off with fires or floating lanterns.""",
"""Bon odori dances in every neighbourhood, Kyoto's huge mountainside bonfires (Gozan no Okuribi), lanterns floated on rivers, and the biggest travel rush of the summer.""",
days=4, tradition=B)
