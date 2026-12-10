"""O'yin va ko'ngilochar kontent (uz / ru / en).

Matn qiymati oddiy satr bo'lsa — barcha tillar uchun bir xil.
Lug'at bo'lsa — {"uz": ..., "ru": ..., "en": ...}.
"""
from __future__ import annotations

from typing import Any


def loc(value: Any, lang: str) -> Any:
    if isinstance(value, dict):
        return value.get(lang) or value.get("uz")
    return value


# ---------------------------------------------------------------- QUIZ
# "answer" — to'g'ri variant indeksi (ko'rsatishda variantlar aralashtiriladi)
QUIZ: list[dict] = [
    {"q": {"uz": "O'zbekistonning poytaxti qaysi shahar?", "ru": "Какой город является столицей Узбекистана?", "en": "What is the capital of Uzbekistan?"},
     "options": [{"uz": "Toshkent", "ru": "Ташкент", "en": "Tashkent"}, {"uz": "Samarqand", "ru": "Самарканд", "en": "Samarkand"},
                 {"uz": "Buxoro", "ru": "Бухара", "en": "Bukhara"}, {"uz": "Xiva", "ru": "Хива", "en": "Khiva"}], "answer": 0},
    {"q": {"uz": "Quyosh tizimida nechta sayyora bor?", "ru": "Сколько планет в Солнечной системе?", "en": "How many planets are in the Solar System?"},
     "options": ["7", "8", "9", "10"], "answer": 1},
    {"q": {"uz": "Dunyodagi eng katta okean qaysi?", "ru": "Какой океан самый большой?", "en": "Which is the largest ocean?"},
     "options": [{"uz": "Tinch okeani", "ru": "Тихий", "en": "Pacific"}, {"uz": "Atlantika okeani", "ru": "Атлантический", "en": "Atlantic"},
                 {"uz": "Hind okeani", "ru": "Индийский", "en": "Indian"}, {"uz": "Shimoliy Muz okeani", "ru": "Северный Ледовитый", "en": "Arctic"}], "answer": 0},
    {"q": {"uz": "Suvning kimyoviy formulasi qanday?", "ru": "Какова химическая формула воды?", "en": "What is the chemical formula of water?"},
     "options": ["H₂O", "CO₂", "O₂", "NaCl"], "answer": 0},
    {"q": {"uz": "\"Xamsa\" asarining muallifi kim?", "ru": "Кто автор «Хамсы»?", "en": "Who wrote the \"Khamsa\"?"},
     "options": [{"uz": "Alisher Navoiy", "ru": "Алишер Навои", "en": "Alisher Navoi"}, {"uz": "Zahiriddin Bobur", "ru": "Захириддин Бабур", "en": "Babur"},
                 {"uz": "Mirzo Ulug'bek", "ru": "Мирзо Улугбек", "en": "Ulugh Beg"}, {"uz": "Ibn Sino", "ru": "Ибн Сина", "en": "Avicenna"}], "answer": 0},
    {"q": {"uz": "Yorug'lik tezligi taxminan qancha (km/s)?", "ru": "Какова скорость света примерно (км/с)?", "en": "What is the approximate speed of light (km/s)?"},
     "options": ["300 000", "150 000", "1 000 000", "30 000"], "answer": 0},
    {"q": {"uz": "Quyosh tizimidagi eng katta sayyora?", "ru": "Самая большая планета Солнечной системы?", "en": "The largest planet in the Solar System?"},
     "options": [{"uz": "Yupiter", "ru": "Юпитер", "en": "Jupiter"}, {"uz": "Saturn", "ru": "Сатурн", "en": "Saturn"},
                 {"uz": "Yer", "ru": "Земля", "en": "Earth"}, {"uz": "Mars", "ru": "Марс", "en": "Mars"}], "answer": 0},
    {"q": {"uz": "Yer yuzida nechta qit'a bor?", "ru": "Сколько континентов на Земле?", "en": "How many continents are there on Earth?"},
     "options": ["5", "6", "7", "8"], "answer": 2},
    {"q": {"uz": "Python dasturlash tilini kim yaratgan?", "ru": "Кто создал язык программирования Python?", "en": "Who created the Python programming language?"},
     "options": ["Guido van Rossum", "Linus Torvalds", "Bill Gates", "James Gosling"], "answer": 0},
    {"q": {"uz": "Eng kichik tub son qaysi?", "ru": "Какое наименьшее простое число?", "en": "What is the smallest prime number?"},
     "options": ["0", "1", "2", "3"], "answer": 2},
    {"q": {"uz": "Mirzo Ulug'bek kim sifatida mashhur?", "ru": "Кем прославился Мирзо Улугбек?", "en": "What is Ulugh Beg famous as?"},
     "options": [{"uz": "Astronom", "ru": "Астроном", "en": "Astronomer"}, {"uz": "Shoir", "ru": "Поэт", "en": "Poet"},
                 {"uz": "Me'mor", "ru": "Архитектор", "en": "Architect"}, {"uz": "Sayyoh", "ru": "Путешественник", "en": "Traveler"}], "answer": 0},
    {"q": {"uz": "O'zbekiston mustaqilligi qaysi yilda e'lon qilingan?", "ru": "В каком году Узбекистан объявил независимость?", "en": "In which year did Uzbekistan declare independence?"},
     "options": ["1989", "1990", "1991", "1992"], "answer": 2},
    {"q": {"uz": "Tabiatdagi eng qattiq modda qaysi?", "ru": "Какое природное вещество самое твёрдое?", "en": "What is the hardest natural substance?"},
     "options": [{"uz": "Olmos", "ru": "Алмаз", "en": "Diamond"}, {"uz": "Temir", "ru": "Железо", "en": "Iron"},
                 {"uz": "Granit", "ru": "Гранит", "en": "Granite"}, {"uz": "Kvars", "ru": "Кварц", "en": "Quartz"}], "answer": 0},
    {"q": {"uz": "5 sonining ikkilik sanoq sistemasidagi ko'rinishi?", "ru": "Как записывается число 5 в двоичной системе?", "en": "What is 5 in binary?"},
     "options": ["101", "110", "111", "100"], "answer": 0},
    {"q": {"uz": "O'simliklar fotosintezda qaysi gazni yutadi?", "ru": "Какой газ поглощают растения при фотосинтезе?", "en": "Which gas do plants absorb during photosynthesis?"},
     "options": ["CO₂", "O₂", "N₂", "H₂"], "answer": 0},
    {"q": {"uz": "Dunyodagi eng baland tog' cho'qqisi?", "ru": "Самая высокая вершина мира?", "en": "The highest mountain peak in the world?"},
     "options": [{"uz": "Everest", "ru": "Эверест", "en": "Everest"}, {"uz": "K2", "ru": "K2", "en": "K2"},
                 {"uz": "Kilimanjaro", "ru": "Килиманджаро", "en": "Kilimanjaro"}, {"uz": "Elbrus", "ru": "Эльбрус", "en": "Elbrus"}], "answer": 0},
    {"q": {"uz": "HTML nimaning qisqartmasi?", "ru": "Как расшифровывается HTML?", "en": "What does HTML stand for?"},
     "options": ["HyperText Markup Language", "High Tech Modern Language", "Home Tool Markup Language", "Hyper Transfer Main Link"], "answer": 0},
    {"q": {"uz": "12 × 12 = ?", "ru": "12 × 12 = ?", "en": "12 × 12 = ?"},
     "options": ["144", "124", "142", "154"], "answer": 0},
    {"q": {"uz": "Katta yoshli odam skeletida nechta suyak bor?", "ru": "Сколько костей в скелете взрослого человека?", "en": "How many bones are in the adult human skeleton?"},
     "options": ["206", "186", "226", "306"], "answer": 0},
    {"q": {"uz": "Ibn Sino qaysi soha bilan ko'proq mashhur?", "ru": "Чем больше всего прославился Ибн Сина?", "en": "Avicenna is best known for which field?"},
     "options": [{"uz": "Tibbiyot", "ru": "Медицина", "en": "Medicine"}, {"uz": "Musiqa", "ru": "Музыка", "en": "Music"},
                 {"uz": "Harbiy ish", "ru": "Военное дело", "en": "Warfare"}, {"uz": "Savdo", "ru": "Торговля", "en": "Trade"}], "answer": 0},
    {"q": {"uz": "Quyosh nima?", "ru": "Что такое Солнце?", "en": "What is the Sun?"},
     "options": [{"uz": "Yulduz", "ru": "Звезда", "en": "A star"}, {"uz": "Sayyora", "ru": "Планета", "en": "A planet"},
                 {"uz": "Kometa", "ru": "Комета", "en": "A comet"}, {"uz": "Yo'ldosh", "ru": "Спутник", "en": "A moon"}], "answer": 0},
    {"q": {"uz": "Maydoni bo'yicha eng katta davlat?", "ru": "Самая большая страна по площади?", "en": "The largest country by area?"},
     "options": [{"uz": "Rossiya", "ru": "Россия", "en": "Russia"}, {"uz": "Kanada", "ru": "Канада", "en": "Canada"},
                 {"uz": "Xitoy", "ru": "Китай", "en": "China"}, {"uz": "AQSh", "ru": "США", "en": "USA"}], "answer": 0},
    {"q": {"uz": "1 kilobayt (KB) necha baytga teng (ikkilik tizimda)?", "ru": "Сколько байт в 1 КБ (в двоичной системе)?", "en": "How many bytes are in 1 KB (binary)?"},
     "options": ["1024", "1000", "512", "2048"], "answer": 0},
    {"q": {"uz": "Suv Farengeyt bo'yicha necha darajada muzlaydi?", "ru": "При скольких градусах по Фаренгейту замерзает вода?", "en": "At what Fahrenheit temperature does water freeze?"},
     "options": ["32°F", "0°F", "100°F", "212°F"], "answer": 0},
    {"q": {"uz": "\"Algoritm\" so'zi qaysi olim nomidan kelib chiqqan?", "ru": "От имени какого учёного произошло слово «алгоритм»?", "en": "The word \"algorithm\" comes from which scholar's name?"},
     "options": [{"uz": "Al-Xorazmiy", "ru": "Аль-Хорезми", "en": "Al-Khwarizmi"}, {"uz": "Beruniy", "ru": "Беруни", "en": "Al-Biruni"},
                 {"uz": "Farobiy", "ru": "Фараби", "en": "Al-Farabi"}, {"uz": "Ibn Sino", "ru": "Ибн Сина", "en": "Avicenna"}], "answer": 0},
]

