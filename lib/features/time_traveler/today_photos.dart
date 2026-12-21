// Present-day photographs. Images are resized to WebP without cropping.
class TodayPhoto {
  const TodayPhoto({
    required this.asset,
    required this.author,
    required this.license,
    required this.source,
    required this.licenseUrl,
    required this.title,
  });
  final String asset, author, license, source, licenseUrl, title;
}

const todayPhotos = <String, List<TodayPhoto>>{
  "petra": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/petra-1.webp",
      author: "Davidchocron",
      license: "CC BY-SA 4.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Petra%2C_Jordan_-The_Treasury.JPG",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/4.0/",
      title: "Petra, Jordan -The Treasury.JPG",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/petra-2.webp",
      author: "Bernard Gagnon",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:View_of_Petra.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "View of Petra.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/petra-3.webp",
      author: "Azurfrog",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:Al_Deir_Petra.JPG",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Al Deir Petra.JPG",
    ),
  ],
  "jerash": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/jerash-1.webp",
      author: "Jim Greenhill, U.S. Army",
      license: "Public domain",
      source:
          "https://commons.wikimedia.org/wiki/File:Jerash_-_colonnaded_street.JPG",
      licenseUrl: "https://creativecommons.org/publicdomain/mark/1.0/",
      title: "Jerash - colonnaded street.JPG",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/jerash-2.webp",
      author: "Petar Milošević",
      license: "CC BY-SA 4.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Oval_Plaza_%28Forum_Romanum%2C_Gerasa_-_Jerash%2C_Jordan%29_-_%D8%B3%D8%A7%D8%AD%D8%A9_%D8%A7%D9%84%D9%86%D8%AF%D9%88%D8%A9%2C_%D8%AC%D8%B1%D8%B4.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/4.0/",
      title:
          "Oval Plaza (Forum Romanum, Gerasa - Jerash, Jordan) - ساحة الندوة, جرش.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/jerash-3.webp",
      author: "Azurfrog",
      license: "CC BY-SA 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Place_ovale_de_Gerasa_new.JPG",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Place ovale de Gerasa new.JPG",
    ),
  ],
  "ajloun": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/ajloun-1.webp",
      author: "Uwe Brodrecht",
      license: "CC BY-SA 2.0",
      source: "https://commons.wikimedia.org/wiki/File:Ajloun_Castle_1.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/2.0/",
      title: "Ajloun Castle 1.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/ajloun-2.webp",
      author: "Hiking in Jordan website and guidebook",
      license: "CC BY-SA 2.0",
      source: "https://commons.wikimedia.org/wiki/File:Ajloun_Castle.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/2.0/",
      title: "Ajloun Castle.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/ajloun-3.webp",
      author: "Randa107",
      license: "CC BY-SA 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:%D9%82%D9%84%D8%B9%D8%A9_%D8%B9%D8%AC%D9%84%D9%88%D9%86_%D8%A7%D9%84%D8%A3%D8%AB%D8%B1%D9%8A%D8%A9_9.JPG",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "قلعة عجلون الأثرية 9.JPG",
    ),
  ],
  "wadi-rum": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/wadi-rum-1.webp",
      author: "Tomobe03",
      license: "CC BY-SA 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Seven_Pillars_2008_e5.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Seven Pillars 2008 e5.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/wadi-rum-2.webp",
      author: "Daniel Case",
      license: "CC BY-SA 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Mountain_in_Wadi_Rum%2C_Jordan.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Mountain in Wadi Rum, Jordan.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/wadi-rum-3.webp",
      author: "Lunaloop",
      license: "CC BY-SA 4.0",
      source: "https://commons.wikimedia.org/wiki/File:Camp_in_jordan.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/4.0/",
      title: "Camp in jordan.jpg",
    ),
  ],
  "amman-citadel": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/amman-citadel-1.webp",
      author: "David Bjorgen",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:Amman_Citadel.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Amman Citadel.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/amman-citadel-2.webp",
      author: "Carole Raddato from FRANKFURT, Germany",
      license: "CC BY-SA 2.0",
      source:
          "https://commons.wikimedia.org/wiki/File:The_Temple_of_Hercules%2C_built_between_162_and_166_AD_when_Geminius_Marcianus_was_governor_of_the_Province_of_Arabia%2C_Amman_Citadel%2C_Jordan_%2838506963415%29.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/2.0/",
      title:
          "The Temple of Hercules, built between 162 and 166 AD when Geminius Marcianus was governor of the Province of Arabia, Amman Citadel, Jordan (38506963415).jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/amman-citadel-3.webp",
      author: "Mustafa Waad Saeed",
      license: "CC BY-SA 4.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Ummyad_Palace_Inside.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/4.0/",
      title: "Ummyad Palace Inside.jpg",
    ),
  ],
  "as-salt": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/as-salt-1.webp",
      author: "Freedom's Falcon",
      license: "Public domain",
      source: "https://commons.wikimedia.org/wiki/File:As_Salt%2C_Jordan.JPG",
      licenseUrl: "https://creativecommons.org/publicdomain/mark/1.0/",
      title: "As Salt, Jordan.JPG",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/as-salt-2.webp",
      author: "Faris.mismar",
      license: "CC BY 4.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Beit_mismar-front-2026-09.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by/4.0/",
      title: "Beit mismar-front-2026-09.jpg",
    ),
  ],
  "madaba": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/madaba-1.webp",
      author: "Freedom's Falcon",
      license: "CC BY-SA 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Church_of_the_Map_Madaba_JO_2.JPG",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Church of the Map Madaba JO 2.JPG",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/madaba-2.webp",
      author: "Freedom's Falcon",
      license: "CC BY-SA 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Church_of_the_Map_Madaba_JO_1.JPG",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Church of the Map Madaba JO 1.JPG",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/madaba-3.webp",
      author:
          "No machine-readable author provided. Disdero assumed (based on copyright claims).",
      license: "CC BY-SA 2.5",
      source: "https://commons.wikimedia.org/wiki/File:Sapsaphas_Madaba.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/2.5/",
      title: "Sapsaphas Madaba.jpg",
    ),
  ],
  "qasr-amra": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/qasr-amra-1.webp",
      author: "Daniel Case",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:Qusayr_Amra.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Qusayr Amra.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/qasr-amra-2.webp",
      author: "Bontenbal",
      license: "Public domain",
      source: "https://commons.wikimedia.org/wiki/File:Quseir_Amra_Zodiac.jpg",
      licenseUrl: "https://creativecommons.org/publicdomain/mark/1.0/",
      title: "Quseir Amra Zodiac.jpg",
    ),
  ],
  "umm-al-jimal": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/umm-al-jimal-1.webp",
      author: "M1st91",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:Looking_east.JPG",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Looking east.JPG",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/umm-al-jimal-2.webp",
      author: "M1st91",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:West_church.JPG",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "West church.JPG",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/umm-al-jimal-3.webp",
      author: "M1st91",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:Roman_temple.JPG",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Roman temple.JPG",
    ),
  ],
  "umm-qais": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/umm-qais-1.webp",
      author: "David Bjorgen",
      license: "CC BY-SA 4.0",
      source: "https://commons.wikimedia.org/wiki/File:Umm_Qais-13.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/4.0/",
      title: "Umm Qais-13.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/umm-qais-2.webp",
      author: "Bernard Gagnon",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:Gadara_01.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Gadara 01.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/umm-qais-3.webp",
      author: "Daniel Case",
      license: "CC BY-SA 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Modern_Umm_Qais%2C_Jordan.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Modern Umm Qais, Jordan.jpg",
    ),
  ],
  "karak": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/karak-1.webp",
      author: "Daniel Case",
      license: "CC BY-SA 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Karak_Castle_and_al-Karak%2C_Jordan.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Karak Castle and al-Karak, Jordan.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/karak-2.webp",
      author: "Bernard Gagnon",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:Karak_Castle_02.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Karak Castle 02.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/karak-3.webp",
      author: "Bernard Gagnon",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:Karak_Castle_03.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Karak Castle 03.jpg",
    ),
  ],
  "dana": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/dana-1.webp",
      author: "Lowcarb23",
      license: "CC BY-SA 4.0",
      source: "https://commons.wikimedia.org/wiki/File:Dana_Jordanien.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/4.0/",
      title: "Dana Jordanien.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/dana-2.webp",
      author: "Kariman Mango",
      license: "CC BY-SA 4.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Dana_in_the_Springtime.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/4.0/",
      title: "Dana in the Springtime.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/dana-3.webp",
      author: "Bernard Gagnon",
      license: "CC BY-SA 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Dana_village%2C_Jordan_01.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Dana village, Jordan 01.jpg",
    ),
  ],
  "shobak": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/shobak-1.webp",
      author: "Bernard Gagnon",
      license: "CC BY-SA 3.0",
      source: "https://commons.wikimedia.org/wiki/File:Montreal_Castle_02.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Montreal Castle 02.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/shobak-2.webp",
      author: "Bernard Gagnon",
      license: "CC BY-SA 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Montreal_Castle_Visitor_center.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by-sa/3.0/",
      title: "Montreal Castle Visitor center.jpg",
    ),
  ],
  "aqaba-fort": [
    TodayPhoto(
      asset: "assets/images/time_traveler/today/aqaba-fort-1.webp",
      author: "Adeeb Atwan",
      license: "CC BY 3.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Aqaba_Castle_-_panoramio.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by/3.0/",
      title: "Aqaba Castle - panoramio.jpg",
    ),
    TodayPhoto(
      asset: "assets/images/time_traveler/today/aqaba-fort-2.webp",
      author: "Justwiki",
      license: "CC BY 4.0",
      source:
          "https://commons.wikimedia.org/wiki/File:Aqaba_Fort_may_2024_by_najehphoto_%283%29.jpg",
      licenseUrl: "https://creativecommons.org/licenses/by/4.0/",
      title: "Aqaba Fort may 2024 by najehphoto (3).jpg",
    ),
  ],
};
