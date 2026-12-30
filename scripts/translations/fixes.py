"""Words checked by hand in the automatic languages, written over machine/.

Most of them are about allergies, where a wrong word can hurt someone."""

COLUMNS = ['Meat and fish', 'Dairy', 'Eggs', 'Wheat', 'Nuts', 'Sesame', 'Contains', 'Sometimes', 'I do not eat', 'Stay']
ROWS = '''
ja|肉と魚|乳製品|卵|小麦|ナッツ|ごま|含むもの|含む場合あり|食べられないもの|とどまる
ko|고기와 생선|유제품|달걀|밀|견과류|참깨|포함|때때로 포함|먹지 않는 것|머무르기
pt|Carne e peixe|Laticínios|Ovos|Trigo|Nozes e castanhas|Gergelim|Contém|Às vezes|Não como|Ficar
hi|मांस और मछली|दूध से बनी चीज़ें|अंडे|गेहूं|मेवे|तिल|इसमें है|कभी-कभी|मैं नहीं खाता/खाती|रुकें
id|Daging dan ikan|Produk susu|Telur|Gandum|Kacang (almon, kenari, pinus)|Wijen|Mengandung|Kadang-kadang|Saya tidak makan|Tetap di sini
pl|Mięso i ryby|Nabiał|Jajka|Pszenica|Orzechy|Sezam|Zawiera|Czasami|Nie jem|Zostań
nl|Vlees en vis|Zuivel|Eieren|Tarwe|Noten|Sesam|Bevat|Soms|Ik eet geen|Blijven
uk|М’ясо та риба|Молочні продукти|Яйця|Пшениця|Горіхи|Кунжут|Містить|Іноді|Я не їм|Залишитися
fa|گوشت و ماهی|لبنیات|تخم‌مرغ|گندم|آجیل و مغزها|کنجد|دارای|گاهی|نمی‌خورم|ماندن
he|בשר ודגים|מוצרי חלב|ביצים|חיטה|אגוזים|שומשום|מכיל|לפעמים|אני לא אוכל/ת|להישאר
ur|گوشت اور مچھلی|دودھ کی چیزیں|انڈے|گندم|گری دار میوے|تل|شامل ہے|کبھی کبھی|میں نہیں کھاتا/کھاتی|رکیں
vi|Thịt và cá|Sữa và chế phẩm từ sữa|Trứng|Lúa mì|Các loại hạt|Mè (vừng)|Có chứa|Đôi khi|Tôi không ăn|Ở lại
th|เนื้อสัตว์และปลา|ผลิตภัณฑ์นม|ไข่|ข้าวสาลี|ถั่วเปลือกแข็ง|งา|มีส่วนผสมของ|บางครั้ง|ฉันไม่กิน|อยู่ต่อ
sv|Kött och fisk|Mjölkprodukter|Ägg|Vete|Nötter|Sesam|Innehåller|Ibland|Jag äter inte|Stanna
no|Kjøtt og fisk|Melkeprodukter|Egg|Hvete|Nøtter|Sesam|Inneholder|Noen ganger|Jeg spiser ikke|Bli
da|Kød og fisk|Mælkeprodukter|Æg|Hvede|Nødder|Sesam|Indeholder|Nogle gange|Jeg spiser ikke|Bliv
fi|Liha ja kala|Maitotuotteet|Kananmuna|Vehnä|Pähkinät|Seesami|Sisältää|Joskus|En syö|Jää
cs|Maso a ryby|Mléčné výrobky|Vejce|Pšenice|Ořechy|Sezam|Obsahuje|Někdy|Nejím|Zůstat
hu|Hús és hal|Tejtermék|Tojás|Búza|Diófélék|Szezám|Tartalmaz|Néha|Nem eszem|Maradok
ro|Carne și pește|Lactate|Ouă|Grâu|Nuci|Susan|Conține|Uneori|Nu mănânc|Rămân
el|Κρέας και ψάρι|Γαλακτοκομικά|Αυγά|Σιτάρι|Ξηροί καρποί|Σουσάμι|Περιέχει|Μερικές φορές|Δεν τρώω|Παραμονή
ms|Daging dan ikan|Produk tenusu|Telur|Gandum|Kekacang (badam, walnut, pain)|Bijan|Mengandungi|Kadang-kadang|Saya tidak makan|Kekal di sini
fil|Karne at isda|Gatas at mga produkto nito|Itlog|Trigo|Mga mani (almond, walnut, pine nut)|Linga|May|Minsan|Hindi ako kumakain ng|Manatili
bn|মাংস ও মাছ|দুগ্ধজাত খাবার|ডিম|গম|বাদাম|তিল|এতে আছে|কখনও কখনও|আমি খাই না|থাকুন
bg|Месо и риба|Млечни продукти|Яйца|Пшеница|Ядки|Сусам|Съдържа|Понякога|Не ям|Остани
sr|Месо и риба|Млечни производи|Јаја|Пшеница|Орашасти плодови|Сусам|Садржи|Понекад|Не једем|Остани
hr|Meso i riba|Mliječni proizvodi|Jaja|Pšenica|Orašasti plodovi|Sezam|Sadrži|Ponekad|Ne jedem|Ostani
sk|Mäso a ryby|Mliečne výrobky|Vajcia|Pšenica|Orechy|Sezam|Obsahuje|Niekedy|Nejem|Zostať
sl|Meso in ribe|Mlečni izdelki|Jajca|Pšenica|Oreščki|Sezam|Vsebuje|Včasih|Ne jem|Ostani
lt|Mėsa ir žuvis|Pieno produktai|Kiaušiniai|Kviečiai|Riešutai|Sezamas|Sudėtyje yra|Kartais|Nevalgau|Likti
lv|Gaļa un zivis|Piena produkti|Olas|Kvieši|Rieksti|Sezams|Satur|Dažreiz|Es neēdu|Palikt
et|Liha ja kala|Piimatooted|Munad|Nisu|Pähklid|Seesam|Sisaldab|Mõnikord|Ma ei söö|Jää
ca|Carn i peix|Lactis|Ous|Blat|Fruits secs|Sèsam|Conté|De vegades|No menjo|Quedar-se
sw|Nyama na samaki|Maziwa na bidhaa zake|Mayai|Ngano|Njugu (lozi, walnut)|Ufuta|Ina|Wakati mwingine|Sili|Baki
ta|இறைச்சி மற்றும் மீன்|பால் பொருட்கள்|முட்டை|கோதுமை|கொட்டைகள்|எள்|உள்ளது|சில நேரங்களில்|நான் சாப்பிடாதவை|இங்கேயே இரு
te|మాంసం మరియు చేప|పాల ఉత్పత్తులు|గుడ్లు|గోధుమ|గింజలు (బాదం, పిస్తా)|నువ్వులు|ఇందులో ఉన్నవి|కొన్నిసార్లు|నేను తిననివి|ఇక్కడే ఉండండి
ml|ഇറച്ചിയും മീനും|പാലുൽപ്പന്നങ്ങൾ|മുട്ട|ഗോതമ്പ്|നട്സ് (ബദാം, പിസ്ത)|എള്ള്|അടങ്ങിയിരിക്കുന്നു|ചിലപ്പോൾ|ഞാൻ കഴിക്കാത്തത്|ഇവിടെ തുടരുക
mr|मांस आणि मासे|दुग्धजन्य पदार्थ|अंडी|गहू|सुकामेवा (बदाम, पिस्ता)|तीळ|यात आहे|कधीकधी|मी खात नाही|थांबा
gu|માંસ અને માછલી|ડેરી ઉત્પાદનો|ઈંડા|ઘઉં|સૂકો મેવો (બદામ, પિસ્તા)|તલ|આમાં છે|ક્યારેક|હું ખાતો/ખાતી નથી|અહીં રહો
kn|ಮಾಂಸ ಮತ್ತು ಮೀನು|ಹಾಲಿನ ಉತ್ಪನ್ನಗಳು|ಮೊಟ್ಟೆ|ಗೋಧಿ|ಬೀಜಗಳು (ಬಾದಾಮಿ, ಪಿಸ್ತಾ)|ಎಳ್ಳು|ಇದರಲ್ಲಿದೆ|ಕೆಲವೊಮ್ಮೆ|ನಾನು ತಿನ್ನದಿರುವುದು|ಇಲ್ಲೇ ಇರಿ
pa|ਮਾਸ ਅਤੇ ਮੱਛੀ|ਦੁੱਧ ਤੋਂ ਬਣੀਆਂ ਚੀਜ਼ਾਂ|ਅੰਡੇ|ਕਣਕ|ਗਿਰੀਆਂ (ਬਦਾਮ, ਪਿਸਤਾ)|ਤਿਲ|ਇਸ ਵਿੱਚ ਹੈ|ਕਦੇ-ਕਦੇ|ਮੈਂ ਨਹੀਂ ਖਾਂਦਾ/ਖਾਂਦੀ|ਰੁਕੋ
is|Kjöt og fiskur|Mjólkurvörur|Egg|Hveiti|Hnetur|Sesam|Inniheldur|Stundum|Ég borða ekki|Vera áfram
zu|Inyama nenhlanzi|Imikhiqizo yobisi|Amaqanda|Ukolweni|Amantongomane (ama-almond, ama-walnut)|Isesame|Iqukethe|Kwesinye isikhathi|Angikudli|Hlala
sq|Mish dhe peshk|Bulmet|Vezë|Grurë|Arra dhe bajame|Susam|Përmban|Ndonjëherë|Nuk ha|Qëndro
bs|Meso i riba|Mliječni proizvodi|Jaja|Pšenica|Orašasti plodovi|Susam|Sadrži|Ponekad|Ne jedem|Ostani
mk|Месо и риба|Млечни производи|Јајца|Пченица|Јаткасти плодови|Сусам|Содржи|Понекогаш|Не јадам|Остани
az|Ət və balıq|Süd məhsulları|Yumurta|Buğda|Qoz-fındıq|Küncüt|Tərkibində var|Bəzən|Yemirəm|Qal
ka|ხორცი და თევზი|რძის პროდუქტები|კვერცხი|ხორბალი|თხილეული|სეზამი|შეიცავს|ზოგჯერ|არ ვჭამ|დარჩენა
hy|Միս և ձուկ|Կաթնամթերք|Ձու|Ցորեն|Ընկուզեղեն|Քունջութ|Պարունակում է|Երբեմն|Չեմ ուտում|Մնալ
kk|Ет пен балық|Сүт өнімдері|Жұмыртқа|Бидай|Жаңғақтар|Күнжіт|Құрамында бар|Кейде|Мен жемеймін|Қалу
af|Vleis en vis|Suiwelprodukte|Eiers|Koring|Neute|Sesam|Bevat|Soms|Ek eet nie|Bly
'''
FIXES = {r.split('|')[0]: dict(zip(COLUMNS, r.split('|')[1:])) for r in ROWS.strip().split('\n')}
# The words seen first, which mean little without the page around them.
LABELS = [
    'Vegan', 'All Jordan', 'JORDAN’S LIVING HERITAGE', 'Feed', 'Your story', 'Stories and feed', 'Organized trips',
    'On the road', 'Near me now', 'Following', 'Discover', 'Welcome, {0}', 'Day {0}',
]
LABEL_ROWS = '''
ja|ヴィーガン|ヨルダン全域|ヨルダンの生きた遺産|フィード|あなたのストーリー|ストーリーとフィード|ツアー|旅の途中で|今いる場所の近く|フォロー中|見つける|ようこそ、{0}さん|{0}日目
ko|비건|요르단 전체|요르단의 살아있는 유산|피드|내 스토리|스토리와 피드|단체 여행|여행길에서|지금 내 주변|팔로잉|둘러보기|{0}님, 환영합니다|{0}일차
pt|Vegano|Toda a Jordânia|O PATRIMÔNIO VIVO DA JORDÂNIA|Feed|Seu story|Stories e feed|Viagens organizadas|Na estrada|Perto de mim agora|Seguindo|Descobrir|Boas-vindas, {0}|Dia {0}
hi|वीगन|पूरा जॉर्डन|जॉर्डन की जीवंत विरासत|फ़ीड|आपकी स्टोरी|स्टोरी और फ़ीड|आयोजित यात्राएं|सफ़र में|अभी मेरे आस-पास|फ़ॉलोइंग|खोजें|स्वागत है, {0}|दिन {0}
id|Vegan|Seluruh Yordania|WARISAN HIDUP YORDANIA|Feed|Story Anda|Story dan feed|Tur terorganisir|Di perjalanan|Di dekat saya sekarang|Mengikuti|Jelajahi|Selamat datang, {0}|Hari {0}
pl|Wegańskie|Cała Jordania|ŻYWE DZIEDZICTWO JORDANII|Aktualności|Twoja relacja|Relacje i aktualności|Zorganizowane wycieczki|W drodze|Teraz w pobliżu|Obserwowani|Odkrywaj|Witaj, {0}|Dzień {0}
nl|Veganistisch|Heel Jordanië|HET LEVENDE ERFGOED VAN JORDANIË|Feed|Je verhaal|Verhalen en feed|Georganiseerde reizen|Onderweg|Nu in de buurt|Volgend|Ontdekken|Welkom, {0}|Dag {0}
uk|Веганське|Уся Йорданія|ЖИВА СПАДЩИНА ЙОРДАНІЇ|Стрічка|Ваша історія|Історії та стрічка|Організовані поїздки|У дорозі|Поруч зі мною|Підписки|Огляд|Вітаємо, {0}|День {0}
fa|وگان|سراسر اردن|میراث زندهٔ اردن|فید|استوری شما|استوری‌ها و فید|سفرهای گروهی|در راه|اکنون نزدیک من|دنبال‌شده‌ها|کشف|خوش آمدید، {0}|روز {0}
he|טבעוני|כל ירדן|המורשת החיה של ירדן|פיד|הסטורי שלך|סטוריז ופיד|טיולים מאורגנים|בדרכים|קרוב אליי עכשיו|במעקב|גילוי|ברוך הבא, {0}|יום {0}
ur|ویگن|پورا اردن|اردن کا زندہ ورثہ|فیڈ|آپ کی اسٹوری|اسٹوریز اور فیڈ|منظم سفر|سفر کے دوران|ابھی میرے قریب|فالوونگ|دریافت کریں|خوش آمدید، {0}|دن {0}
vi|Thuần chay|Toàn Jordan|DI SẢN SỐNG CỦA JORDAN|Bảng tin|Tin của bạn|Tin và bảng tin|Chuyến đi có tổ chức|Trên đường|Gần tôi lúc này|Đang theo dõi|Khám phá|Chào mừng, {0}|Ngày {0}
th|วีแกน|ทั่วจอร์แดน|มรดกที่มีชีวิตของจอร์แดน|ฟีด|สตอรี่ของคุณ|สตอรี่และฟีด|ทริปที่จัดไว้|ระหว่างเดินทาง|ใกล้ฉันตอนนี้|กำลังติดตาม|ค้นพบ|ยินดีต้อนรับ {0}|วันที่ {0}
sv|Veganskt|Hela Jordanien|JORDANIENS LEVANDE ARV|Flöde|Din händelse|Händelser och flöde|Organiserade resor|På vägen|Nära mig nu|Följer|Upptäck|Välkommen, {0}|Dag {0}
no|Vegansk|Hele Jordan|JORDANS LEVENDE KULTURARV|Feed|Din historie|Historier og feed|Organiserte turer|På veien|Nær meg nå|Følger|Oppdag|Velkommen, {0}|Dag {0}
da|Vegansk|Hele Jordan|JORDANS LEVENDE KULTURARV|Feed|Din historie|Historier og feed|Organiserede ture|På vejen|Tæt på mig nu|Følger|Udforsk|Velkommen, {0}|Dag {0}
fi|Vegaaninen|Koko Jordania|JORDANIAN ELÄVÄ PERINTÖ|Syöte|Tarinasi|Tarinat ja syöte|Järjestetyt matkat|Matkalla|Lähelläni nyt|Seuratut|Löydä|Tervetuloa, {0}|Päivä {0}
cs|Veganské|Celé Jordánsko|ŽIVÉ DĚDICTVÍ JORDÁNSKA|Příspěvky|Váš příběh|Příběhy a příspěvky|Organizované výlety|Na cestě|V mém okolí|Sledovaní|Objevovat|Vítejte, {0}|Den {0}
hu|Vegán|Egész Jordánia|JORDÁNIA ÉLŐ ÖRÖKSÉGE|Hírfolyam|Az Ön története|Történetek és hírfolyam|Szervezett utak|Úton|Most a közelemben|Követettek|Felfedezés|Üdvözöljük, {0}|{0}. nap
ro|Vegan|Toată Iordania|PATRIMONIUL VIU AL IORDANIEI|Flux|Povestea ta|Povești și flux|Excursii organizate|Pe drum|Lângă mine acum|Urmăriți|Descoperă|Bun venit, {0}|Ziua {0}
el|Βίγκαν|Όλη η Ιορδανία|Η ΖΩΝΤΑΝΗ ΚΛΗΡΟΝΟΜΙΑ ΤΗΣ ΙΟΡΔΑΝΙΑΣ|Ροή|Η ιστορία σας|Ιστορίες και ροή|Οργανωμένες εκδρομές|Στον δρόμο|Κοντά μου τώρα|Ακολουθείτε|Ανακαλύψτε|Καλώς ήρθατε, {0}|Ημέρα {0}
ms|Vegan|Seluruh Jordan|WARISAN HIDUP JORDAN|Suapan|Cerita anda|Cerita dan suapan|Lawatan berpandu|Dalam perjalanan|Berdekatan saya sekarang|Mengikuti|Terokai|Selamat datang, {0}|Hari {0}
fil|Vegan|Buong Jordan|ANG BUHAY NA PAMANA NG JORDAN|Feed|Story mo|Mga story at feed|Mga organisadong biyahe|Sa daan|Malapit sa akin ngayon|Sinusundan|Tuklasin|Maligayang pagdating, {0}|Araw {0}
bn|ভেগান|সমগ্র জর্ডান|জর্ডানের জীবন্ত ঐতিহ্য|ফিড|আপনার স্টোরি|স্টোরি ও ফিড|আয়োজিত ভ্রমণ|পথে|এখন আমার কাছে|অনুসরণ করছেন|আবিষ্কার|স্বাগতম, {0}|দিন {0}
bg|Веган|Цяла Йордания|ЖИВОТО НАСЛЕДСТВО НА ЙОРДАНИЯ|Новини|Вашата история|Истории и новини|Организирани пътувания|На път|Близо до мен сега|Последвани|Открийте|Добре дошли, {0}|Ден {0}
sr|Веганско|Цео Јордан|ЖИВО НАСЛЕЂЕ ЈОРДАНА|Објаве|Ваша прича|Приче и објаве|Организована путовања|На путу|Сада у близини|Пратите|Откријте|Добро дошли, {0}|Дан {0}
hr|Veganski|Cijeli Jordan|ŽIVA BAŠTINA JORDANA|Objave|Vaša priča|Priče i objave|Organizirana putovanja|Na putu|Sada u blizini|Pratite|Otkrijte|Dobro došli, {0}|Dan {0}
sk|Vegánske|Celé Jordánsko|ŽIVÉ DEDIČSTVO JORDÁNSKA|Príspevky|Váš príbeh|Príbehy a príspevky|Organizované výlety|Na ceste|V mojom okolí|Sledovaní|Objavovať|Vitajte, {0}|Deň {0}
sl|Vegansko|Vsa Jordanija|ŽIVA DEDIŠČINA JORDANIJE|Objave|Vaša zgodba|Zgodbe in objave|Organizirana potovanja|Na poti|Zdaj v bližini|Sledite|Odkrijte|Dobrodošli, {0}|{0}. dan
lt|Veganiška|Visa Jordanija|GYVASIS JORDANIJOS PAVELDAS|Naujienos|Jūsų istorija|Istorijos ir naujienos|Organizuotos kelionės|Kelyje|Dabar netoli manęs|Sekami|Atraskite|Sveiki, {0}|{0} diena
lv|Vegānisks|Visa Jordānija|JORDĀNIJAS DZĪVAIS MANTOJUMS|Plūsma|Jūsu stāsts|Stāsti un plūsma|Organizēti ceļojumi|Ceļā|Tagad man tuvumā|Seko|Atklājiet|Laipni lūdzam, {0}|{0}. diena
et|Vegan|Kogu Jordaania|JORDAANIA ELAV PÄRAND|Voog|Sinu lugu|Lood ja voog|Korraldatud reisid|Teel|Praegu minu lähedal|Jälgitavad|Avasta|Tere tulemast, {0}|{0}. päev
ca|Vegà|Tota Jordània|EL PATRIMONI VIU DE JORDÀNIA|Publicacions|La teva història|Històries i publicacions|Viatges organitzats|A la carretera|A prop meu ara|Seguint|Descobreix|Et donem la benvinguda, {0}|Dia {0}
sw|Vegani|Jordan yote|URITHI HAI WA JORDAN|Mlisho|Hadithi yako|Hadithi na mlisho|Safari zilizoandaliwa|Njiani|Karibu nami sasa|Unaowafuata|Gundua|Karibu, {0}|Siku ya {0}
ta|வீகன்|ஜோர்டான் முழுவதும்|ஜோர்டானின் வாழும் பாரம்பரியம்|பதிவுகள்|உங்கள் ஸ்டோரி|ஸ்டோரிகள் மற்றும் பதிவுகள்|ஏற்பாடு செய்யப்பட்ட பயணங்கள்|வழியில்|இப்போது எனக்கு அருகில்|பின்தொடர்பவை|கண்டறியுங்கள்|வரவேற்கிறோம், {0}|நாள் {0}
te|వీగన్|జోర్డాన్ అంతటా|జోర్డాన్ సజీవ వారసత్వం|ఫీడ్|మీ స్టోరీ|స్టోరీలు మరియు ఫీడ్|ఏర్పాటు చేసిన పర్యటనలు|దారిలో|ఇప్పుడు నా దగ్గర|అనుసరిస్తున్నవి|కనుగొనండి|స్వాగతం, {0}|రోజు {0}
ml|വീഗൻ|ജോർദാൻ മുഴുവൻ|ജോർദാന്റെ ജീവിക്കുന്ന പൈതൃകം|ഫീഡ്|നിങ്ങളുടെ സ്റ്റോറി|സ്റ്റോറികളും ഫീഡും|സംഘടിത യാത്രകൾ|യാത്രയിൽ|ഇപ്പോൾ എന്റെ അടുത്ത്|പിന്തുടരുന്നവർ|കണ്ടെത്തുക|സ്വാഗതം, {0}|ദിവസം {0}
mr|व्हीगन|संपूर्ण जॉर्डन|जॉर्डनचा जिवंत वारसा|फीड|तुमची स्टोरी|स्टोरी आणि फीड|आयोजित सहली|प्रवासात|आता माझ्या जवळ|फॉलो करत आहात|शोधा|स्वागत आहे, {0}|दिवस {0}
gu|વીગન|આખું જોર્ડન|જોર્ડનનો જીવંત વારસો|ફીડ|તમારી સ્ટોરી|સ્ટોરી અને ફીડ|આયોજિત પ્રવાસો|રસ્તામાં|અત્યારે મારી નજીક|ફૉલો કરો છો|શોધો|સ્વાગત છે, {0}|દિવસ {0}
kn|ವೀಗನ್|ಇಡೀ ಜೋರ್ಡಾನ್|ಜೋರ್ಡಾನ್‌ನ ಜೀವಂತ ಪರಂಪರೆ|ಫೀಡ್|ನಿಮ್ಮ ಸ್ಟೋರಿ|ಸ್ಟೋರಿಗಳು ಮತ್ತು ಫೀಡ್|ಆಯೋಜಿತ ಪ್ರವಾಸಗಳು|ದಾರಿಯಲ್ಲಿ|ಈಗ ನನ್ನ ಹತ್ತಿರ|ಅನುಸರಿಸುತ್ತಿರುವವರು|ಅನ್ವೇಷಿಸಿ|ಸ್ವಾಗತ, {0}|ದಿನ {0}
pa|ਵੀਗਨ|ਪੂਰਾ ਜਾਰਡਨ|ਜਾਰਡਨ ਦੀ ਜੀਵੰਤ ਵਿਰਾਸਤ|ਫੀਡ|ਤੁਹਾਡੀ ਸਟੋਰੀ|ਸਟੋਰੀਆਂ ਅਤੇ ਫੀਡ|ਆਯੋਜਿਤ ਯਾਤਰਾਵਾਂ|ਰਸਤੇ ਵਿੱਚ|ਹੁਣ ਮੇਰੇ ਨੇੜੇ|ਫਾਲੋ ਕਰ ਰਹੇ ਹੋ|ਖੋਜੋ|ਜੀ ਆਇਆਂ ਨੂੰ, {0}|ਦਿਨ {0}
is|Vegan|Öll Jórdanía|LIFANDI ARFLEIFÐ JÓRDANÍU|Streymi|Sagan þín|Sögur og streymi|Skipulagðar ferðir|Á leiðinni|Nálægt mér núna|Fylgist með|Uppgötva|Velkomin, {0}|Dagur {0}
zu|I-vegan|IJordani yonke|IFA ELIPHILAYO LASEJORDANI|Okuthunyelwe|Indaba yakho|Izindaba nokuthunyelwe|Uhambo oluhleliwe|Endleleni|Eduze kwami manje|Obalandelayo|Thola|Siyakwamukela, {0}|Usuku {0}
sq|Vegan|E gjithë Jordania|TRASHËGIMIA E GJALLË E JORDANISË|Postimet|Historia jote|Historitë dhe postimet|Udhëtime të organizuara|Në rrugë|Pranë meje tani|Po ndjek|Zbulo|Mirë se vini, {0}|Dita {0}
bs|Vegansko|Cijeli Jordan|ŽIVA BAŠTINA JORDANA|Objave|Vaša priča|Priče i objave|Organizovana putovanja|Na putu|Sada u blizini|Pratite|Otkrijte|Dobro došli, {0}|Dan {0}
mk|Веганско|Цел Јордан|ЖИВОТО НАСЛЕДСТВО НА ЈОРДАН|Објави|Вашата приказна|Приказни и објави|Организирани патувања|На пат|Сега во близина|Следите|Откријте|Добре дојдовте, {0}|Ден {0}
az|Veqan|Bütün İordaniya|İORDANİYANIN CANLI İRSİ|Lent|Hekayəniz|Hekayələr və lent|Təşkil olunmuş səfərlər|Yolda|İndi yaxınlığımda|İzlənilənlər|Kəşf edin|Xoş gəldiniz, {0}|Gün {0}
ka|ვეგანური|მთელი იორდანია|იორდანიის ცოცხალი მემკვიდრეობა|სიახლეები|თქვენი ისტორია|ისტორიები და სიახლეები|ორგანიზებული მოგზაურობები|გზაში|ახლა ჩემთან ახლოს|გამოწერილი|აღმოაჩინეთ|კეთილი იყოს თქვენი მობრძანება, {0}|დღე {0}
hy|Վեգան|Ամբողջ Հորդանանը|ՀՈՐԴԱՆԱՆԻ ԿԵՆԴԱՆԻ ԺԱՌԱՆԳՈՒԹՅՈՒՆԸ|Լրահոս|Ձեր պատմությունը|Պատմություններ և լրահոս|Կազմակերպված ուղևորություններ|Ճանապարհին|Հիմա ինձ մոտ|Հետևում եք|Բացահայտել|Բարի գալուստ, {0}|Օր {0}
kk|Веган|Бүкіл Иордания|ИОРДАНИЯНЫҢ ТІРІ МҰРАСЫ|Таспа|Сіздің сторис|Сторис және таспа|Ұйымдастырылған сапарлар|Жолда|Қазір жанымда|Жазылғандар|Табыңыз|Қош келдіңіз, {0}|{0}-күн
af|Vegan|Die hele Jordanië|JORDANIË SE LEWENDE ERFENIS|Voer|Jou storie|Stories en voer|Georganiseerde reise|Op pad|Nou naby my|Volg tans|Ontdek|Welkom, {0}|Dag {0}
'''
for row in LABEL_ROWS.strip().split('\n'):
    code, *words = row.split('|')
    assert len(words) == len(LABELS), code
    FIXES[code].update(zip(LABELS, words))
    FIXES[code]['Jordan Pass'] = 'Jordan Pass'  # the name of the product
