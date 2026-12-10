# ▲ ABDULLOH NEXUS'ni Vercel'ga joylash (webhook rejimi)

Vercel doimiy ishlaydigan server bermaydi: har bir Telegram xabari kelganda funksiya qisqa vaqt ishlaydi.
Shuning uchun bot Vercel'da **webhook** rejimida ishlaydi va unga ikkita bepul tashqi xizmat kerak:

| Xizmat | Nima uchun | Sayt |
|---|---|---|
| **Neon** | PostgreSQL ma'lumotlar bazasi (foydalanuvchilar, tangalar, XP) | neon.tech |
| **Upstash** | Redis (bot holatlari, anti-spam, dublikatlardan himoya) | upstash.com |

Kodda hammasi tayyor: `api/index.py` (Vercel funksiyasi), `vercel.json`, `.python-version`.
Siz faqat akkauntlar ochib, kalitlarni Vercel'ga kiritasiz. Taxminan 20–30 daqiqa.

> ⚠️ Vercel'ga o'tgach, kompyuteringizda `python bot.py` ni **ishga tushirmang**: u webhook'ni o'chirib,
> Vercel'dagi botni to'xtatib qo'yadi. Tasodifan ishga tushirsangiz — 6-qadamdagi setup havolasini qayta oching.

---

## 1-qadam. Neon — ma'lumotlar bazasi

1. **neon.tech** → *Sign up* (GitHub yoki Google bilan).
2. *Create project*: nomi `abdulloh-nexus`, region — **Europe (Frankfurt)** yoki sizga yaqinroq.
3. Loyiha ochilgach, **Connect** tugmasini bosing.
4. **Connection pooling** ni **o'chiring** (OFF) va ko'rsatilgan manzilni nusxalang. U shunday ko'rinadi:
   ```
   postgresql://neondb_owner:npg_XXXX@ep-xxxx.eu-central-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require
   ```
   Shundayligicha qoldiring — bot uni o'zi kerakli formatga o'tkazadi. Bu sizning **`DATABASE_URL`**.

## 2-qadam. Upstash — Redis