# ---------------------------------------------------------------- ROST YOKI YOLG'ON
TRUE_FALSE: list[dict] = [
    {"s": {"uz": "Sakkizoyoqning uchta yuragi bor.", "ru": "У осьминога три сердца.", "en": "An octopus has three hearts."}, "a": True},
    {"s": {"uz": "Xitoy devori Oydan oddiy ko'z bilan ko'rinadi.", "ru": "Великую Китайскую стену видно с Луны невооружённым глазом.", "en": "The Great Wall of China is visible from the Moon with the naked eye."}, "a": False},
    {"s": {"uz": "Banan botanik jihatdan rezavor meva hisoblanadi.", "ru": "Банан с ботанической точки зрения — ягода.", "en": "Botanically, a banana is a berry."}, "a": True},
    {"s": {"uz": "Pluton hozir ham to'laqonli sayyora hisoblanadi.", "ru": "Плутон до сих пор считается полноценной планетой.", "en": "Pluto is still classified as a full planet."}, "a": False},
    {"s": {"uz": "O'zbekiston ikki karra dengizga chiqish yo'li yo'q davlat.", "ru": "Узбекистан — дважды внутриконтинентальная страна.", "en": "Uzbekistan is a doubly landlocked country."}, "a": True},
    {"s": {"uz": "Odam miyasi tana energiyasining taxminan 20 foizini sarflaydi.", "ru": "Мозг человека тратит около 20% энергии тела.", "en": "The human brain uses about 20% of the body's energy."}, "a": True},
    {"s": {"uz": "Telegram 2020-yilda ishga tushirilgan.", "ru": "Telegram был запущен в 2020 году.", "en": "Telegram was launched in 2020."}, "a": False},
    {"s": {"uz": "Venerada bir kun bir yildan uzunroq davom etadi.", "ru": "На Венере сутки длиннее года.", "en": "A day on Venus is longer than its year."}, "a": True},
    {"s": {"uz": "Kitlar baliqlar sinfiga kiradi.", "ru": "Киты относятся к рыбам.", "en": "Whales are fish."}, "a": False},
    {"s": {"uz": "Quyosh nuri Yerga taxminan 8 daqiqada yetib keladi.", "ru": "Солнечный свет доходит до Земли примерно за 8 минут.", "en": "Sunlight reaches Earth in about 8 minutes."}, "a": True},
    {"s": {"uz": "Chumolilar hech qachon uxlamaydi.", "ru": "Муравьи никогда не спят.", "en": "Ants never sleep."}, "a": False},
    {"s": {"uz": "Akulalar daraxtlardan oldin paydo bo'lgan.", "ru": "Акулы появились раньше деревьев.", "en": "Sharks existed before trees."}, "a": True},
    {"s": {"uz": "Oltin suvda eriydi.", "ru": "Золото растворяется в воде.", "en": "Gold dissolves in water."}, "a": False},
    {"s": {"uz": "Ada Lavleys birinchi dasturchilardan biri hisoblanadi.", "ru": "Аду Лавлейс считают одним из первых программистов.", "en": "Ada Lovelace is considered one of the first programmers."}, "a": True},
    {"s": {"uz": "Tovush vakuumda ham tarqaladi.", "ru": "Звук распространяется в вакууме.", "en": "Sound travels through a vacuum."}, "a": False},
]