CLOCK = ['Likely open until {0}', 'Opens at {0}', 'Likely open now']
CLOCK_ROWS = '''
ja|おそらく{0}まで営業|{0}に開店|おそらく営業中
ko|{0}까지 영업할 가능성 높음|{0}에 영업 시작|지금 영업 중일 가능성 높음
pt|Provavelmente aberto até {0}|Abre às {0}|Provavelmente aberto agora
hi|संभवतः {0} तक खुला|{0} पर खुलता है|संभवतः अभी खुला है
id|Kemungkinan buka hingga {0}|Buka pukul {0}|Kemungkinan buka sekarang
pl|Prawdopodobnie otwarte do {0}|Otwarcie o {0}|Prawdopodobnie teraz otwarte
nl|Waarschijnlijk open tot {0}|Gaat open om {0}|Waarschijnlijk nu open
uk|Ймовірно, відчинено до {0}|Відчиняється о {0}|Ймовірно, зараз відчинено
fa|احتمالاً تا {0} باز است|ساعت {0} باز می‌شود|احتمالاً اکنون باز است
he|כנראה פתוח עד {0}|נפתח בשעה {0}|כנראה פתוח עכשיו
ur|غالباً {0} تک کھلا ہے|{0} بجے کھلتا ہے|غالباً ابھی کھلا ہے
vi|Có thể mở cửa đến {0}|Mở cửa lúc {0}|Có thể đang mở cửa
th|น่าจะเปิดถึง {0}|เปิดเวลา {0}|น่าจะเปิดอยู่ตอนนี้
sv|Troligen öppet till {0}|Öppnar {0}|Troligen öppet nu
no|Sannsynligvis åpent til {0}|Åpner {0}|Sannsynligvis åpent nå
da|Sandsynligvis åbent til {0}|Åbner kl. {0}|Sandsynligvis åbent nu
fi|Todennäköisesti auki klo {0} asti|Avautuu klo {0}|Todennäköisesti auki nyt
cs|Pravděpodobně otevřeno do {0}|Otevírá v {0}|Pravděpodobně nyní otevřeno
hu|Valószínűleg nyitva eddig: {0}|Nyitás: {0}|Valószínűleg most nyitva
ro|Probabil deschis până la {0}|Se deschide la {0}|Probabil deschis acum
el|Πιθανότατα ανοιχτό έως {0}|Ανοίγει στις {0}|Πιθανότατα ανοιχτό τώρα
ms|Kemungkinan dibuka hingga {0}|Dibuka pada {0}|Kemungkinan dibuka sekarang
fil|Malamang bukas hanggang {0}|Magbubukas ng {0}|Malamang bukas ngayon
bn|সম্ভবত {0} পর্যন্ত খোলা|{0}-এ খোলে|সম্ভবত এখন খোলা
bg|Вероятно отворено до {0}|Отваря в {0}|Вероятно отворено сега
sr|Verovatno otvoreno do {0}|Otvara se u {0}|Verovatno je sada otvoreno
hr|Vjerojatno otvoreno do {0}|Otvara se u {0}|Vjerojatno je sada otvoreno
sk|Pravdepodobne otvorené do {0}|Otvára o {0}|Pravdepodobne teraz otvorené
sl|Verjetno odprto do {0}|Odpre se ob {0}|Verjetno je zdaj odprto
lt|Tikriausiai atidaryta iki {0}|Atidaroma {0}|Tikriausiai dabar atidaryta
lv|Visticamāk, atvērts līdz {0}|Atveras plkst. {0}|Visticamāk, tagad atvērts
et|Tõenäoliselt avatud kuni {0}|Avatakse kell {0}|Tõenäoliselt praegu avatud
ca|Probablement obert fins a les {0}|Obre a les {0}|Probablement obert ara
sw|Huenda iko wazi hadi {0}|Hufunguliwa {0}|Huenda iko wazi sasa
ta|{0} வரை திறந்திருக்கலாம்|{0} மணிக்குத் திறக்கும்|இப்போது திறந்திருக்கலாம்
te|{0} వరకు తెరిచి ఉండవచ్చు|{0}కి తెరుస్తారు|ఇప్పుడు తెరిచి ఉండవచ్చు
ml|{0} വരെ തുറന്നിരിക്കാം|{0}-ന് തുറക്കും|ഇപ്പോൾ തുറന്നിരിക്കാം
mr|बहुधा {0} पर्यंत उघडे|{0} वाजता उघडते|बहुधा आता उघडे आहे
gu|સંભવતઃ {0} સુધી ખુલ્લું|{0} વાગ્યે ખૂલે છે|સંભવતઃ અત્યારે ખુલ્લું
kn|ಬಹುಶಃ {0} ವರೆಗೆ ತೆರೆದಿರುತ್ತದೆ|{0} ಕ್ಕೆ ತೆರೆಯುತ್ತದೆ|ಬಹುಶಃ ಈಗ ತೆರೆದಿದೆ
pa|ਸ਼ਾਇਦ {0} ਤੱਕ ਖੁੱਲ੍ਹਾ|{0} ਵਜੇ ਖੁੱਲ੍ਹਦਾ ਹੈ|ਸ਼ਾਇਦ ਹੁਣ ਖੁੱਲ੍ਹਾ ਹੈ
sq|Ndoshta hapur deri në {0}|Hapet në {0}|Ndoshta hapur tani
bs|Vjerovatno otvoreno do {0}|Otvara se u {0}|Vjerovatno je sada otvoreno
mk|Веројатно отворено до {0}|Се отвора во {0}|Веројатно е отворено сега
az|Yəqin ki, {0}-dək açıqdır|Açılış: {0}|Yəqin ki, indi açıqdır
ka|სავარაუდოდ ღიაა {0}-მდე|იხსნება {0}-ზე|სავარაუდოდ ახლა ღიაა
hy|Հավանաբար բաց է մինչև {0}|Բացվում է {0}-ին|Հավանաբար հիմա բաց է
kk|{0} дейін ашық болуы мүмкін|{0} ашылады|Қазір ашық болуы мүмкін
af|Waarskynlik oop tot {0}|Open om {0}|Waarskynlik nou oop
'''
for row in CLOCK_ROWS.strip().split('\n'):
    code, *words = row.split('|')
    FIXES[code].update(zip(CLOCK, words))
