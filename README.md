# 🚀 ABDULLOH NEXUS — Telegram bot

**ABDULLOH NEXUS** — Abdulloh tomonidan yaratilgan futuristik raqamli olam: sun'iy intellekt, o'yinlar,
virtual iqtisod, reyting, foydali vositalar va to'liq admin panel jamlangan Telegram bot.

- Tillar: 🇺🇿 O'zbekcha (asosiy), 🇷🇺 Русский, 🇬🇧 English
- Texnologiyalar: Python 3.12, aiogram 3, PostgreSQL, SQLAlchemy 2 (async), Alembic, Redis, Docker
- Ishga tushirish: long polling (standart) yoki webhook

> ⚠️ Bot tayyor holatda keladi, lekin uni **sizning serveringizga** joylash kerak — quyidagi
> "VPS'ga joylash" bo'limidagi qadamlarni bajaring. Bot tokeni va server ma'lumotlari faqat sizda bo'ladi.

> ▲ **Vercel'ga joylash** (webhook, Neon + Upstash) — alohida qo'llanma: **[VERCEL.md](VERCEL.md)**.

---

## 📦 Imkoniyatlar

| Bo'lim | Nima bor |
|---|---|
| 🤖 **AI CENTER** | AI suhbat, yordamchi, matn yaratish, tarjima (8 til), qisqacha mazmun, uy vazifasi, ijodiy yozuv, kod yordamchisi, savol-javob. Kunlik limit, cooldown, suhbat tarixi. |
| 🎮 **GAMING CENTER** | Viktorina, matematika (3 daraja), so'z topish, topishmoq, rost/yolg'on, sonni top, kunlik sinov. XP, darajalar, tangalar. |
| 🌌 **ENTERTAINMENT** | Qiziqarli faktlar, savollar, kulgili javoblar, kunlik ilhom, shaxsiyat testi, trivia, tosh-qaychi-qog'oz. |
| 👤 **MY PROFILE** | NEXUS ID, ro'yxatdan o'tgan sana, daraja va progress, XP, tangalar, reyting o'rni, yutuqlar, statistika, til. |
| 💎 **NEXUS ECONOMY** | Hamyon, tranzaksiyalar tarixi, do'kon (nishonlar, XP x2, seriya himoyasi), inventar, kunlik missiyalar, jamoaviy sinov, referal. |
| 🏆 **LEADERBOARD** | XP, tangalar, kunlik musobaqa (bugungi XP), referallar bo'yicha top-100, sahifalash, o'z o'rningiz. |
| 🛠 **TOOLS CENTER** | Xavfsiz kalkulyator, birlik konvertori (8 kategoriya), matn vositalari (lotin↔kirill), parol generatori, QR kod, tasodifiy son/zar/tanga, sana-vaqt vositalari. |
| 🎁 **DAILY REWARDS** | Kunlik bonus, o'suvchi seriya, seriya himoyasi, kunlik sinov va missiyalar. |
| ⚙️ **SETTINGS** | Til tanlash, inventar/nishon, yordam. |
| 🔐 **ADMIN PANEL** | Statistika, faol foydalanuvchilar, baza statistikasi, xabar tarqatish, foydalanuvchilarni boshqarish (ban, tanga), texnik rejim, bot sozlamalari, xatolar logi, admin amallari logi. |

💡 NEXUS tangalari **faqat virtual** — real pul qiymati yo'q, sotib olinmaydi va yechib olinmaydi.

---

## 🗂 Loyiha tuzilmasi