# ---------------------------------------------------------------- TOPISHMOQLAR
RIDDLES: list[dict] = [
    {"q": {"uz": "Tishlari bor, lekin tishlamaydi. Bu nima?", "ru": "Есть зубы, но не кусается. Что это?", "en": "It has teeth but never bites. What is it?"},
     "a": {"uz": ["taroq"], "ru": ["расческа", "расчёска", "гребень"], "en": ["comb", "a comb"]}},
    {"q": {"uz": "Qo'llari bor, lekin qarsak chala olmaydi.", "ru": "Есть стрелки-руки, но хлопать не может.", "en": "It has hands but cannot clap."},
     "a": {"uz": ["soat"], "ru": ["часы"], "en": ["clock", "watch", "a clock"]}},
    {"q": {"uz": "Ko'zi bor, ammo ko'rmaydi, ip bilan do'st.", "ru": "Есть ушко, но не слышит, дружит с ниткой.", "en": "It has an eye but cannot see, and it's friends with thread."},
     "a": {"uz": ["igna"], "ru": ["игла", "иголка"], "en": ["needle", "a needle"]}},
    {"q": {"uz": "Doim ko'tariladi, lekin hech qachon tushmaydi.", "ru": "Всегда растёт и никогда не уменьшается.", "en": "It goes up but never comes down."},
     "a": {"uz": ["yosh"], "ru": ["возраст"], "en": ["age", "your age"]}},
    {"q": {"uz": "Teshiklarga to'la, lekin suvni ushlab turadi.", "ru": "Весь в дырках, но держит воду.", "en": "Full of holes but still holds water."},
     "a": {"uz": ["gubka"], "ru": ["губка"], "en": ["sponge", "a sponge"]}},
    {"q": {"uz": "Bo'yni bor, boshi yo'q.", "ru": "Есть горлышко, но нет головы.", "en": "It has a neck but no head."},
     "a": {"uz": ["shisha", "butilka", "idish"], "ru": ["бутылка"], "en": ["bottle", "a bottle"]}},
    {"q": {"uz": "Qancha ko'p olsang, shuncha ko'p ortda qoldirasan.", "ru": "Чем больше берёшь, тем больше оставляешь позади.", "en": "The more you take, the more you leave behind."},
     "a": {"uz": ["qadam", "qadamlar", "iz", "izlar"], "ru": ["шаги", "следы", "шаг"], "en": ["footsteps", "steps", "footprints"]}},
    {"q": {"uz": "Yuguradi, lekin yurmaydi; og'zi bor, gapirmaydi.", "ru": "Бежит, но не ходит; есть устье, но не говорит.", "en": "It runs but never walks, has a mouth but never talks."},
     "a": {"uz": ["daryo", "soy"], "ru": ["река"], "en": ["river", "a river"]}},
    {"q": {"uz": "Seniki, lekin boshqalar ko'proq ishlatadi.", "ru": "Принадлежит тебе, но другие пользуются им чаще.", "en": "It belongs to you, but others use it more."},
     "a": {"uz": ["ism", "ismim", "ot"], "ru": ["имя"], "en": ["name", "your name", "my name"]}},
    {"q": {"uz": "Usti tosh, osti tosh, o'rtasida jonli narsa.", "ru": "Сверху панцирь, снизу панцирь, а внутри живое.", "en": "Shell on top, shell below, something living in between."},
     "a": {"uz": ["toshbaqa"], "ru": ["черепаха"], "en": ["turtle", "tortoise"]}},
    {"q": {"uz": "Qishin-yozin bir rangda.", "ru": "Зимой и летом одним цветом.", "en": "Winter or summer, always the same color."},
     "a": {"uz": ["archa", "qarag'ay"], "ru": ["ёлка", "елка", "ель", "сосна"], "en": ["fir", "spruce", "pine", "christmas tree"]}},
    {"q": {"uz": "Yoshligida baland, qariganda past bo'ladi.", "ru": "В молодости высокая, в старости низкая.", "en": "Tall when young, short when old."},
     "a": {"uz": ["sham"], "ru": ["свеча", "свечка"], "en": ["candle", "a candle"]}},
    {"q": {"uz": "Qurigan sari ho'l bo'ladi.", "ru": "Чем больше сушит, тем мокрее становится.", "en": "The more it dries, the wetter it gets."},
     "a": {"uz": ["sochiq"], "ru": ["полотенце"], "en": ["towel", "a towel"]}},
    {"q": {"uz": "Ushlab olish mumkin, otib bo'lmaydi.", "ru": "Можно подхватить, но нельзя бросить.", "en": "You can catch it, but you can't throw it."},
     "a": {"uz": ["shamollash", "tumov"], "ru": ["простуда", "простуду"], "en": ["cold", "a cold"]}},
    {"q": {"uz": "Kalitlari bor, lekin birorta qulfni ocholmaydi.", "ru": "Есть клавиши-ключи, но ни один замок не откроют.", "en": "It has keys but can't open any lock."},
     "a": {"uz": ["pianino", "fortepiano", "klaviatura", "royal"], "ru": ["пианино", "фортепиано", "клавиатура", "рояль"], "en": ["piano", "keyboard", "a piano"]}},
]