MORE = {
    'ja': {'Seen': '既読', 'Say: {0}': '読み方：{0}'},
    'ko': {'Seen': '읽음', 'Say: {0}': '발음: {0}', 'Ask first: it depends on the cook.': '먼저 물어보세요. 요리사마다 다릅니다.'},
    'pl': {'Seen': 'Wyświetlono', 'Say: {0}': 'Wymowa: {0}', 'Turn left': 'Skręć w lewo', 'Turn right': 'Skręć w prawo'},
    'pt': {
        'Call 911': 'Ligar para o 911',
        'Location permission or GPS is unavailable. You can still call 911.':
            'A permissão de localização ou o GPS não está disponível. Você ainda pode ligar para o 911.',
        'Could not load your location or nearby services. You can still call 911.':
            'Não foi possível carregar sua localização ou os serviços próximos. Você ainda pode ligar para o 911.',
        'No matching mapped services within 50 km. Call 911 for urgent help.':
            'Nenhum serviço encontrado em um raio de 50 km. Ligue para o 911 se precisar de ajuda urgente.',
    },
    'fa': {'Say: {0}': 'تلفظ: {0}'},
}
MORE_LABELS = {
    'ka': {'Home': 'მთავარი', 'Discover': 'აღმოაჩინეთ', 'Activities': 'აქტივობები', 'Feed': 'სიახლეები', 'Map': 'რუკა', 'More': 'მეტი', 'Stories & discoveries': 'ისტორიები და აღმოჩენები', 'FEATURED DESTINATION': 'რეკომენდებული ადგილი', 'Explore destination': 'ადგილის გაცნობა', 'Explore the map': 'რუკის ნახვა', 'Plan your journey': 'დაგეგმეთ მოგზაურობა', 'Community': 'საზოგადოება', 'Chats': 'ჩათები', 'Travel wallet': 'სამოგზაურო საფულე', 'My itineraries': 'ჩემი მარშრუტები', 'Travel journal': 'მოგზაურობის დღიური', 'Offline pack': 'ოფლაინ პაკეტი', 'Road trip': 'მოგზაურობა ავტომობილით', 'Taste Jordan': 'იორდანიის გემო', 'Our picks': 'ჩვენი რჩეული', 'For you': 'თქვენთვის', 'Find people': 'იპოვეთ ადამიანები', 'Cancel': 'გაუქმება', 'Delete': 'წაშლა', 'Block': 'დაბლოკვა', 'Report': 'საჩივარი', 'Sign in': 'შესვლა', 'Sign up': 'რეგისტრაცია', 'Sign out': 'გასვლა', 'Directions': 'მარშრუტი', 'Plan a trip': 'მოგზაურობის დაგეგმვა', 'About this place': 'ამ ადგილის შესახებ', 'Likely closed now': 'სავარაუდოდ ახლა დახურულია', 'Menu guide': 'მენიუს გზამკვლევი', 'Language': 'ენა', 'Settings': 'პარამეტრები'},
    'az': {'Stories & discoveries': 'Hekayələr və kəşflər', 'FEATURED DESTINATION': 'SEÇİLMİŞ MƏKAN', 'Travel journal': 'Səyahət jurnalı', 'Offline pack': 'Oflayn paket', 'Taste Jordan': 'İordaniyanın dadı', 'Report': 'Şikayət et', 'Directions': 'İstiqamətlər', 'Plan a trip': 'Səyahət planla', 'About this place': 'Bu yer haqqında', 'Menu guide': 'Menyu bələdçisi'},
    'hy': {'Home': 'Գլխավոր', 'Activities': 'Զբաղմունքներ', 'Stories & discoveries': 'Պատմություններ և բացահայտումներ', 'FEATURED DESTINATION': 'ԸՆՏՐՎԱԾ ՎԱՅՐ', 'Explore destination': 'Բացահայտեք վայրը', 'Explore the map': 'Դիտեք քարտեզը', 'Chats': 'Զրույցներ', 'Travel wallet': 'Ճամփորդական դրամապանակ', 'Offline pack': 'Օֆլայն փաթեթ', 'Taste Jordan': 'Համտեսեք Հորդանանը', 'Block': 'Արգելափակել', 'Report': 'Բողոքել', 'Sign in': 'Մուտք գործել', 'Directions': 'Երթուղի', 'Plan a trip': 'Պլանավորեք ուղևորություն', 'Settings': 'Կարգավորումներ'},
    'kk': {'Discover': 'Зерттеу', 'Activities': 'Іс-шаралар', 'Stories & discoveries': 'Әңгімелер мен ашылулар', 'Your story': 'Сіздің сторисіңіз', 'FEATURED DESTINATION': 'ТАҢДАУЛЫ БАҒЫТ', 'Community': 'Қауымдастық', 'Chats': 'Чаттар', 'Near me now': 'Қазір жақын жерде', 'Following': 'Жазылымдар', 'Cancel': 'Бас тарту', 'Block': 'Бұғаттау', 'Report': 'Шағымдану', 'Sign up': 'Тіркелу', 'About this place': 'Бұл жер туралы', 'Likely closed now': 'Қазір жабық болуы мүмкін', 'Menu guide': 'Мәзір нұсқаулығы', 'Settings': 'Баптаулар'},
    'af': {'Feed': 'Nuus', 'FEATURED DESTINATION': 'UITGELIGTE BESTEMMING', 'Stories and feed': 'Stories en nuus', 'Travel wallet': 'Reisbeursie', 'Offline pack': 'Vanlyn pakket', 'Road trip': 'Padreis', 'Taste Jordan': 'Proe Jordanië', 'All Jordan': 'Hele Jordanië', 'Following': 'Volg', 'Delete': 'Skrap', 'Sign in': 'Meld aan', 'Sign out': 'Meld af', 'Directions': 'Roete', 'About this place': 'Oor hierdie plek', 'Likely closed now': 'Waarskynlik nou gesluit'},
    'bs': {'Chats': 'Razgovori', 'Our picks': 'Naši prijedlozi', 'Directions': 'Put', 'Menu guide': 'Vodič kroz jelovnik'},
    'sr': {'My itineraries': 'Moji planovi puta', 'Directions': 'Putanja', 'Menu guide': 'Vodič kroz jelovnik'},
    'et': {'Explore destination': 'Avasta sihtkoht', 'Explore the map': 'Vaata kaarti', 'Plan your journey': 'Planeeri oma reis', 'Community': 'Kogukond', 'Travel wallet': 'Reisirahakott', 'Taste Jordan': 'Maitse Jordaaniat', 'Block': 'Blokeeri', 'Report': 'Teata', 'Sign in': 'Logi sisse', 'Sign up': 'Registreeru', 'Directions': 'Teekond', 'Likely closed now': 'Tõenäoliselt praegu suletud'},
    'pa': {'Home': 'ਹੋਮ', 'Activities': 'ਗਤੀਵਿਧੀਆਂ', 'FEATURED DESTINATION': 'ਖ਼ਾਸ ਥਾਂ', 'Explore the map': 'ਨਕਸ਼ਾ ਦੇਖੋ', 'Community': 'ਭਾਈਚਾਰਾ', 'My itineraries': 'ਮੇਰੀਆਂ ਯੋਜਨਾਵਾਂ', 'Road trip': 'ਸੜਕੀ ਯਾਤਰਾ', 'Taste Jordan': 'ਜਾਰਡਨ ਦਾ ਸੁਆਦ', 'Our picks': 'ਸਾਡੀ ਚੋਣ', 'Following': 'ਫਾਲੋ ਕੀਤੇ', 'Directions': 'ਰਸਤਾ', 'Plan a trip': 'ਯਾਤਰਾ ਦੀ ਯੋਜਨਾ ਬਣਾਓ'},
    'mk': {'Travel wallet': 'Паричник за патување', 'Delete': 'Избриши', 'Report': 'Пријави', 'Directions': 'Насоки', 'Likely closed now': 'Веројатно сега е затворено', 'Menu guide': 'Водич за менито'},
    'sq': {'Map': 'Harta', 'Stories & discoveries': 'Histori dhe zbulime', 'FEATURED DESTINATION': 'DESTINACIONI I ZGJEDHUR', 'Explore the map': 'Eksploroni hartën', 'My itineraries': 'Itineraret e mia', 'Travel journal': 'Ditari i udhëtimit', 'Delete': 'Fshi', 'Sign out': 'Dil', 'Likely closed now': 'Ndoshta i mbyllur tani'},
    'ur': {'FEATURED DESTINATION': 'نمایاں مقام', 'Chats': 'چیٹس', 'Travel wallet': 'سفری والٹ', 'Offline pack': 'آف لائن پیک', 'Taste Jordan': 'اردن کا ذائقہ', 'Plan a trip': 'سفر کی منصوبہ بندی کریں', 'Menu guide': 'مینو گائیڈ', 'Plan your journey': 'اپنے سفر کی منصوبہ بندی کریں', 'Community': 'کمیونٹی', 'Explore the map': 'نقشہ دیکھیں'},
    'sv': {'Home': 'Hem', 'Community': 'Gemenskap'},
    'no': {'Menu guide': 'Menyguide', 'Road trip': 'Biltur', 'Travel wallet': 'Reiselommebok'},
    'fi': {'Travel wallet': 'Matkalompakko'},
    'hu': {'More': 'Továbbiak', 'For you': 'Önnek', 'Our picks': 'Ajánlataink', 'Taste Jordan': 'Jordánia ízei'},
    'th': {'Travel wallet': 'กระเป๋าเงินเดินทาง', 'Our picks': 'ตัวเลือกของเรา'},
    'vi': {'Travel wallet': 'Ví du lịch'},
    'fil': {'Home': 'Home', 'Activities': 'Mga aktibidad'},
    'lt': {'Likely closed now': 'Tikriausiai dabar uždaryta', 'FEATURED DESTINATION': 'REKOMENDUOJAMA VIETA', 'Taste Jordan': 'Paragaukite Jordanijos', 'Offline pack': 'Paketas be interneto'},
    'sk': {'FEATURED DESTINATION': 'ODPORÚČANÁ DESTINÁCIA', 'Home': 'Domov', 'Directions': 'Trasa', 'Menu guide': 'Sprievodca jedlami'},
    'sl': {'Report': 'Prijavi', 'Menu guide': 'Vodnik po jedilniku', 'Directions': 'Pot', 'Chats': 'Klepeti'},
    'hr': {'Home': 'Početna', 'Map': 'Karta', 'Report': 'Prijavi', 'Directions': 'Put'},
    'lv': {'Offline pack': 'Bezsaistes pakotne', 'Travel wallet': 'Ceļojumu maks', 'Taste Jordan': 'Izgaršojiet Jordāniju', 'Sign in': 'Pieslēgties'},
    'sw': {'Explore the map': 'Tazama ramani', 'Block': 'Zuia', 'Taste Jordan': 'Onja Jordan', 'Travel wallet': 'Pochi ya safari'},
    'te': {'Home': 'హోమ్', 'Sign up': 'సైన్ అప్ చేయండి'},
    'ml': {'Explore the map': 'മാപ്പ് കാണുക', 'Chats': 'ചാറ്റുകൾ', 'Taste Jordan': 'ജോർദാൻ രുചികൾ'},
    'mr': {'Offline pack': 'ऑफलाइन पॅक', 'Road trip': 'रोड ट्रिप', 'Travel wallet': 'प्रवास वॉलेट', 'Report': 'रिपोर्ट करा', 'Block': 'ब्लॉक करा', 'Taste Jordan': 'जॉर्डनची चव'},
    'gu': {'Offline pack': 'ઓફલાઇન પેક', 'Travel wallet': 'મુસાફરી વૉલેટ'},
    'kn': {'Offline pack': 'ಆಫ್\u200cಲೈನ್ ಪ್ಯಾಕ್', 'Taste Jordan': 'ಜೋರ್ಡಾನ್ ರುಚಿ', 'Block': 'ಬ್ಲಾಕ್ ಮಾಡಿ', 'Sign up': 'ಸೈನ್ ಅಪ್ ಮಾಡಿ', 'Travel wallet': 'ಪ್ರಯಾಣ ವಾಲೆಟ್', 'Travel journal': 'ಪ್ರಯಾಣ ದಿನಚರಿ'},
    'ta': {'Offline pack': 'ஆஃப்லைன் தொகுப்பு', 'Report': 'புகாரளி'},
    'bn': {'Chats': 'চ্যাট', 'Road trip': 'সড়ক ভ্রমণ', 'Travel wallet': 'ভ্রমণ ওয়ালেট'},
    'he': {'Road trip': 'טיול ברכב', 'Offline pack': 'חבילה לא מקוונת'},
    'el': {'Taste Jordan': 'Γευτείτε την Ιορδανία'},
    'ca': {'Taste Jordan': 'Tasta Jordània'},
    'ja': {'Travel wallet': '旅行ウォレット', 'Discover': '見つける', 'Directions': '行き方'},
    'ko': {'Near me now': '지금 내 주변', 'Our picks': '추천'},
    'pt': {'Stories & discoveries': 'Histórias e descobertas', 'Chats': 'Conversas'},
    'pl': {'Likely closed now': 'Prawdopodobnie teraz zamknięte'},
}
for code, words in [*MORE.items(), *MORE_LABELS.items()]:
    if code in FIXES:
        FIXES[code].update(words)
