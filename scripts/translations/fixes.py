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
for code, words in MORE.items():
    if code in FIXES:
        FIXES[code].update(words)
assert all(len(r.split('|')) == len(COLUMNS) + 1 for r in ROWS.strip().split('\n'))

# The country, not the first name.
REPLACE = {'ja': [('ジョーダン', 'ヨルダン')]}