# ---------------------------------------------------------------- SO'Z O'YINI
WORDS: dict[str, list[str]] = {
    "uz": ["kitob", "maktab", "dastur", "kompyuter", "telefon", "samolyot", "quyosh", "daraxt", "bahor", "yulduz",
           "sayyora", "internet", "robot", "galaktika", "bilim", "kelajak", "muzqaymoq", "kutubxona", "okean", "raketa"],
    "ru": ["книга", "школа", "программа", "компьютер", "телефон", "самолет", "солнце", "дерево", "весна", "звезда",
           "планета", "интернет", "робот", "галактика", "знание", "будущее", "мороженое", "библиотека", "океан", "ракета"],
    "en": ["books", "school", "program", "computer", "phone", "airplane", "sunlight", "forest", "spring", "planet",
           "internet", "robot", "galaxy", "knowledge", "future", "library", "ocean", "rocket", "teacher", "science"],
}

# ---------------------------------------------------------------- QIZIQARLI FAKTLAR
FACTS: list[dict] = [
    {"uz": "Sakkizoyoqning uchta yuragi va ko'k rangli qoni bor.", "ru": "У осьминога три сердца и голубая кровь.", "en": "An octopus has three hearts and blue blood."},
    {"uz": "Asal deyarli buzilmaydi — arxeologlar qadimiy Misr qabrlaridan yeyish mumkin bo'lgan asal topishgan.", "ru": "Мёд почти не портится — археологи находили съедобный мёд в древнеегипетских гробницах.", "en": "Honey almost never spoils — archaeologists have found edible honey in ancient Egyptian tombs."},
    {"uz": "Venerada bir kun uning bir yilidan uzunroq.", "ru": "На Венере сутки длятся дольше, чем год.", "en": "A day on Venus lasts longer than its year."},
    {"uz": "Botanika nuqtai nazaridan banan rezavor meva, qulupnay esa yo'q.", "ru": "С точки зрения ботаники банан — ягода, а клубника — нет.", "en": "Botanically, bananas are berries, but strawberries are not."},
    {"uz": "Samarqand dunyodagi eng qadimiy shaharlardan biri — uning yoshi 2700 yildan oshadi.", "ru": "Самарканд — один из древнейших городов мира, ему более 2700 лет.", "en": "Samarkand is one of the world's oldest cities — over 2,700 years old."},
    {"uz": "Ulug'bek rasadxonasi yulduz yilining uzunligini bir daqiqadan kam xato bilan hisoblagan.", "ru": "В обсерватории Улугбека длину звёздного года вычислили с ошибкой меньше минуты.", "en": "Ulugh Beg's observatory measured the sidereal year with an error of less than a minute."},
    {"uz": "Inson miyasi tana energiyasining taxminan 20 foizini sarflaydi.", "ru": "Мозг человека потребляет около 20% энергии тела.", "en": "The human brain uses about 20% of the body's energy."},
    {"uz": "Quyosh nuri Yerga taxminan 8 daqiqa 20 soniyada yetib keladi.", "ru": "Свет от Солнца доходит до Земли примерно за 8 минут 20 секунд.", "en": "Sunlight takes about 8 minutes and 20 seconds to reach Earth."},
    {"uz": "Yozda issiqdan kengayish tufayli Eyfel minorasi 15 sm gacha balandlashishi mumkin.", "ru": "Летом из-за теплового расширения Эйфелева башня может стать выше до 15 см.", "en": "In summer, thermal expansion can make the Eiffel Tower up to 15 cm taller."},
    {"uz": "Akulalar Yerda daraxtlardan ham oldin paydo bo'lgan.", "ru": "Акулы появились на Земле раньше деревьев.", "en": "Sharks appeared on Earth before trees did."},
    {"uz": "\"Algoritm\" so'zi xorazmlik olim Muhammad al-Xorazmiy nomidan kelib chiqqan.", "ru": "Слово «алгоритм» происходит от имени хорезмийского учёного аль-Хорезми.", "en": "The word \"algorithm\" comes from the name of the Khwarezmian scholar al-Khwarizmi."},
    {"uz": "O'zbekiston va Lixtenshteyn — dunyodagi ikki karra dengizga chiqish yo'li yo'q yagona davlatlar.", "ru": "Узбекистан и Лихтенштейн — единственные дважды внутриконтинентальные страны мира.", "en": "Uzbekistan and Liechtenstein are the world's only doubly landlocked countries."},
    {"uz": "Asalarilar bir-biriga gul qayerdaligini maxsus \"raqs\" orqali bildiradi.", "ru": "Пчёлы сообщают друг другу, где цветы, с помощью особого «танца».", "en": "Bees tell each other where flowers are using a special \"waggle dance\"."},
    {"uz": "Ada Lavleys XIX asrda birinchi kompyuter dasturlaridan birini yozgan.", "ru": "Ада Лавлейс в XIX веке написала одну из первых компьютерных программ.", "en": "Ada Lovelace wrote one of the first computer programs in the 19th century."},
    {"uz": "Shaxmatdagi mumkin bo'lgan o'yinlar soni kuzatiladigan koinotdagi atomlardan ko'p.", "ru": "Возможных шахматных партий больше, чем атомов в наблюдаемой Вселенной.", "en": "There are more possible chess games than atoms in the observable universe."},
    {"uz": "Koalalar sutkasiga 20 soatgacha uxlashi mumkin.", "ru": "Коалы могут спать до 20 часов в сутки.", "en": "Koalas can sleep up to 20 hours a day."},
    {"uz": "Yer yadrosining harorati Quyosh sirtiga yaqin — taxminan 5000°C dan yuqori.", "ru": "Температура ядра Земли близка к температуре поверхности Солнца — свыше 5000°C.", "en": "Earth's core is roughly as hot as the Sun's surface — over 5,000°C."},
    {"uz": "Ibn Sinoning \"Tib qonunlari\" Yevropada asrlar davomida tibbiyot darsligi bo'lgan.", "ru": "«Канон врачебной науки» Ибн Сины веками был учебником медицины в Европе.", "en": "Avicenna's \"Canon of Medicine\" was a medical textbook in Europe for centuries."},
    {"uz": "Pluton 2006-yilda mitti sayyora deb qayta tasniflangan.", "ru": "В 2006 году Плутон переклассифицировали в карликовую планету.", "en": "Pluto was reclassified as a dwarf planet in 2006."},
    {"uz": "Inson yuragi bir kunda taxminan 100 000 marta uradi.", "ru": "Сердце человека бьётся около 100 000 раз в день.", "en": "The human heart beats about 100,000 times a day."},
    {"uz": "Xitoy devorini Oydan oddiy ko'z bilan ko'rib bo'lmaydi — bu keng tarqalgan afsona.", "ru": "Великую Китайскую стену нельзя увидеть с Луны невооружённым глазом — это миф.", "en": "You can't see the Great Wall of China from the Moon with the naked eye — it's a myth."},
    {"uz": "Telegram 2013-yilda ishga tushirilgan.", "ru": "Telegram был запущен в 2013 году.", "en": "Telegram was launched in 2013."},
    {"uz": "\"Robot\" so'zi chex tilidagi \"robota\" — majburiy mehnat so'zidan olingan.", "ru": "Слово «робот» происходит от чешского «robota» — подневольный труд.", "en": "The word \"robot\" comes from the Czech \"robota\", meaning forced labor."},
    {"uz": "Everest har yili bir necha millimetrga o'sib boradi.", "ru": "Эверест каждый год становится выше на несколько миллиметров.", "en": "Mount Everest grows a few millimeters every year."},
    {"uz": "Suv \"uchlik nuqta\"da bir vaqtning o'zida qaynashi va muzlashi mumkin.", "ru": "В «тройной точке» вода может одновременно кипеть и замерзать.", "en": "At its \"triple point\", water can boil and freeze at the same time."},
]