assert all(len(r.split('|')) == len(COLUMNS) + 1 for r in ROWS.strip().split('\n'))

# Words that say what happened or what a button does: wrong ones do harm.
STATUS = ['Pending', 'Declined', 'Block {0}', 'Open day route']
STATUS_ROWS = '''
af|Hangende|Afgekeur|Blokkeer {0}|Wys die dag se roete
az|Gözləmədə|Rədd edilib|{0} istifadəçisini blokla|Günün marşrutunu göstər
bg|Изчаква|Отхвърлено|Блокиране на {0}|Покажи маршрута за деня
bn|অপেক্ষমাণ|প্রত্যাখ্যান করা হয়েছে|{0}-কে ব্লক করুন|দিনের রুট দেখুন
bs|Na čekanju|Odbijeno|Blokiraj korisnika {0}|Prikaži rutu za taj dan
ca|Pendent|Rebutjada|Bloca {0}|Mostra la ruta del dia
cs|Čeká na odpověď|Odmítnuto|Zablokovat uživatele {0}|Zobrazit trasu dne
da|Afventer|Afvist|Bloker {0}|Vis dagens rute
el|Σε αναμονή|Απορρίφθηκε|Αποκλεισμός: {0}|Προβολή διαδρομής ημέρας
et|Ootel|Tagasi lükatud|Blokeeri kasutaja {0}|Näita päeva marsruuti
fa|در انتظار|رد شد|مسدود کردن {0}|نمایش مسیر روز
fi|Odottaa|Hylätty|Estä {0}|Näytä päivän reitti
fil|Naghihintay|Tinanggihan|I-block si {0}|Ipakita ang ruta para sa araw
gu|બાકી|નકારેલ|{0}ને બ્લોક કરો|દિવસનો માર્ગ બતાવો
he|ממתין|נדחה|חסימת {0}|הצגת המסלול של היום
hi|लंबित|अस्वीकृत|{0} को ब्लॉक करें|दिन का मार्ग दिखाएँ
hr|Na čekanju|Odbijeno|Blokiraj korisnika {0}|Prikaži rutu za taj dan
hu|Függőben|Elutasítva|{0} letiltása|A nap útvonalának megjelenítése
id|Menunggu|Ditolak|Blokir {0}|Tampilkan rute hari ini
ja|保留中|お断り済み|{0}をブロック|この日のルートを見る
kn|ಬಾಕಿ ಇದೆ|ನಿರಾಕರಿಸಲಾಗಿದೆ|{0} ಅವರನ್ನು ನಿರ್ಬಂಧಿಸಿ|ದಿನದ ಮಾರ್ಗವನ್ನು ತೋರಿಸಿ
ko|대기 중|거절됨|{0} 차단|이날의 경로 보기
lt|Laukiama|Atmesta|Blokuoti {0}|Rodyti dienos maršrutą
lv|Gaida atbildi|Noraidīts|Bloķēt {0}|Rādīt dienas maršrutu
mk|Во чекање|Одбиено|Блокирај го корисникот {0}|Прикажи ја рутата за денот
ml|കാത്തിരിക്കുന്നു|നിരസിച്ചു|{0} എന്നയാളെ ബ്ലോക്ക് ചെയ്യുക|ദിവസത്തെ റൂട്ട് കാണിക്കുക
mr|प्रलंबित|नाकारले|{0} यांना ब्लॉक करा|दिवसाचा मार्ग दाखवा
ms|Menunggu|Ditolak|Sekat {0}|Tunjukkan laluan hari itu
nl|In afwachting|Afgewezen|{0} blokkeren|Route van de dag tonen
no|Venter|Avslått|Blokker {0}|Vis dagens rute
pa|ਬਕਾਇਆ|ਨਾਮਨਜ਼ੂਰ|{0} ਨੂੰ ਬਲੌਕ ਕਰੋ|ਦਿਨ ਦਾ ਰਸਤਾ ਦਿਖਾਓ
pl|Oczekuje|Odrzucone|Zablokuj {0}|Pokaż trasę dnia
pt|Pendente|Recusado|Bloquear {0}|Mostrar o roteiro do dia
ro|În așteptare|Refuzat|Blochează pe {0}|Arată traseul zilei
sk|Čaká na odpoveď|Odmietnuté|Zablokovať používateľa {0}|Zobraziť trasu dňa
sl|Na čakanju|Zavrnjeno|Blokiraj uporabnika {0}|Prikaži pot dneva
sq|Në pritje|Refuzuar|Blloko {0}|Shfaq rrugën e ditës
sr|Na čekanju|Odbijeno|Blokiraj korisnika {0}|Prikaži rutu za taj dan
sv|Väntar|Avböjd|Blockera {0}|Visa dagens rutt
sw|Inasubiri|Imekataliwa|Zuia {0}|Onyesha njia ya siku
ta|நிலுவையில் உள்ளது|நிராகரிக்கப்பட்டது|{0}-ஐத் தடு|நாளின் வழியைக் காட்டு
te|పెండింగ్‌లో ఉంది|తిరస్కరించబడింది|{0}ను బ్లాక్ చేయండి|రోజు మార్గాన్ని చూపించు
th|รอดำเนินการ|ถูกปฏิเสธ|บล็อก {0}|แสดงเส้นทางของวัน
uk|Очікує|Відхилено|Заблокувати {0}|Показати маршрут дня
ur|زیر التوا|مسترد|{0} کو بلاک کریں|دن کا راستہ دکھائیں
vi|Đang chờ|Đã từ chối|Chặn {0}|Xem lộ trình trong ngày
'''
for row in STATUS_ROWS.strip().split('\n'):
    code, *words = row.split('|')
    FIXES[code].update(zip(STATUS, words))