```
abdulloh_nexus/
├── bot.py                  # kirish nuqtasi (polling / webhook, health-check)
├── config.py               # .env dan sozlamalar (pydantic-settings)
├── requirements.txt / requirements-dev.txt
├── Dockerfile / docker-compose.yml / .env.example / alembic.ini
├── database/   models.py · database.py · repositories.py
├── handlers/   start · ai · games · entertainment · profile · economy · leaderboard · tools · settings · admin · errors · fallback
├── keyboards/  main.py · inline.py · callbacks.py
├── services/   ai · game · game_logic · economy · reward · referral · achievement · admin · settings · levels
├── middlewares/ throttling · db_session · user_registration · maintenance
├── locales/    texts.py (uz/ru/en) · __init__.py (t())
├── data/       content.py (viktorina, faktlar, topishmoqlar...) · catalog.py (o'yinlar, yutuqlar, do'kon, missiyalar)
├── states/     FSM holatlari
├── utils/      helpers · validators · calculator · converter · text_tools · logging_config
├── migrations/ Alembic migratsiyalari
├── deploy/     nginx.conf (webhook uchun)
├── scripts/    docker-entrypoint.sh · backup.sh · restore.sh
└── tests/      pytest testlari
```

---

## 🤖 1-qadam: BotFather'da bot yaratish

1. Telegram'da **@BotFather** ni oching → `/newbot`.
2. Bot nomini kiriting: `ABDULLOH NEXUS`.
3. Username kiriting (oxiri `bot` bilan tugashi shart), masalan: `abdulloh_nexus_bot`.
4. BotFather bergan **tokenni** saqlang — bu `BOT_TOKEN`. Uni hech kimga bermang!
5. Qo'shimcha sozlamalar (ixtiyoriy, lekin tavsiya etiladi):
   - `/setdescription` → *"🚀 ABDULLOH NEXUS — sun'iy intellekt, o'yinlar, mukofotlar va cheksiz imkoniyatlar olami."*
   - `/setabouttext` → *"Abdulloh tomonidan yaratilgan futuristik raqamli olam 🌌"*
   - `/setuserpic` → bot logotipini yuklang (to'q binafsha/ko'k uslubda).
   - `/setprivacy` → **Enable** (bot faqat shaxsiy chatlarda ishlaydi).
   - Buyruqlar menyusini qo'lda kiritish shart emas — bot ishga tushganda `/start, /menu, /profile, /daily, /lang, /help, /cancel`
     buyruqlarini uch tilda o'zi o'rnatadi.
6. O'zingizning **raqamli Telegram ID** ingizni biling: **@userinfobot** ga yozing → `Id: 123456789`. Bu `ADMIN_IDS`.
   (Admin huquqi username orqali emas, faqat raqamli ID orqali beriladi.)

---

## 💻 2-qadam: Kompyuterda sinab ko'rish (ixtiyoriy)

Docker'siz, SQLite bilan tez sinov:

```bash
cd abdulloh_nexus
python3.12 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env                 # Windows: copy .env.example .env
```

`.env` ni tahrirlang:

```env
BOT_TOKEN=<BotFather tokeni>
ADMIN_IDS=<sizning raqamli ID>
DATABASE_URL=sqlite+aiosqlite:///./nexus.db
REDIS_URL=
```

Keyin:

```bash
alembic upgrade head     # jadvallarni yaratadi
python bot.py            # botni ishga tushiradi
```

Telegram'da botingizga `/start` yozing. To'xtatish — `Ctrl+C`.

---

## 🌐 3-qadam: VPS'ga joylash (24/7 ishlashi uchun)

Tavsiya: Ubuntu 22.04 / 24.04, kamida 1 vCPU, 1 GB RAM (2 GB qulayroq).

### 3.1. Serverga ulanish va Docker o'rnatish

```bash
ssh root@SERVER_IP

apt update && apt upgrade -y
curl -fsSL https://get.docker.com | sh
docker --version && docker compose version
```

### 3.2. Loyihani serverga yuklash

Kompyuteringizdan (ZIP arxiv bilan):

```bash
scp abdulloh_nexus.zip root@SERVER_IP:/opt/
ssh root@SERVER_IP
cd /opt && apt install -y unzip && unzip abdulloh_nexus.zip && cd abdulloh_nexus
```

(Yoki GitHub'ga yuklagan bo'lsangiz: `git clone <repo> /opt/abdulloh_nexus`.)

### 3.3. `.env` faylini to'ldirish

```bash
cp .env.example .env
nano .env
```

Albatta o'zgartiring:

- `BOT_TOKEN` — BotFather tokeni
- `ADMIN_IDS` — raqamli ID(lar), vergul bilan
- `POSTGRES_PASSWORD` — uzun tasodifiy parol (faqat harf va raqam). Masalan: `openssl rand -hex 24`
- `DATABASE_URL` dagi parolni ham xuddi shunga almashtiring (docker-compose uni avtomatik ham qayta yozadi)
- `AI_API_KEY` — AI xizmati kaliti (quyidagi "AI ulash" bo'limiga qarang)

Faylni himoyalang:

```bash
chmod 600 .env
```

### 3.4. Ishga tushirish

```bash
docker compose up -d --build
```

Nima bo'ladi:
1. PostgreSQL va Redis ishga tushadi (health-check bilan).
2. Bot konteyneri bazani kutadi va **`alembic upgrade head`** migratsiyalarini avtomatik qo'llaydi.
3. Bot long polling rejimida ishlaydi. `restart: unless-stopped` — server qayta yuklansa ham bot o'zi qayta ishga tushadi.

Tekshirish:

```bash
docker compose ps                 # barcha xizmatlar "healthy" bo'lishi kerak
docker compose logs -f bot        # loglar (chiqish: Ctrl+C)
```

Logda `🚀 ABDULLOH NEXUS ishga tushdi: @sizning_bot` yozuvi chiqsa — bot ishlayapti. Telegram'da `/start` bosing,
admin bo'lsangiz bosh menyuda **🔐 ADMIN PANEL** tugmasi ko'rinadi (yoki `/admin`).

### 3.5. Kundalik buyruqlar

```bash
docker compose restart bot                      # qayta ishga tushirish
docker compose down                             # to'xtatish (ma'lumotlar saqlanadi)
docker compose logs --tail=200 bot              # oxirgi loglar
docker compose exec bot alembic current         # joriy migratsiya
docker compose exec bot alembic upgrade head    # migratsiyalarni qo'lda qo'llash
```

Yangilash (kod o'zgarganda):

```bash
cd /opt/abdulloh_nexus
# yangi fayllarni yuklang (scp yoki git pull)
docker compose up -d --build
```

### 3.6. Zaxira nusxalar (backup)

```bash
./scripts/backup.sh                                   # backups/nexus_YYYYMMDD_HHMMSS.sql.gz
./scripts/restore.sh backups/nexus_....sql.gz        # tiklash (diqqat: joriy ma'lumot ustidan yoziladi)
```

Har kuni avtomatik zaxira (cron):

```bash
crontab -e
# qo'shing:
30 3 * * * cd /opt/abdulloh_nexus && ./scripts/backup.sh >> /var/log/nexus_backup.log 2>&1
```

Skript 14 kundan eski zaxiralarni o'zi o'chiradi. Muhim: zaxiralarni vaqti-vaqti bilan boshqa joyga (kompyuter, bulut) ham ko'chiring.

### 3.7. Health-check

Bot ichida `http://127.0.0.1:8080/health` ishlaydi (bazaga ulanishni tekshiradi). Docker `HEALTHCHECK` shundan foydalanadi:
`docker compose ps` da `healthy` ko'rinadi.

---

## 🔗 Webhook rejimi (ixtiyoriy)

Long polling ko'p hollarda yetarli. Webhook uchun domen va SSL kerak.

1. Domen A-yozuvini server IP ga yo'naltiring (masalan `bot.example.com`).
2. SSL sertifikat oling:
   ```bash
   apt install -y certbot
   certbot certonly --standalone -d bot.example.com
   ```
3. `deploy/nginx.conf` ichidagi `bot.example.com` ni o'z domeningizga almashtiring.
4. `.env` da:
   ```env
   BOT_MODE=webhook
   WEBHOOK_BASE_URL=https://bot.example.com
   WEBHOOK_PATH=/webhook
   WEBHOOK_SECRET=<openssl rand -hex 32>
   ```
5. Ishga tushiring:
   ```bash
   docker compose --profile webhook up -d --build
   ```
   Bot webhook'ni o'zi o'rnatadi (`secret_token` bilan himoyalangan). Polling'ga qaytish uchun `BOT_MODE=polling` qilib qayta ishga tushiring.

---

## 🧠 AI ulash

Bot har qanday **OpenAI-compatible** API bilan ishlaydi (`/chat/completions`):

| Provayder | `AI_BASE_URL` | `AI_MODEL` (misol) |
|---|---|---|
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` |
| Groq | `https://api.groq.com/openai/v1` | `llama-3.1-8b-instant` |
| OpenRouter | `https://openrouter.ai/api/v1` | `meta-llama/llama-3.1-8b-instruct` |
| DeepSeek | `https://api.deepseek.com/v1` | `deepseek-chat` |
| Google Gemini | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.0-flash` |

Model nomlari vaqt o'tishi bilan o'zgaradi — provayder saytidagi joriy nomni tekshiring.
`AI_API_KEY` bo'sh bo'lsa, AI CENTER "🔴 sozlanmagan" deb ko'rsatiladi (bot ishlashda davom etadi).
Xarajatni nazorat qilish uchun `AI_DAILY_LIMIT` (foydalanuvchiga kunlik so'rov) va `AI_MAX_TOKENS` dan foydalaning.

---

## 🔐 Admin panel

- Kirish: bosh menyudagi **🔐 ADMIN PANEL** tugmasi yoki `/admin`.
- Faqat `ADMIN_IDS` dagi raqamli ID lar uchun ochiladi; boshqalar uchun bu tugma ham, buyruq ham ko'rinmaydi.
- Imkoniyatlar: statistika, baza statistikasi, xabar tarqatish (har qanday turdagi xabar, Telegram limitlariga rioya qilib,
  fon rejimida), foydalanuvchilar ro'yxati va qidiruv, ban/unban, tanga qo'shish/ayirish, texnik rejim, bot sozlamalari
  (kunlik mukofot, AI limit, referal mukofoti, jamoaviy maqsad...), xatolar logi, admin amallari logi.
- Har bir admin amali `admin_logs` jadvaliga yoziladi.

---

## 🧪 Testlar

```bash
pip install -r requirements-dev.txt
pytest -q
```

Testlar qamrovi:
- `tests/test_pure_logic.py` — kalkulyator xavfsizligi, konvertor, darajalar formulasi, o'yin mantiqi, validatorlar,
  transliteratsiya, parol generatori, logdagi maxfiy ma'lumotlarni yashirish;
- `tests/test_locales.py` — barcha matnlar 3 tilda borligi, placeholderlar mosligi, koddagi har bir kalit mavjudligi;
- `tests/test_services_db.py` — SQLite'da integratsion testlar: atomar balans, darajaga chiqish bonusi, kunlik mukofot
  (kuniga bir marta), viktorina g'alabasi va qayta mukofot olinmasligi, do'kon, referal faollashuvi, missiyalar.

Docker ichida: `docker compose run --rm bot sh -c "pip install pytest pytest-asyncio && pytest -q"` (tests papkasi
`.dockerignore` da — buning uchun lokal muhitda ishga tushirish qulayroq).

Qo'lda tekshirish ro'yxati: `/start` → har bir bosh menyu tugmasi → har bir o'yinni o'ynash → kunlik mukofot → do'kondan
xarid → nishon taqish → reyting tablari → har bir vosita → til almashtirish → admin panelning har bir bo'limi.

---

## 🛡 Ishlab chiqarish xavfsizligi ro'yxati

- [ ] `.env` faqat serverda, `chmod 600 .env`; git'ga qo'shilmagan (`.gitignore` da bor).
- [ ] `BOT_TOKEN` hech kimga ko'rsatilmagan. Oshkor bo'lsa — @BotFather → `/revoke` va yangisini qo'ying.
- [ ] `ADMIN_IDS` — faqat ishonchli odamlarning **raqamli** ID lari.
- [ ] `POSTGRES_PASSWORD` uzun va tasodifiy; PostgreSQL va Redis portlari tashqariga ochilmagan (compose'da `ports` yo'q).
- [ ] Server firewall: `ufw allow OpenSSH && ufw enable` (webhook bo'lsa `ufw allow 80,443/tcp`).
- [ ] SSH: parol o'rniga kalit bilan kirish, `root` login cheklangan.
- [ ] Webhook rejimida `WEBHOOK_SECRET` o'rnatilgan va HTTPS ishlatilgan.
- [ ] Kunlik zaxira (cron) sozlangan va tiklash bir marta sinab ko'rilgan.
- [ ] `AI_DAILY_LIMIT` va provayder hisobida xarajat limiti o'rnatilgan.
- [ ] Loglar tekshiriladi: `docker compose logs bot`; admin paneldagi "🐞 Xatolar logi".
- [ ] Muntazam yangilanishlar: `apt upgrade`, `docker compose pull && docker compose up -d --build`.

Kod darajasidagi himoyalar:
- Barcha maxfiy qiymatlar faqat muhit o'zgaruvchilarida; loglarda token, API kalit va DB paroli avtomatik `***` bilan yashiriladi.
- Admin huquqi faqat raqamli Telegram ID orqali (username'ga ishonilmaydi).
- Rate limiting (Redis yoki xotira) + AI uchun cooldown va kunlik limit.
- Barcha kiruvchi matnlar tekshiriladi (uzunlik, boshqaruv belgilari); kalkulyator `eval` ishlatmaydi (AST).
- SQL injection'dan himoya: faqat SQLAlchemy parametrlangan so'rovlari.
- Iqtisod: balans o'zgarishlari atomar `UPDATE ... RETURNING`, `balance >= 0` CHECK constraint, savepoint'lar,
  kunlik mukofot va yutuqlarda UNIQUE cheklovlar — ikki marta mukofot olish mumkin emas.
- O'yinlarda to'g'ri javob faqat serverda saqlanadi; sessiya bir marta yakunlanadi; vaqt chegarasi bor; kunlik tanga limiti.
- Referal: o'zini taklif qilish taqiqlangan (CHECK), har kim bir marta taklif qilinadi (UNIQUE), faqat yangi foydalanuvchi,
  kunlik limit, mukofot faqat taklif qilingan foydalanuvchi birinchi o'yinini yakunlagach beriladi.
- Global xato ushlagich: foydalanuvchiga do'stona xabar, xato `error_logs` ga yoziladi.
- Docker: root bo'lmagan foydalanuvchi, health-check, log rotatsiyasi, restart policy.

---

## 🧩 Kengaytirish

- Yangi viktorina savollari, faktlar, topishmoqlar: `data/content.py`.
- Yangi yutuq / do'kon mahsuloti / missiya: `data/catalog.py` + `locales/texts.py` dagi `ach_*`, `item_*`, `mission_*` kalitlari.
  Bot ishga tushganda ular bazaga avtomatik sinxronlanadi.
- Ma'lumotlar bazasi sxemasini o'zgartirsangiz: `alembic revision --autogenerate -m "tavsif"` → `alembic upgrade head`.

---

## ❓ Muammolar

| Belgisi | Yechim |
|---|---|
| `ValidationError: bot_token` | `.env` da `BOT_TOKEN` yo'q yoki fayl topilmadi |
| Bot javob bermayapti | `docker compose logs bot`; token to'g'riligini va boshqa joyda shu token bilan bot ishlamayotganini tekshiring |
| `Unauthorized` | Token noto'g'ri yoki bekor qilingan |
| Admin panel ko'rinmaydi | `ADMIN_IDS` da raqamli ID; `.env` o'zgargach `docker compose up -d` |
| AI "sozlanmagan" | `AI_API_KEY` bo'sh; to'ldirib, botni qayta ishga tushiring |
| `password authentication failed` | `.env` dagi `POSTGRES_PASSWORD` birinchi ishga tushirishdan keyin o'zgartirilgan — eski parolni qaytaring yoki `docker volume rm` (ma'lumotlar o'chadi!) |

---

Muallif: **Abdulloh** · ABDULLOH NEXUS 🌌
#   A t x a m o v _ A b d u l l o h  
 #   A t x a m o v v _ A b d u l l o h  
 