# ---------------------------------------------------------------- QIZIQARLI SAVOLLAR
QUESTIONS: list[dict] = [
    {"uz": "Agar bitta super kuchga ega bo'lsang, qaysi birini tanlarding va nima uchun?", "ru": "Если бы у тебя была одна суперсила, какую бы ты выбрал и почему?", "en": "If you could have one superpower, which would you choose and why?"},
    {"uz": "Vaqt mashinasi bo'lsa, o'tmishga borarmiding yoki kelajakka?", "ru": "Если бы была машина времени, ты бы отправился в прошлое или в будущее?", "en": "With a time machine, would you go to the past or the future?"},
    {"uz": "10 yildan keyin o'zingni qayerda ko'rasan?", "ru": "Где ты видишь себя через 10 лет?", "en": "Where do you see yourself in 10 years?"},
    {"uz": "Hayotingdagi eng yaxshi maslahat qaysi bo'lgan?", "ru": "Какой лучший совет ты получал в жизни?", "en": "What's the best advice you've ever received?"},
    {"uz": "Agar bir kun ko'rinmas bo'lib qolsang, nima qilarding?", "ru": "Что бы ты сделал, если бы на один день стал невидимым?", "en": "What would you do if you were invisible for a day?"},
    {"uz": "Qaysi kasbni bir kunga sinab ko'rishni xohlarding?", "ru": "Какую профессию ты хотел бы попробовать на один день?", "en": "Which job would you like to try for a single day?"},
    {"uz": "Agar biror tilni bir zumda o'rganib olsang, qaysi til bo'lardi?", "ru": "Если бы ты мог мгновенно выучить один язык, какой бы это был?", "en": "If you could instantly learn one language, which would it be?"},
    {"uz": "Kosmosga uchish imkoni bo'lsa, rozi bo'larmiding?", "ru": "Согласился бы ты полететь в космос, если бы была возможность?", "en": "Would you fly to space if you had the chance?"},
    {"uz": "Seni eng ko'p ilhomlantiradigan inson kim?", "ru": "Кто тебя вдохновляет больше всего?", "en": "Who inspires you the most?"},
    {"uz": "Qaysi odatingni bugundan boshlab o'zgartirmoqchisan?", "ru": "Какую привычку ты хочешь изменить, начиная с сегодняшнего дня?", "en": "Which habit would you like to change starting today?"},
    {"uz": "Agar o'z ilovangni yaratsang, u nima qilardi?", "ru": "Если бы ты создал своё приложение, что бы оно делало?", "en": "If you built your own app, what would it do?"},
    {"uz": "Hayvonlar bilan gaplasha olsang, birinchi kimdan nima so'rarding?", "ru": "Если бы ты мог говорить с животными, кого и о чём спросил бы первым?", "en": "If you could talk to animals, who would you ask first, and what?"},
    {"uz": "Sen uchun ideal dam olish kuni qanday o'tadi?", "ru": "Как выглядит твой идеальный выходной?", "en": "What does your perfect day off look like?"},
    {"uz": "Qaysi kitob yoki film hayotga bo'lgan qarashingni o'zgartirgan?", "ru": "Какая книга или фильм изменили твой взгляд на жизнь?", "en": "Which book or film changed how you see life?"},
    {"uz": "Bir million tanga topsang, NEXUS do'konida nima sotib olarding? 😄", "ru": "Если бы ты нашёл миллион монет, что купил бы в магазине NEXUS? 😄", "en": "If you found a million coins, what would you buy in the NEXUS shop? 😄"},
]