BUTTONS = {
    'af': {'Open all day': 'Heeldag oop', 'Delete my account': 'Skrap my rekening', 'Delete post': 'Skrap plasing', 'Delete this plan?': 'Skrap hierdie plan?'},
    'az': {'Open all day': 'Bütün gün açıqdır', 'Delete this plan?': 'Bu plan silinsin?', 'Cancel this request?': 'Bu sorğu ləğv edilsin?', 'Cancel this event?': 'Bu tədbir ləğv edilsin?', 'Delete this entry?': 'Bu qeyd silinsin?', 'Cancel request': 'Sorğunu ləğv et'},
    'sq': {'Plan deleted.': 'Plani u fshi.', 'Opens a card in Arabic to show the waiter.': 'Hap një kartë në arabisht për t’ia treguar kamerierit.'},
    'mk': {'Opens a card in Arabic to show the waiter.': 'Отвора картичка на арапски што можете да му ја покажете на келнерот.'},
    'bs': {'You cancelled this request': 'Otkazali ste ovaj zahtjev', 'Cancel this request?': 'Otkazati ovaj zahtjev?', 'Cancel reservation': 'Otkaži rezervaciju'},
    'hr': {'You cancelled this request': 'Otkazali ste ovaj zahtjev', 'Cancel reservation': 'Otkaži rezervaciju'},
    'sr': {'You cancelled this request': 'Otkazali ste ovaj zahtev', 'Cancel this request?': 'Otkazati ovaj zahtev?', 'Cancel this event?': 'Otkazati ovaj događaj?', 'Delete this entry?': 'Obrisati ovaj unos?', 'Delete plan': 'Obriši plan', 'Decline': 'Odbij'},
    'et': {'It is deleted for everyone and cannot be brought back.': 'See kustutatakse kõigi jaoks ja seda ei saa taastada.', 'You cancelled this request': 'Tühistasite selle taotluse', 'Rejected': 'Tagasi lükatud'},
    'ja': {'Decline': '断る', 'Estimated Amman meals: {0}.': 'アンマンでの食費の目安：{0}'},
    'te': {'Estimated Amman meals: {0}.': 'అమ్మాన్‌లో భోజన ఖర్చు అంచనా: {0}'},
    'mr': {'Estimated Amman meals: {0}.': 'अम्मानमधील जेवणाचा अंदाजे खर्च: {0}'},
    'kn': {'Estimated Amman meals: {0}.': 'ಅಮ್ಮಾನ್‌ನಲ್ಲಿ ಊಟದ ಅಂದಾಜು ವೆಚ್ಚ: {0}'},
    'no': {'Call 911': 'Ring 911'},
    'fil': {'Rejected': 'Tinanggihan'},
    'el': {'You cancelled this request': 'Ακυρώσατε αυτό το αίτημα'},
    'sl': {'Cancel reservation': 'Prekliči rezervacijo'},
    'bn': {'Decline': 'প্রত্যাখ্যান করুন', 'Rejected': 'প্রত্যাখ্যাত'},
    'hu': {'Delete this plan?': 'Törli ezt a tervet?'},
}
for code, words in BUTTONS.items():
    FIXES[code].update(words)