1. **upstash.com** → *Sign up* → **Redis** → *Create Database*.
2. Nomi `nexus`, region — Neon bilan bir xil yoki yaqin (masalan, Frankfurt).
3. Baza sahifasida **Connect** / *TCP* bo'limidagi `rediss://` bilan boshlanadigan manzilni nusxalang:
   ```
   rediss://default:AXXXX@xxxx.upstash.io:6379
   ```
   Bu sizning **`REDIS_URL`** (boshida `rediss` — ikkita **s** bilan bo'lishi kerak).

## 3-qadam. WEBHOOK_SECRET yaratish

Bu Telegram'dan kelgan so'rovlarni tekshiradigan maxfiy kalit. PowerShell'da:

```powershell
-join ((48..57)+(65..90)+(97..122) | Get-Random -Count 40 | ForEach-Object {[char]$_})
```

Chiqqan 40 belgili satrni saqlab qo'ying — bu **`WEBHOOK_SECRET`** (faqat harf va raqam).

## 4-qadam. Kodni GitHub'ga yuklash

1. **github.com** → *New repository* → nomi `abdulloh-nexus` → **Private** ni tanlang → *Create repository*.
2. Ochilgan sahifada **uploading an existing file** havolasini bosing.
3. ZIP arxivni **yangi, toza papkaga** oching va ichidagi **barcha fayl va papkalarni** (papkaning o'zini emas,
   uning ichidagilarni) brauzerga sudrab tashlang.
   - ⚠️ `.env`, `nexus.db`, `.venv` ni **yuklamang** — ular yangi ZIP'da yo'q, shuning uchun toza papkadan yuklang.
   - `vercel.json`, `.python-version`, `api` papkasi yuklanganini tekshiring.
4. Pastda *Commit changes* ni bosing.

## 5-qadam. Vercel'da loyiha yaratish

1. **vercel.com** → *Sign up* → **Continue with GitHub**.
2. *Add New…* → **Project** → `abdulloh-nexus` repozitoriyasini **Import** qiling.
3. **Framework Preset**: `Other` bo'lsin (boshqa narsa tanlangan bo'lsa, `Other` ga o'zgartiring). Build sozlamalariga tegmang.
4. **Environment Variables** bo'limiga quyidagilarni birma-bir qo'shing (Name — Value):

   | Name | Value |
   |---|---|
   | `BOT_TOKEN` | @BotFather tokeni |
   | `ADMIN_IDS` | @userinfobot bergan raqamingiz |
   | `DATABASE_URL` | 1-qadamdagi Neon manzili |
   | `REDIS_URL` | 2-qadamdagi Upstash manzili |
   | `WEBHOOK_SECRET` | 3-qadamdagi 40 belgili kalit |
   | `AI_API_KEY` | *(ixtiyoriy)* AI kaliti |
   | `AI_BASE_URL` | *(ixtiyoriy)* masalan `https://api.groq.com/openai/v1` |
   | `AI_MODEL` | *(ixtiyoriy)* provayderdagi model nomi |

   Har bir qiymat oxirida probel yoki izoh qolmasin.
5. **Deploy** ni bosing va 1–2 daqiqa kuting. Tugagach sizga `https://abdulloh-nexus-xxxx.vercel.app` manzili beriladi.

## 6-qadam. Botni ulash (bir marta)

Brauzerda oching (`SIZNING-MANZIL` va `KALIT` ni almashtiring):

```
https://SIZNING-MANZIL.vercel.app/api?setup=KALIT
```

Bu havola: bazada jadvallarni yaratadi (migratsiya), o'yin/yutuq/do'kon ma'lumotlarini yozadi, Telegram'ga
webhook'ni o'rnatadi va bot buyruqlarini sozlaydi. Natijada shunday javob chiqishi kerak:

```json
{"ok": true, "bot": "@sizning_bot", "link": "https://t.me/sizning_bot", "webhook": "https://.../api", ...}
```

`link` — botingizning tayyor havolasi. Telegram'da oching va `/start` bosing. 🎉

Holatni tekshirish: `https://SIZNING-MANZIL.vercel.app/` → `"database": true, "redis": true` bo'lishi kerak.

---

## Kodni yangilash

GitHub'dagi fayllarni yangilasangiz, Vercel avtomatik qayta deploy qiladi. Ma'lumotlar bazasi o'zgargan
yangilanishlardan keyin 6-qadamdagi setup havolasini yana bir marta oching (xavfsiz, takroriy ochish mumkin).

## Vercel rejimidagi farqlar

- **Xabar tarqatish** (admin panel) qismlarga bo'lib bajariladi: bir urinishda ~40 soniya ishlaydi; foydalanuvchilar
  ko'p bo'lsa «▶️ Davom ettirish» tugmasi chiqadi — tugaguncha bosib boring.
- **AI** javobi 40 soniyadan oshsa, "AI javob berishga ulgurmadi" xabari chiqadi — tezroq model tanlang.
- Loglar fayl emas, Vercel'da: *Project → Logs*.
- Bepul tariflarda limitlar bor (Vercel, Neon, Upstash) — foydalanuvchilar ko'payganda saytlardagi limitlarni tekshiring.

## Muammolar

| Belgisi | Sababi / yechimi |
|---|---|
| Setup: `WEBHOOK_SECRET o'rnatilmagan` | 5-qadamda `WEBHOOK_SECRET` qo'shilmagan. Qo'shib, *Deployments → Redeploy* |
| Setup: `Noto'g'ri setup kaliti` | Havoladagi kalit `WEBHOOK_SECRET` bilan bir xil emas |
| Setup: `SQLite ishlamaydi` | `DATABASE_URL` kiritilmagan |
| Setup: `password authentication failed` | Neon manzili to'liq nusxalanmagan |
| Bot `/start` ga javob bermaydi | Kompyuterda `python bot.py` ishlab qolgan bo'lishi mumkin — to'xtating va setup havolasini qayta oching. Keyin *Project → Logs* ni ko'ring |
| `"redis": false` | `REDIS_URL` qo'shilmagan yoki `redis://` deb yozilgan (`rediss://` kerak) |

Environment Variables o'zgartirilgandan keyin har doim **Redeploy** qiling — aks holda yangi qiymatlar ishlamaydi.