# ---------------------------------------------------------------- KULGILI JAVOBLAR
JOKES: list[dict] = [
    {"uz": "Dasturchi do'koniga kirdi: \"Bitta non bering, agar tuxum bo'lsa — 10 ta\". U 10 ta non bilan qaytdi. 🍞", "ru": "Программиста попросили: «Купи батон, а если будут яйца — возьми десяток». Он вернулся с десятью батонами. 🍞", "en": "A programmer was told: \"Buy a loaf of bread, and if they have eggs, get a dozen.\" He came back with 12 loaves. 🍞"},
    {"uz": "Wi-Fi uzildi... Oilam bilan 15 daqiqa gaplashdim. Yaxshi odamlar ekan! 😄", "ru": "Отключили Wi-Fi... Поговорил с семьёй 15 минут. Хорошие, оказывается, люди! 😄", "en": "The Wi-Fi went down... I talked to my family for 15 minutes. They seem like nice people! 😄"},
    {"uz": "Robotdan so'rashdi: \"Charchadingmi?\" U javob berdi: \"Yo'q, faqat batareyam ruhan tushkun.\" 🤖", "ru": "Робота спросили: «Устал?» Он ответил: «Нет, просто батарейка морально подавлена». 🤖", "en": "Someone asked a robot, \"Are you tired?\" It replied, \"No, my battery is just emotionally drained.\" 🤖"},
    {"uz": "Matematika kitobi nega xafa? Chunki unda juda ko'p muammolar bor. 📘", "ru": "Почему учебник математики грустит? У него слишком много проблем. 📘", "en": "Why was the math book sad? It had too many problems. 📘"},
    {"uz": "Ertalab soat 7 da uyg'onish rejasi: 7:00, 7:05, 7:10, 7:15... va nihoyat 8:30. ⏰", "ru": "План проснуться в 7:00: 7:00, 7:05, 7:10, 7:15... и наконец 8:30. ⏰", "en": "My plan to wake up at 7: 7:00, 7:05, 7:10, 7:15... and finally 8:30. ⏰"},
    {"uz": "Kompyuter shifokorga bordi. Diagnoz: virus. Retsept: ikki marta qayta yuklash. 💻", "ru": "Компьютер пошёл к врачу. Диагноз: вирус. Рецепт: две перезагрузки. 💻", "en": "A computer went to the doctor. Diagnosis: a virus. Prescription: reboot twice. 💻"},
    {"uz": "Parol: \"noto'g'ri\". Endi kompyuter har safar \"Parolingiz noto'g'ri\" deganda men to'g'ri yozganimni bilaman. 🔐", "ru": "Поставил пароль «неверный». Теперь, когда компьютер пишет «Пароль неверный», я знаю, что ввёл правильно. 🔐", "en": "I set my password to \"incorrect\". Now when it says \"Your password is incorrect\", I know I typed it right. 🔐"},
    {"uz": "Dangasa mushuk: \"Bugun nima qilaman? Kecha nima qilgan bo'lsam — o'shani: hech narsa.\" 🐱", "ru": "Ленивый кот: «Что буду делать сегодня? То же, что вчера — ничего». 🐱", "en": "Lazy cat: \"What will I do today? Same as yesterday — nothing.\" 🐱"},
    {"uz": "O'qituvchi: \"Uy vazifang qani?\" O'quvchi: \"Uni bulutga saqlagandim, yomg'ir yog'ib ketdi.\" ☁️", "ru": "Учитель: «Где домашка?» Ученик: «Сохранил в облако, а пошёл дождь». ☁️", "en": "Teacher: \"Where's your homework?\" Student: \"I saved it to the cloud, then it rained.\" ☁️"},
    {"uz": "Telefonim 1% da: \"Meni zaryadga qo'y!\" Men: \"Yana bitta video...\" 🔋", "ru": "Телефон на 1%: «Поставь меня на зарядку!» Я: «Ещё одно видео...» 🔋", "en": "My phone at 1%: \"Charge me!\" Me: \"Just one more video...\" 🔋"},
    {"uz": "Eng tez sport turi — maoshdan keyingi pulni sarflash. 🏃💸", "ru": "Самый быстрый вид спорта — тратить деньги после зарплаты. 🏃💸", "en": "The fastest sport in the world: spending money right after payday. 🏃💸"},
    {"uz": "Bug topdim! Tuzatdim! Endi 3 ta yangi bug paydo bo'ldi. Bu — dasturlash. 🐞", "ru": "Нашёл баг! Исправил! Теперь появились три новых. Это — программирование. 🐞", "en": "Found a bug! Fixed it! Now there are three new ones. That's programming. 🐞"},
]