# The counters and the button on every profile.
PROFILE_ROWS = '''
af|plasings|volgers|volg|Volg
az|paylaşımlar|izləyicilər|izlənilənlər|İzlə
bg|публикации|последователи|последвани|Последвай
bn|পোস্ট|অনুসরণকারী|অনুসরণ করছেন|অনুসরণ করুন
bs|objave|pratioci|praćeni|Prati
ca|publicacions|seguidors|seguint|Segueix
cs|příspěvky|sledující|sledovaní|Sledovat
da|opslag|følgere|følger|Følg
el|δημοσιεύσεις|ακόλουθοι|ακολουθείτε|Ακολουθήστε
et|postitused|jälgijad|jälgitavad|Jälgi
fa|پست‌ها|دنبال‌کنندگان|دنبال‌شده‌ها|دنبال کردن
fi|julkaisut|seuraajat|seuratut|Seuraa
fil|mga post|mga tagasunod|sinusundan|Sundan
gu|પોસ્ટ|ફોલોઅર્સ|ફોલોઇંગ|ફોલો કરો
he|פוסטים|עוקבים|במעקב|מעקב
hi|पोस्ट|फ़ॉलोअर|फ़ॉलोइंग|फ़ॉलो करें
hr|objave|pratitelji|praćeni|Prati
hu|bejegyzések|követők|követettek|Követés
id|postingan|pengikut|mengikuti|Ikuti
ja|投稿|フォロワー|フォロー中|フォロー
kn|ಪೋಸ್ಟ್‌ಗಳು|ಫಾಲೋವರ್‌ಗಳು|ಫಾಲೋಯಿಂಗ್|ಫಾಲೋ ಮಾಡಿ
ko|게시물|팔로워|팔로잉|팔로우
lt|įrašai|sekėjai|sekami|Sekti
lv|ieraksti|sekotāji|seko|Sekot
mk|објави|следбеници|следи|Следи
ml|പോസ്റ്റുകൾ|ഫോളോവേഴ്സ്|ഫോളോ ചെയ്യുന്നവർ|ഫോളോ ചെയ്യുക
mr|पोस्ट|फॉलोअर्स|फॉलोइंग|फॉलो करा
ms|siaran|pengikut|mengikuti|Ikuti
nl|berichten|volgers|volgend|Volgen
no|innlegg|følgere|følger|Følg
pa|ਪੋਸਟਾਂ|ਫਾਲੋਅਰ|ਫਾਲੋਇੰਗ|ਫਾਲੋ ਕਰੋ
pl|posty|obserwujący|obserwowani|Obserwuj
pt|publicações|seguidores|seguindo|Seguir
ro|postări|urmăritori|urmăriți|Urmărește
sk|príspevky|sledujúci|sledovaní|Sledovať
sl|objave|sledilci|sledeni|Sledi
sq|postime|ndjekës|po ndjek|Ndiq
sr|objave|pratioci|praćeni|Prati
sv|inlägg|följare|följer|Följ
sw|machapisho|wafuasi|unaofuata|Fuata
ta|பதிவுகள்|பின்தொடர்பவர்கள்|பின்தொடர்பவை|பின்தொடர்
te|పోస్ట్‌లు|అనుచరులు|అనుసరిస్తున్నవి|అనుసరించండి
th|โพสต์|ผู้ติดตาม|กำลังติดตาม|ติดตาม
uk|дописи|підписники|підписки|Підписатися
ur|پوسٹس|فالوورز|فالونگ|فالو کریں
vi|bài viết|người theo dõi|đang theo dõi|Theo dõi
'''
for row in PROFILE_ROWS.strip().split('\n'):
    code, posts, followers, following, follow = row.split('|')
    FIXES[code].update({
        'posts': posts, 'followers': followers, 'following': following, 'Follow': follow,
        'Followers': followers[0].upper() + followers[1:], 'Following': following[0].upper() + following[1:]})
# Short enough for the bar at the bottom.
for code, word in {'bs': 'Početna', 'el': 'Αρχική', 'lt': 'Pradžia', 'mk': 'Почетна', 'pl': 'Start', 'pt': 'Início', 'sq': 'Kreu', 'sr': 'Početna'}.items():
    FIXES[code]['Home'] = word