# ---------------------------------------------------------------- KUNLIK ILHOM
INSPIRATION: list[dict] = [
    {"uz": "Bugungi kichik qadam — ertangi katta g'alabaning poydevori. 🚀", "ru": "Маленький шаг сегодня — фундамент большой победы завтра. 🚀", "en": "Today's small step is the foundation of tomorrow's big win. 🚀"},
    {"uz": "Xato qilishdan qo'rqma — qo'rquv sababli harakat qilmaslikdan qo'rq. 💪", "ru": "Не бойся ошибок — бойся бездействия из-за страха. 💪", "en": "Don't fear mistakes — fear standing still because of fear. 💪"},
    {"uz": "Har kuni 1% yaxshilan — bir yilda o'zingni tanimay qolasan. 📈", "ru": "Становись лучше на 1% каждый день — через год себя не узнаешь. 📈", "en": "Get 1% better every day — in a year you won't recognize yourself. 📈"},
    {"uz": "Bilim — hech kim tortib ololmaydigan yagona boylik. 📚", "ru": "Знания — единственное богатство, которое никто не отнимет. 📚", "en": "Knowledge is the only wealth no one can take from you. 📚"},
    {"uz": "Orzu qil, reja tuz, harakat qil — natija albatta keladi. ✨", "ru": "Мечтай, планируй, действуй — результат обязательно придёт. ✨", "en": "Dream, plan, act — the results will come. ✨"},
    {"uz": "Eng yaxshi vaqt — hozir. Ikkinchi eng yaxshi vaqt yo'q. ⏳", "ru": "Лучшее время — сейчас. Второго лучшего времени нет. ⏳", "en": "The best time is now. There is no second-best time. ⏳"},
    {"uz": "Intizom — motivatsiya tugagan joyda ham seni oldinga olib boradi. 🔥", "ru": "Дисциплина ведёт вперёд даже там, где заканчивается мотивация. 🔥", "en": "Discipline carries you forward even when motivation runs out. 🔥"},
    {"uz": "O'zingni boshqalar bilan emas, kechagi o'zing bilan solishtir. 🪞", "ru": "Сравнивай себя не с другими, а с собой вчерашним. 🪞", "en": "Compare yourself to who you were yesterday, not to others. 🪞"},
    {"uz": "Qiyinchilik — kuchliroq bo'lishing uchun berilgan mashg'ulot. 🏋️", "ru": "Трудности — это тренировка, чтобы ты стал сильнее. 🏋️", "en": "Challenges are training sessions to make you stronger. 🏋️"},
    {"uz": "Katta maqsadlar kichik odatlardan quriladi. 🧱", "ru": "Большие цели строятся из маленьких привычек. 🧱", "en": "Big goals are built from small habits. 🧱"},
    {"uz": "Sen o'ylaganingdan ham kuchlisan. Bugun buni isbotla! 🌟", "ru": "Ты сильнее, чем думаешь. Докажи это сегодня! 🌟", "en": "You're stronger than you think. Prove it today! 🌟"},
    {"uz": "Har bir mutaxassis qachonlardir boshlovchi bo'lgan. 🌱", "ru": "Каждый эксперт когда-то был новичком. 🌱", "en": "Every expert was once a beginner. 🌱"},
    {"uz": "Vaqtingni qadrla — u qaytib kelmaydigan yagona resurs. ⌛", "ru": "Цени своё время — это единственный ресурс, который не возвращается. ⌛", "en": "Value your time — it's the one resource that never comes back. ⌛"},
    {"uz": "Muvaffaqiyat — har kuni takrorlanadigan kichik harakatlar yig'indisi. 🏆", "ru": "Успех — это сумма маленьких усилий, повторяемых каждый день. 🏆", "en": "Success is the sum of small efforts repeated every day. 🏆"},
    {"uz": "Bugun o'rgangan bitta yangi narsang ham — g'alaba. 💡", "ru": "Даже одна новая вещь, которую ты узнал сегодня, — уже победа. 💡", "en": "Even one new thing you learn today is a victory. 💡"},
]