# Prices, distances and roads: the value already holds "35 JOD", "4 km" or a road.
VALUE_ROWS = '''
af|Die pas bespaar jou {0}|Om by elke hek te betaal is {0} goedkoper|Bestuur|Naaste OTM|In jou reis|Begin op|By die sirkel, neem die uitgang
az|Bilet sizə {0} qənaət etdirir|Hər girişdə ayrıca ödəmək {0} ucuzdur|Maşınla|Ən yaxın bankomat|Səfərinizdə|Başlayın|Dairəvi yolda çıxın
bg|Пропускът ви спестява {0}|Плащането на всеки вход е с {0} по-евтино|С кола|Най-близък банкомат|Във вашето пътуване|Тръгнете по|На кръговото излезте
bn|পাসটি আপনার {0} বাঁচায়|প্রতিটি গেটে আলাদা টাকা দিলে {0} কম লাগে|গাড়িতে|নিকটতম এটিএম|আপনার ভ্রমণে আছে|শুরু করুন|গোলচত্বরে বের হন
bs|Propusnica vam štedi {0}|Plaćanje na svakom ulazu je {0} jeftinije|Vožnja|Najbliži bankomat|U vašem putovanju|Krenite na|Na kružnom toku izađite
ca|El passi us estalvia {0}|Pagar a cada entrada surt {0} més barat|En cotxe|Caixer més proper|Al vostre viatge|Comenceu per|A la rotonda, sortiu
cs|Karta vám ušetří {0}|Platit u každého vstupu je o {0} levnější|Autem|Nejbližší bankomat|Ve vaší cestě|Začněte na|Na kruhovém objezdu sjeďte
da|Passet sparer dig {0}|Det er {0} billigere at betale ved hver indgang|Kørsel|Nærmeste hæveautomat|På din rejse|Start på|Kør ud af rundkørslen
el|Η κάρτα σάς εξοικονομεί {0}|Η πληρωμή σε κάθε είσοδο είναι φθηνότερη κατά {0}|Οδήγηση|Πλησιέστερο ΑΤΜ|Στο ταξίδι σας|Ξεκινήστε από|Στον κυκλικό κόμβο, βγείτε
et|Pass säästab teile {0}|Igas väravas eraldi maksmine on {0} võrra odavam|Autoga|Lähim sularahaautomaat|Teie reisil|Alustage|Ringteelt sõitke välja
fa|این کارت {0} برای شما صرفه‌جویی می‌کند|پرداخت جداگانه در هر ورودی {0} ارزان‌تر است|رانندگی|نزدیک‌ترین خودپرداز|در سفر شما|شروع از|در میدان خارج شوید
fi|Passi säästää sinulta {0}|Maksaminen joka portilla on {0} halvempaa|Ajomatka|Lähin pankkiautomaatti|Matkallasi|Aloita|Poistu liikenneympyrästä
fil|Makakatipid ka ng {0} sa pass|Mas mura ng {0} ang magbayad sa bawat pasukan|Pagmamaneho|Pinakamalapit na ATM|Kasama sa biyahe mo|Magsimula sa|Sa rotonda, lumabas
gu|પાસથી તમારા {0} બચે છે|દરેક ગેટ પર અલગ ચૂકવવું {0} સસ્તું છે|કારથી|સૌથી નજીકનું એટીએમ|તમારી યાત્રામાં|શરૂ કરો|ગોળ ચક્કર પર બહાર નીકળો
he|הכרטיס חוסך לך {0}|תשלום בכל כניסה בנפרד זול יותר ב-{0}|נסיעה|הכספומט הקרוב|בטיול שלך|התחילו ב|בכיכר, צאו
hi|पास से आपके {0} बचते हैं|हर गेट पर अलग भुगतान करना {0} सस्ता है|गाड़ी से|निकटतम एटीएम|आपकी यात्रा में|शुरू करें|गोल चक्कर से बाहर निकलें
hr|Propusnica vam štedi {0}|Plaćanje na svakom ulazu je {0} jeftinije|Vožnja|Najbliži bankomat|U vašem putovanju|Krenite na|Na kružnom toku izađite
hu|A bérlet megtakarítása: {0}|A kapuknál külön fizetni ennyivel olcsóbb: {0}|Autóval|Legközelebbi ATM|Az utazásában|Indulás|A körforgalomból hajtson ki
id|Kartu ini menghemat {0}|Membayar di setiap gerbang lebih murah {0}|Berkendara|ATM terdekat|Dalam perjalanan Anda|Mulai di|Di bundaran, keluar
ja|パスで {0} お得になります|各ゲートで個別に払うほうが {0} 安くなります|車で|最寄りのATM|旅程に含まれる場所|出発|ロータリーを出る
kn|ಪಾಸ್‌ನಿಂದ ನಿಮಗೆ {0} ಉಳಿತಾಯ|ಪ್ರತಿ ಗೇಟ್‌ನಲ್ಲಿ ಪ್ರತ್ಯೇಕವಾಗಿ ಪಾವತಿಸುವುದು {0} ಅಗ್ಗ|ಕಾರಿನಲ್ಲಿ|ಹತ್ತಿರದ ಎಟಿಎಂ|ನಿಮ್ಮ ಪ್ರವಾಸದಲ್ಲಿ|ಪ್ರಾರಂಭಿಸಿ|ವೃತ್ತದಲ್ಲಿ ಹೊರಗೆ ಬನ್ನಿ
ko|패스로 {0} 절약됩니다|입구마다 따로 내는 편이 {0} 더 저렴합니다|자동차|가장 가까운 ATM|여행에 포함된 곳|출발|회전교차로에서 나가기
lt|Su leidimu sutaupote {0}|Mokėti prie kiekvienų vartų pigiau: {0}|Automobiliu|Artimiausias bankomatas|Jūsų kelionėje|Pradėkite|Žiede išvažiuokite
lv|Ar karti jūs ietaupāt {0}|Maksāt pie katras ieejas ir lētāk par {0}|Ar auto|Tuvākais bankomāts|Jūsu ceļojumā|Sāciet|Aplī izbrauciet
mk|Пропусницата ви заштедува {0}|Плаќањето на секој влез е поевтино за {0}|Со автомобил|Најблизок банкомат|Во вашето патување|Тргнете по|На кружниот тек излезете
ml|പാസ് നിങ്ങൾക്ക് {0} ലാഭിച്ചുതരുന്നു|ഓരോ ഗേറ്റിലും വെവ്വേറെ പണം നൽകുന്നത് {0} കുറവാണ്|കാറിൽ|ഏറ്റവും അടുത്ത എടിഎം|നിങ്ങളുടെ യാത്രയിൽ|തുടങ്ങുക|റൗണ്ട് എബൗട്ടിൽ പുറത്തേക്ക്
mr|पासमुळे तुमचे {0} वाचतात|प्रत्येक गेटवर वेगळे पैसे देणे {0} स्वस्त आहे|गाडीने|सर्वात जवळचे एटीएम|तुमच्या प्रवासात|सुरुवात करा|गोल चौकातून बाहेर पडा
ms|Pas ini menjimatkan {0}|Membayar di setiap pintu masuk lebih murah {0}|Memandu|ATM terdekat|Dalam perjalanan anda|Mula di|Di bulatan, keluar
nl|De pas bespaart u {0}|Bij elke ingang betalen is {0} goedkoper|Rijden|Dichtstbijzijnde geldautomaat|In uw reis|Start op|Verlaat de rotonde
no|Passet sparer deg {0}|Det er {0} billigere å betale ved hver inngang|Kjøring|Nærmeste minibank|På reisen din|Start på|Kjør ut av rundkjøringen
pa|ਪਾਸ ਨਾਲ ਤੁਹਾਡੇ {0} ਬਚਦੇ ਹਨ|ਹਰ ਗੇਟ 'ਤੇ ਵੱਖਰਾ ਭੁਗਤਾਨ ਕਰਨਾ {0} ਸਸਤਾ ਹੈ|ਗੱਡੀ ਰਾਹੀਂ|ਸਭ ਤੋਂ ਨੇੜਲਾ ਏਟੀਐਮ|ਤੁਹਾਡੀ ਯਾਤਰਾ ਵਿੱਚ|ਸ਼ੁਰੂ ਕਰੋ|ਗੋਲ ਚੱਕਰ ਤੋਂ ਬਾਹਰ ਨਿਕਲੋ
pl|Karta pozwala zaoszczędzić {0}|Płacenie przy każdym wejściu jest tańsze o {0}|Samochodem|Najbliższy bankomat|W Twojej podróży|Zacznij na|Na rondzie zjedź
pt|O passe economiza {0}|Pagar em cada entrada sai {0} mais barato|De carro|Caixa eletrônico mais próximo|Na sua viagem|Comece em|Na rotatória, saia
ro|Permisul vă economisește {0}|Plata la fiecare intrare este mai ieftină cu {0}|Cu mașina|Cel mai apropiat bancomat|În călătoria dvs.|Porniți pe|În sensul giratoriu, ieșiți
sk|Karta vám ušetrí {0}|Platiť pri každom vstupe je o {0} lacnejšie|Autom|Najbližší bankomat|Vo vašej ceste|Začnite na|Na kruhovom objazde odbočte von
sl|Vstopnica vam prihrani {0}|Plačilo pri vsakem vhodu je ceneje za {0}|Z avtom|Najbližji bankomat|Na vašem potovanju|Začnite na|V krožišču zapeljite ven
sq|Karta ju kursen {0}|Pagesa në çdo hyrje është {0} më e lirë|Me makinë|Bankomati më i afërt|Në udhëtimin tuaj|Nisuni në|Në rrethrrotullim, dilni
sr|Propusnica vam štedi {0}|Plaćanje na svakom ulazu je {0} jeftinije|Vožnja|Najbliži bankomat|U vašem putovanju|Krenite na|Na kružnom toku izađite
sv|Passet sparar dig {0}|Det är {0} billigare att betala vid varje ingång|Bilresa|Närmaste bankomat|På din resa|Starta på|Kör ut ur rondellen
sw|Pasi inakuokolea {0}|Kulipa kila lango ni nafuu kwa {0}|Kwa gari|ATM iliyo karibu zaidi|Katika safari yako|Anza kwenye|Kwenye mzunguko, toka
ta|இந்த பாஸ் உங்களுக்கு {0} மிச்சப்படுத்துகிறது|ஒவ்வொரு வாயிலிலும் தனியாகச் செலுத்துவது {0} மலிவு|காரில்|அருகிலுள்ள ஏடிஎம்|உங்கள் பயணத்தில்|தொடங்கவும்|சுற்றுச்சந்தியில் வெளியேறவும்
te|ఈ పాస్‌తో మీకు {0} ఆదా|ప్రతి గేటు వద్ద విడిగా చెల్లించడం {0} చౌక|కారులో|దగ్గరి ఏటీఎం|మీ ప్రయాణంలో|ప్రారంభించండి|రౌండబౌట్ వద్ద బయటకు వెళ్లండి
th|บัตรนี้ช่วยให้คุณประหยัด {0}|จ่ายแยกที่แต่ละประตูถูกกว่า {0}|ขับรถ|ตู้เอทีเอ็มที่ใกล้ที่สุด|ในทริปของคุณ|เริ่มที่|ที่วงเวียน ให้ออก
uk|Перепустка заощаджує вам {0}|Платити на кожному вході дешевше на {0}|Автомобілем|Найближчий банкомат|У вашій подорожі|Почніть на|На кільці виїжджайте
ur|یہ پاس آپ کے {0} بچاتا ہے|ہر گیٹ پر الگ ادائیگی {0} سستی ہے|گاڑی سے|قریب ترین اے ٹی ایم|آپ کے سفر میں|شروع کریں|گول چکر سے باہر نکلیں
vi|Thẻ giúp bạn tiết kiệm {0}|Trả tiền ở từng cổng rẻ hơn {0}|Lái xe|ATM gần nhất|Trong chuyến đi của bạn|Bắt đầu tại|Ở vòng xuyến, đi ra
'''
for row in VALUE_ROWS.strip().split('\n'):
    code, saves, gates, driving, atm, trip, start, circle = row.split('|')
    FIXES[code].update({
        'The pass saves you {0}': saves, 'Paying at each gate is {0} cheaper': gates,
        'Driving: {0}, about {1}': driving + ': {0}, ~{1}',
        'Nearest ATM on the map: {0}, {1} away. Tap for directions.': atm + ': {0} · {1}',
        'Your trip includes {0}': trip + ': {0}', 'Start on {0}': start + ': {0}',
        'At the roundabout, exit{0}': circle + '{0}', ' onto {0}': ' → {0}'})

SHORT = {
    'el': {'Unblock': 'Άρση αποκλεισμού'},
    'sr': {'Unblock': 'Odblokiraj', 'Like': 'Sviđa mi se', 'Share': 'Podeli', 'View': 'Pogledaj'},
    'bs': {'Unblock': 'Odblokiraj', 'Like': 'Sviđa mi se', 'View': 'Pogledaj'},
    'hr': {'Unblock': 'Odblokiraj', 'View': 'Pogledaj'},
    'sl': {'Unblock': 'Odblokiraj', 'Email': 'E-pošta', 'Story': 'Zgodba'},
    'sk': {'Unblock': 'Odblokovať', 'Like': 'Páči sa mi', 'Email': 'E-mail', 'Story': 'Príbeh', 'View': 'Zobraziť'},
    'te': {'Unblock': 'అన్\u200cబ్లాక్ చేయండి', 'Email': 'ఇమెయిల్', 'View': 'చూడండి'},
    'fil': {'Unblock': 'I-unblock'},
    'sq': {'Unblock': 'Zhblloko', 'Guests': 'Të ftuarit', 'Story': 'Histori', 'View': 'Shiko'},
    'mk': {'Like': 'Ми се допаѓа'},
    'sw': {'Like': 'Penda'},
    'et': {'Like': 'Meeldib', 'Story': 'Lugu', 'View': 'Vaata'},
    'kn': {'Like': 'ಇಷ್ಟ', 'Email': 'ಇಮೇಲ್', 'Story': 'ಸ್ಟೋರಿ', 'View': 'ವೀಕ್ಷಿಸಿ'},
    'lt': {'Share': 'Dalintis', 'Email': 'El. paštas', 'Story': 'Istorija'},
    'az': {'Email': 'E-poçt', 'Story': 'Hekayə', 'Try again': 'Yenidən cəhd edin', 'View': 'Bax'},
    'bn': {'Email': 'ইমেইল', 'Story': 'স্টোরি', 'View': 'দেখুন'},
    'fi': {'Email': 'Sähköposti', 'Story': 'Tarina', 'View': 'Näytä'},
    'ro': {'Email': 'E-mail', 'View': 'Vezi'},
    'sv': {'Email': 'E-post', 'Story': 'Berättelse', 'View': 'Visa'},
    'th': {'Email': 'อีเมล', 'Guests': 'ผู้มาเยือน', 'View': 'ดู'},
    'uk': {'Email': 'Електронна пошта', 'View': 'Переглянути'},
    'ja': {'Guests': '人数'},
    'pt': {'Guests': 'Convidados', 'View': 'Ver'},
    'ca': {'Guests': 'Convidats', 'View': 'Veure'},
    'hi': {'Guests': 'अतिथि', 'View': 'देखें'},
    'hu': {'Story': 'Történet'},
    'vi': {'Story': 'Tin'},
    'mr': {'Story': 'स्टोरी', 'View': 'पहा'},
    'nl': {'Story': 'Story', 'View': 'Bekijken'},
    'ml': {'Try again': 'വീണ്ടും ശ്രമിക്കുക'},
    'af': {'View': 'Bekyk'},
    'cs': {'View': 'Zobrazit'},
    'da': {'View': 'Vis'},
    'id': {'View': 'Lihat'},
    'lv': {'View': 'Skatīt'},
    'ms': {'View': 'Lihat'},
    'no': {'View': 'Vis'},
    'pl': {'View': 'Zobacz'},
    'ta': {'View': 'பார்'},
    'ur': {'View': 'دیکھیں'},
    'he': {'View': 'הצג'},
    'pa': {'Message': 'ਸੁਨੇਹਾ'},
}
for code, words in SHORT.items():
    FIXES[code].update(words)