# ---------------------------------------------------------------- SHAXSIYAT TESTI
# Har bir variant 0..3 turga ball beradi: 0 Kashfiyotchi, 1 Ijodkor, 2 Mutafakkir, 3 Yetakchi
PERSONALITY_QUESTIONS: list[dict] = [
    {"q": {"uz": "Bo'sh vaqtingda nima qilishni yoqtirasan?", "ru": "Чем ты любишь заниматься в свободное время?", "en": "What do you like to do in your free time?"},
     "options": [{"uz": "Yangi joylarni kashf qilish", "ru": "Открывать новые места", "en": "Explore new places"},
                 {"uz": "Chizish, yozish, yaratish", "ru": "Рисовать, писать, творить", "en": "Draw, write, create"},
                 {"uz": "Kitob o'qish, o'rganish", "ru": "Читать, изучать", "en": "Read and learn"},
                 {"uz": "Do'stlar bilan loyiha boshlash", "ru": "Запускать проекты с друзьями", "en": "Start projects with friends"}]},
    {"q": {"uz": "Muammoga duch kelsang...", "ru": "Когда сталкиваешься с проблемой...", "en": "When you face a problem..."},
     "options": [{"uz": "Darhol sinab ko'raman", "ru": "Сразу пробую", "en": "I try things right away"},
                 {"uz": "G'ayrioddiy yechim izlayman", "ru": "Ищу необычное решение", "en": "I look for an unusual solution"},
                 {"uz": "Chuqur tahlil qilaman", "ru": "Глубоко анализирую", "en": "I analyze it deeply"},
                 {"uz": "Jamoani yig'aman", "ru": "Собираю команду", "en": "I gather a team"}]},
    {"q": {"uz": "Qaysi so'z senga ko'proq mos?", "ru": "Какое слово тебе подходит больше?", "en": "Which word fits you best?"},
     "options": [{"uz": "Sarguzasht", "ru": "Приключение", "en": "Adventure"},
                 {"uz": "Ilhom", "ru": "Вдохновение", "en": "Inspiration"},
                 {"uz": "Mantiq", "ru": "Логика", "en": "Logic"},
                 {"uz": "G'alaba", "ru": "Победа", "en": "Victory"}]},
    {"q": {"uz": "Ideal kasbing qaysi?", "ru": "Твоя идеальная профессия?", "en": "Your ideal profession?"},
     "options": [{"uz": "Sayohatchi bloger", "ru": "Тревел-блогер", "en": "Travel blogger"},
                 {"uz": "Dizayner yoki rassom", "ru": "Дизайнер или художник", "en": "Designer or artist"},
                 {"uz": "Olim yoki dasturchi", "ru": "Учёный или программист", "en": "Scientist or programmer"},
                 {"uz": "Tadbirkor yoki rahbar", "ru": "Предприниматель или руководитель", "en": "Entrepreneur or leader"}]},
    {"q": {"uz": "Do'stlaring seni qanday ta'riflaydi?", "ru": "Как тебя описывают друзья?", "en": "How do your friends describe you?"},
     "options": [{"uz": "Jasur", "ru": "Смелый", "en": "Brave"},
                 {"uz": "Ijodkor", "ru": "Креативный", "en": "Creative"},
                 {"uz": "Aqlli", "ru": "Умный", "en": "Smart"},
                 {"uz": "Ishonchli", "ru": "Надёжный", "en": "Reliable"}]},
]

PERSONALITY_RESULTS: list[dict] = [
    {"uz": "🧭 <b>Kashfiyotchi</b>\nSen yangilikka intiluvchan, jasur va qiziquvchan insonsan. Noma'lum yo'llar seni qo'rqitmaydi — aksincha, ilhomlantiradi!",
     "ru": "🧭 <b>Исследователь</b>\nТы стремишься к новому, смел и любознателен. Неизвестные пути тебя не пугают — наоборот, вдохновляют!",
     "en": "🧭 <b>Explorer</b>\nYou're curious, brave and drawn to the new. Unknown paths don't scare you — they inspire you!"},
    {"uz": "🎨 <b>Ijodkor</b>\nSening dunyoqarashing betakror. G'oyalar, ranglar va so'zlar — sening kuching. Dunyoni chiroyliroq qilasan!",
     "ru": "🎨 <b>Творец</b>\nУ тебя уникальный взгляд на мир. Идеи, цвета и слова — твоя сила. Ты делаешь мир красивее!",
     "en": "🎨 <b>Creator</b>\nYou see the world in a unique way. Ideas, colors and words are your power. You make the world more beautiful!"},
    {"uz": "🧠 <b>Mutafakkir</b>\nSen chuqur o'ylaysan va mantiqqa tayanasan. Murakkab masalalar sen uchun qiziqarli jumboq!",
     "ru": "🧠 <b>Мыслитель</b>\nТы мыслишь глубоко и опираешься на логику. Сложные задачи для тебя — интересная головоломка!",
     "en": "🧠 <b>Thinker</b>\nYou think deeply and rely on logic. Hard problems are fascinating puzzles to you!"},
    {"uz": "👑 <b>Yetakchi</b>\nSen odamlarni birlashtirasan va maqsad sari olib borasan. Mas'uliyat sen uchun yuk emas — imkoniyat!",
     "ru": "👑 <b>Лидер</b>\nТы объединяешь людей и ведёшь их к цели. Ответственность для тебя не груз, а возможность!",
     "en": "👑 <b>Leader</b>\nYou bring people together and lead them to a goal. Responsibility isn't a burden for you — it's an opportunity!"},
]