DRIVING = {
    # Longer safety texts.
    'af': {'Make a U-turn': "Maak 'n U-draai"},
    'az': {'Make a U-turn': 'Geriyə dönün'},
    'he': {'Make a U-turn': 'בצעו פניית פרסה'},
    'hu': {'Make a U-turn': 'Forduljon vissza'},
    'nl': {'Make a U-turn': 'Keer om'},
    'lt': {'Make a U-turn': 'Apsisukite'},
    'lv': {'Make a U-turn': 'Apgriezieties'},
    'sl': {'Make a U-turn': 'Obrnite nazaj'},
    'sk': {'Make a U-turn': 'Otočte sa späť', 'Turn left': 'Odbočte doľava', 'Turn right': 'Odbočte doprava', 'Turn sharply left': 'Odbočte prudko doľava', 'Turn sharply right': 'Odbočte prudko doprava', 'Keep my account': 'Ponechať môj účet'},
    'cs': {'Make a U-turn': 'Otočte se zpět', 'Turn left': 'Odbočte vlevo', 'Turn right': 'Odbočte vpravo', 'Turn sharply left': 'Odbočte prudce vlevo', 'Turn sharply right': 'Odbočte prudce vpravo', 'Keep my account': 'Ponechat můj účet'},
    'el': {'Make a U-turn': 'Κάντε αναστροφή'},
    'fa': {'Make a U-turn': 'دور بزنید', 'Keep my account': 'حسابم را نگه دار'},
    'sq': {'Make a U-turn': 'Kthehuni mbrapsht'},
    'et': {'Make a U-turn': 'Pöörake tagasi', 'Roads from OpenStreetMap and OSRM as of the day you saved. Follow road signs, and do not drive into the desert without a guide.': 'Teed pärinevad OpenStreetMapist ja OSRM-ist salvestamise päeva seisuga. Järgige liiklusmärke ja ärge sõitke kõrbesse ilma giidita.', 'Keep my account': 'Jäta minu konto alles'},
    'ta': {'Make a U-turn': 'யூ-டர்ன் எடுக்கவும்'},
    'da': {'Make a U-turn': 'Foretag en U-vending', 'Keep my account': 'Behold min konto'},
    'sw': {'Make a U-turn': 'Geuza gari urudi', 'Keep the QR code offline': 'Hifadhi msimbo wa QR nje ya mtandao'},
    'sv': {'Keep my account': 'Behåll mitt konto'},
    'no': {'Keep my account': 'Behold kontoen min'},
    'ko': {'Keep the QR code offline': 'QR 코드를 오프라인으로 저장'},
    'bs': {'Turn sharply left': 'Skrenite oštro lijevo', 'Turn sharply right': 'Skrenite oštro desno', 'Arrive at the stop': 'Stigli ste na odredište', 'Keep my account': 'Zadrži moj nalog'},
    'hr': {'Turn sharply left': 'Skrenite oštro lijevo', 'Turn sharply right': 'Skrenite oštro desno', 'Arrive at the stop': 'Stigli ste na odredište', 'Keep my account': 'Zadrži moj račun'},
    'sr': {'Turn left': 'Skrenite levo', 'Turn right': 'Skrenite desno', 'Turn sharply left': 'Skrenite oštro levo', 'Turn sharply right': 'Skrenite oštro desno', 'Arrive at the stop': 'Stigli ste na odredište', 'Keep my account': 'Zadrži moj nalog'},
    'ur': {'Keep left': 'بائیں جانب رہیں', 'Keep right': 'دائیں جانب رہیں', 'Nothing that we know is open right now.': 'ہمارے علم میں کوئی جگہ ابھی کھلی نہیں ہے۔'},
    'pa': {'Nothing that we know is open right now.': 'ਸਾਡੀ ਜਾਣਕਾਰੀ ਅਨੁਸਾਰ ਹੁਣ ਕੋਈ ਥਾਂ ਖੁੱਲ੍ਹੀ ਨਹੀਂ ਹੈ।'},
    'mr': {'Arrive at the stop': 'थांब्यावर पोहोचलात'},
    'bn': {'Continue without an account': 'অ্যাকাউন্ট ছাড়াই চালিয়ে যান'},
}
for code, words in DRIVING.items():
    FIXES[code].update(words)

# What a seller has to write about food.
for code, words in {
    'az': 'Qoz-fındıq, küncüt, buğda, süd, yumurta və balıq varsa, həmişə yazın.',
    'fil': 'Laging isulat kung may mani, linga, trigo, gatas, itlog o isda.',
    'sq': 'Shkruani gjithmonë nëse ka arra, susam, grurë, qumësht, vezë ose peshk.',
    'pa': 'ਹਮੇਸ਼ਾ ਗਿਰੀਆਂ, ਤਿਲ, ਕਣਕ, ਦੁੱਧ, ਅੰਡੇ ਅਤੇ ਮੱਛੀ ਲਿਖੋ।',
    'mk': 'Секогаш наведете јаткасти плодови, сусам, пченица, млеко, јајца и риба.',
    'ja': 'ナッツ、ごま、小麦、乳、卵、魚は必ず記載してください。',
    'ko': '견과류, 참깨, 밀, 우유, 달걀, 생선은 반드시 적어 주세요.',
    'pt': 'Informe sempre castanhas, gergelim, trigo, leite, ovos e peixe.',
    'hi': 'मेवे, तिल, गेहूँ, दूध, अंडे और मछली हमेशा लिखें।',
    'ca': 'Indiqueu sempre fruits secs, sèsam, blat, llet, ous i peix.',
    'sw': 'Taja kila mara njugu, ufuta, ngano, maziwa, mayai na samaki.',
    'ta': 'கொட்டைகள், எள், கோதுமை, பால், முட்டை, மீன் ஆகியவற்றை எப்போதும் குறிப்பிடவும்.',
    'gu': 'સૂકા મેવા, તલ, ઘઉં, દૂધ, ઈંડાં અને માછલી હંમેશાં લખો.',
    'ur': 'گری دار میوے، تل، گندم، دودھ، انڈے اور مچھلی ہمیشہ لکھیں۔',
    'bn': 'বাদাম, তিল, গম, দুধ, ডিম ও মাছ সবসময় উল্লেখ করুন।',
    'mr': 'सुका मेवा, तीळ, गहू, दूध, अंडी आणि मासे नेहमी लिहा.',
    'te': 'గింజలు, నువ్వులు, గోధుమ, పాలు, గుడ్లు, చేపలను ఎప్పుడూ పేర్కొనండి.',
    'uk': 'Завжди вказуйте горіхи, кунжут, пшеницю, молоко, яйця та рибу.',
}.items():
    FIXES[code]['Always name nuts, sesame, wheat, milk, eggs and fish.'] = words

# Orders in the marketplace.
FIXES['ur']['Order · {0}'] = 'آرڈر کریں · {0}'
FIXES['bn']['Decline this order?'] = 'এই অর্ডারটি প্রত্যাখ্যান করবেন?'
ORDER_ROWS = '''
af|Oorhandig|Uitverkoop|Skrap hierdie item?
az|Təhvil verildi|Bitib|Bu məhsul silinsin?
bg|Предадено|Изчерпано|Да се изтрие ли този артикул?
bn|হস্তান্তর করা হয়েছে|বিক্রি হয়ে গেছে|এই পণ্যটি মুছবেন?
bs|Predato|Rasprodano|Obrisati ovaj artikal?
ca|Lliurat|Esgotat|Voleu suprimir aquest article?
cs|Předáno|Vyprodáno|Smazat tuto položku?
da|Afleveret|Udsolgt|Slet denne vare?
el|Παραδόθηκε|Εξαντλήθηκε|Διαγραφή αυτού του προϊόντος;
et|Üle antud|Välja müüdud|Kas kustutada see toode?
fa|تحویل داده شد|تمام شد|این مورد حذف شود؟
fi|Luovutettu|Loppuunmyyty|Poistetaanko tämä tuote?
fil|Naibigay na|Ubos na|Burahin ang item na ito?
gu|આપી દીધું|વેચાઈ ગયું|આ વસ્તુ કાઢી નાખવી છે?
he|נמסר|אזל המלאי|למחוק את הפריט הזה?
hi|सौंप दिया गया|बिक गया|यह वस्तु हटाएँ?
hr|Predano|Rasprodano|Izbrisati ovaj artikl?
hu|Átadva|Elfogyott|Törli ezt a terméket?
id|Sudah diserahkan|Habis|Hapus barang ini?
ja|受け渡し済み|売り切れ|この商品を削除しますか？
ko|전달 완료|품절|이 상품을 삭제할까요?
lt|Perduota|Išparduota|Ištrinti šią prekę?
lv|Nodots|Izpārdots|Dzēst šo preci?
mk|Предадено|Распродадено|Да се избрише овој производ?
mr|सुपूर्द केले|विकले गेले|ही वस्तू हटवायची?
ms|Telah diserahkan|Habis dijual|Padam barang ini?
nl|Overhandigd|Uitverkocht|Dit artikel verwijderen?
no|Overlevert|Utsolgt|Slette denne varen?
pa|ਸੌਂਪ ਦਿੱਤਾ|ਵਿਕ ਗਿਆ|ਇਹ ਚੀਜ਼ ਮਿਟਾਉਣੀ ਹੈ?
pl|Przekazano|Wyprzedane|Usunąć ten produkt?
pt|Entregue|Esgotado|Excluir este item?
ro|Predat|Stoc epuizat|Ștergeți acest produs?
sk|Odovzdané|Vypredané|Vymazať túto položku?
sl|Predano|Razprodano|Izbrisati ta izdelek?
sq|U dorëzua|Shitur e gjitha|Të fshihet ky artikull?
sr|Predato|Rasprodato|Obrisati ovaj proizvod?
sv|Överlämnad|Slutsåld|Ta bort den här varan?
sw|Imekabidhiwa|Zimeisha|Futa bidhaa hii?
ta|ஒப்படைக்கப்பட்டது|விற்றுத் தீர்ந்தது|இந்தப் பொருளை நீக்கவா?
te|అందజేశారు|అమ్ముడైపోయింది|ఈ వస్తువును తొలగించాలా?
th|ส่งมอบแล้ว|ขายหมดแล้ว|ลบสินค้านี้หรือไม่
uk|Передано|Розпродано|Видалити цей товар?
ur|حوالے کر دیا گیا|فروخت ہو چکا|یہ چیز حذف کریں؟
vi|Đã giao|Hết hàng|Xóa mặt hàng này?
'''
for row in ORDER_ROWS.strip().split('\n'):
    code, given, gone, remove = row.split('|')
    FIXES[code].update({'Delivered': given, 'Sold out': gone, 'Delete this item?': remove})

_CYRILLIC = dict(zip(
    'абвгдђежзијклљмнњопрстћуфхцчџш',
    'a b v g d đ e ž z i j k l lj m n nj o p r s t ć u f h c č dž š'.split()))


def _latin(text):
    out = ''
    for c in text:
        x = _CYRILLIC.get(c.lower(), c)
        out += x if c.islower() or x == c else x.upper() if text.isupper() else x.capitalize()
    return out


# The Serbian texts are in Latin letters, which every reader of Serbian knows.
FIXES['sr'] = {s: w if s in CLOCK else _latin(w) for s, w in FIXES['sr'].items()}
# Tried and left out: basic buttons or road directions came out wrong
# ("turn left" said right in Kannada).
NOT_GOOD_ENOUGH = {'zu', 'is', 'ka', 'hy', 'kk', 'kn', 'ml'}

# The country, not the first name.
REPLACE = {'ja': [('ジョーダン', 'ヨルダン')], 'uk': [('Баллів', 'Балів')]}
