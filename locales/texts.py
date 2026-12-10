"""Barcha foydalanuvchiga ko'rinadigan matnlar (uz — asosiy, ru, en).

HTML parse mode ishlatiladi: <b>, <i>, <code> teglari ruxsat etilgan.
Har bir kalitda uchala tildagi placeholderlar bir xil bo'lishi shart (testlarda tekshiriladi).
"""

TEXTS: dict[str, dict[str, str]] = {
    # ================================================================ UMUMIY
    "welcome": {
        "uz": "🚀 <b>ABDULLOH NEXUS</b> ga xush kelibsiz!\n\n"
              "Bu yerda seni sun'iy intellekt, qiziqarli o'yinlar, maxsus topshiriqlar, mukofotlar va cheksiz imkoniyatlar kutmoqda.\n\n"
              "O'z darajangni oshir, XP yig', yangi yutuqlarni och va NEXUS olamining eng kuchli foydalanuvchilaridan biriga aylan!",
        "ru": "🚀 Добро пожаловать в <b>ABDULLOH NEXUS</b>!\n\n"
              "Здесь тебя ждут искусственный интеллект, увлекательные игры, особые задания, награды и безграничные возможности.\n\n"
              "Повышай уровень, собирай XP, открывай новые достижения и стань одним из сильнейших пользователей вселенной NEXUS!",
        "en": "🚀 Welcome to <b>ABDULLOH NEXUS</b>!\n\n"
              "Artificial intelligence, exciting games, special missions, rewards and endless possibilities are waiting for you.\n\n"
              "Level up, collect XP, unlock new achievements and become one of the strongest users of the NEXUS universe!",
    },
    "main_menu": {
        "uz": "🚀 <b>ABDULLOH NEXUS</b>\n━━━━━━━━━━━━━━━\n👋 Salom, <b>{name}</b>!\nKerakli bo'limni tanlang 👇",
        "ru": "🚀 <b>ABDULLOH NEXUS</b>\n━━━━━━━━━━━━━━━\n👋 Привет, <b>{name}</b>!\nВыбери нужный раздел 👇",
        "en": "🚀 <b>ABDULLOH NEXUS</b>\n━━━━━━━━━━━━━━━\n👋 Hi, <b>{name}</b>!\nChoose a section 👇",
    },
    "choose_language": {
        "uz": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "ru": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "en": "🌐 Tilni tanlang / Выберите язык / Choose language:",
    },
    "language_changed": {"uz": "✅ Til o'zgartirildi: O'zbekcha", "ru": "✅ Язык изменён: Русский", "en": "✅ Language changed: English"},
    "help": {
        "uz": "ℹ️ <b>Yordam</b>\n\n"
              "/start — botni ishga tushirish\n/menu — bosh menyu\n/profile — profilim\n/daily — kunlik mukofot\n"
              "/lang — tilni o'zgartirish\n/cancel — joriy amalni bekor qilish\n\n"
              "💡 Barcha bo'limlar tugmalar orqali boshqariladi. XP yig'ib darajangni oshiring, tangalar bilan do'kondan "
              "nishon va bonuslar sotib oling. Tangalarning real pul qiymati yo'q.",
        "ru": "ℹ️ <b>Помощь</b>\n\n"
              "/start — запустить бота\n/menu — главное меню\n/profile — мой профиль\n/daily — ежедневная награда\n"
              "/lang — сменить язык\n/cancel — отменить текущее действие\n\n"
              "💡 Все разделы управляются кнопками. Собирай XP, повышай уровень, покупай за монеты значки и бонусы. "
              "Монеты не имеют реальной денежной ценности.",
        "en": "ℹ️ <b>Help</b>\n\n"
              "/start — start the bot\n/menu — main menu\n/profile — my profile\n/daily — daily reward\n"
              "/lang — change language\n/cancel — cancel current action\n\n"
              "💡 Everything is controlled with buttons. Collect XP, level up and buy badges and boosts with coins. "
              "Coins have no real-money value.",
    },
    "about": {
        "uz": "ℹ️ <b>ABDULLOH NEXUS haqida</b>\n━━━━━━━━━━━━━━━\n"
              "🌌 Abdulloh tomonidan yaratilgan futuristik raqamli olam.\n\n"
              "🤖 AI markazi — {ai_status}\n🎮 O'yinlar, XP, darajalar va yutuqlar\n💎 Virtual iqtisod va do'kon\n"
              "🏆 Global reyting va kunlik musobaqalar\n🛠 Foydali vositalar\n\n"
              "⚙️ Versiya: <code>{version}</code>\n💡 Tangalar faqat virtual — real pul qiymati yo'q.",
        "ru": "ℹ️ <b>О боте ABDULLOH NEXUS</b>\n━━━━━━━━━━━━━━━\n"
              "🌌 Футуристическая цифровая вселенная, созданная Abdulloh.\n\n"
              "🤖 AI-центр — {ai_status}\n🎮 Игры, XP, уровни и достижения\n💎 Виртуальная экономика и магазин\n"
              "🏆 Глобальный рейтинг и ежедневные соревнования\n🛠 Полезные инструменты\n\n"
              "⚙️ Версия: <code>{version}</code>\n💡 Монеты только виртуальные — без реальной стоимости.",
        "en": "ℹ️ <b>About ABDULLOH NEXUS</b>\n━━━━━━━━━━━━━━━\n"
              "🌌 A futuristic digital universe created by Abdulloh.\n\n"
              "🤖 AI center — {ai_status}\n🎮 Games, XP, levels and achievements\n💎 Virtual economy and shop\n"
              "🏆 Global leaderboard and daily competitions\n🛠 Handy tools\n\n"
              "⚙️ Version: <code>{version}</code>\n💡 Coins are virtual only — no real-money value.",
    },
    "cancelled": {"uz": "✖️ Amal bekor qilindi.", "ru": "✖️ Действие отменено.", "en": "✖️ Action cancelled."},
    "use_menu": {
        "uz": "🤔 Tushunmadim. Iltimos, quyidagi menyudan foydalaning 👇",
        "ru": "🤔 Не понял. Пожалуйста, воспользуйтесь меню ниже 👇",
        "en": "🤔 I didn't get that. Please use the menu below 👇",
    },
    "unknown_command": {
        "uz": "❓ Bunday buyruq yo'q. Bosh menyu 👇", "ru": "❓ Такой команды нет. Главное меню 👇", "en": "❓ Unknown command. Main menu 👇",
    },
    "button_outdated": {
        "uz": "⌛️ Bu tugma eskirgan. /menu ni bosing.", "ru": "⌛️ Эта кнопка устарела. Нажмите /menu.", "en": "⌛️ This button is outdated. Press /menu.",
    },
    "error_generic": {
        "uz": "⚠️ Kutilmagan xatolik yuz berdi. Iltimos, birozdan so'ng qayta urinib ko'ring.",
        "ru": "⚠️ Произошла непредвиденная ошибка. Пожалуйста, попробуйте позже.",
        "en": "⚠️ An unexpected error occurred. Please try again later.",
    },
    "banned": {
        "uz": "⛔️ Sizning akkauntingiz bloklangan.", "ru": "⛔️ Ваш аккаунт заблокирован.", "en": "⛔️ Your account has been banned.",
    },
    "maintenance": {
        "uz": "🛠 Bot hozir texnik xizmat ko'rsatish rejimida. Tez orada qaytamiz!",
        "ru": "🛠 Бот сейчас на техническом обслуживании. Скоро вернёмся!",
        "en": "🛠 The bot is under maintenance. We'll be back soon!",
    },
    "on": {"uz": "🟢 yoqilgan", "ru": "🟢 включён", "en": "🟢 on"},
    "off": {"uz": "⚪️ o'chirilgan", "ru": "⚪️ выключен", "en": "⚪️ off"},

    # ================================================================ TUGMALAR
    "btn_home": {"uz": "🏠 Bosh menyu", "ru": "🏠 Главное меню", "en": "🏠 Main menu"},
    "btn_back": {"uz": "⬅️ Orqaga", "ru": "⬅️ Назад", "en": "⬅️ Back"},
    "btn_admin": {"uz": "🔐 ADMIN PANEL", "ru": "🔐 АДМИН-ПАНЕЛЬ", "en": "🔐 ADMIN PANEL"},
    "btn_yes": {"uz": "✅ Ha", "ru": "✅ Да", "en": "✅ Yes"},
    "btn_no": {"uz": "❌ Yo'q", "ru": "❌ Нет", "en": "❌ No"},
    "btn_more": {"uz": "🔄 Yana", "ru": "🔄 Ещё", "en": "🔄 More"},
    "btn_again": {"uz": "🔄 Yana", "ru": "🔄 Ещё раз", "en": "🔄 Again"},
    "btn_claim": {"uz": "🎁 Mukofotni olish", "ru": "🎁 Забрать награду", "en": "🎁 Claim reward"},
    "btn_language": {"uz": "🌐 Til", "ru": "🌐 Язык", "en": "🌐 Language"},
    "btn_help": {"uz": "ℹ️ Yordam", "ru": "ℹ️ Помощь", "en": "ℹ️ Help"},
    "btn_games": {"uz": "🎮 O'yinlar", "ru": "🎮 Игры", "en": "🎮 Games"},
    "btn_tools": {"uz": "🛠 Vositalar", "ru": "🛠 Инструменты", "en": "🛠 Tools"},
    "btn_leaderboard": {"uz": "🏆 Reyting", "ru": "🏆 Рейтинг", "en": "🏆 Leaderboard"},
    "btn_achievements": {"uz": "🏅 Yutuqlar", "ru": "🏅 Достижения", "en": "🏅 Achievements"},
    "btn_stats": {"uz": "📊 Statistika", "ru": "📊 Статистика", "en": "📊 Statistics"},
    "btn_inventory": {"uz": "🎒 Inventar", "ru": "🎒 Инвентарь", "en": "🎒 Inventory"},
    "btn_referral": {"uz": "🤝 Do'stlarni taklif qilish", "ru": "🤝 Пригласить друзей", "en": "🤝 Invite friends"},
    "btn_transactions": {"uz": "📜 Tranzaksiyalar", "ru": "📜 Транзакции", "en": "📜 Transactions"},
    "btn_shop": {"uz": "🛒 Do'kon", "ru": "🛒 Магазин", "en": "🛒 Shop"},
    "btn_missions": {"uz": "🎯 Kunlik missiyalar", "ru": "🎯 Ежедневные миссии", "en": "🎯 Daily missions"},
    "btn_community": {"uz": "🌍 Jamoaviy sinov", "ru": "🌍 Общее испытание", "en": "🌍 Community challenge"},
    "btn_daily": {"uz": "🎁 Kunlik mukofot", "ru": "🎁 Ежедневная награда", "en": "🎁 Daily reward"},
    "btn_daily_challenge": {"uz": "🔥 Kunlik sinov", "ru": "🔥 Испытание дня", "en": "🔥 Daily challenge"},
    "btn_equip": {"uz": "Taqish: {icon}", "ru": "Надеть: {icon}", "en": "Equip: {icon}"},
    "btn_unequip": {"uz": "🚫 Nishonni olib tashlash", "ru": "🚫 Снять значок", "en": "🚫 Remove badge"},
    "btn_claim_mission": {"uz": "🎁 Olish: {name}", "ru": "🎁 Забрать: {name}", "en": "🎁 Claim: {name}"},

    # ================================================================ AI
    "ai_menu": {
        "uz": "🤖 <b>AI CENTER</b>\n━━━━━━━━━━━━━━━\nNEXUS AI har qanday savolingizga yordam beradi.\n\n"
              "Holat: {status}\n📨 Bugun qolgan so'rovlar: <b>{left}</b>\n\nRejimni tanlang 👇",
        "ru": "🤖 <b>AI CENTER</b>\n━━━━━━━━━━━━━━━\nNEXUS AI поможет с любым вопросом.\n\n"
              "Статус: {status}\n📨 Осталось запросов сегодня: <b>{left}</b>\n\nВыберите режим 👇",
        "en": "🤖 <b>AI CENTER</b>\n━━━━━━━━━━━━━━━\nNEXUS AI can help with anything.\n\n"
              "Status: {status}\n📨 Requests left today: <b>{left}</b>\n\nChoose a mode 👇",
    },
    "ai_on": {"uz": "🟢 faol", "ru": "🟢 активен", "en": "🟢 active"},
    "ai_off": {"uz": "🔴 sozlanmagan", "ru": "🔴 не настроен", "en": "🔴 not configured"},
    "ai_disabled": {
        "uz": "🔴 AI hozircha sozlanmagan. Bot egasi AI_API_KEY ni qo'shishi kerak.",
        "ru": "🔴 AI пока не настроен. Владелец бота должен добавить AI_API_KEY.",
        "en": "🔴 AI is not configured yet. The bot owner needs to add AI_API_KEY.",
    },
    "ai_mode_chat": {"uz": "AI suhbat", "ru": "AI-чат", "en": "AI chat"},
    "ai_mode_assistant": {"uz": "Yordamchi", "ru": "Ассистент", "en": "Assistant"},
    "ai_mode_generate": {"uz": "Matn yaratish", "ru": "Генерация текста", "en": "Text generation"},
    "ai_mode_translate": {"uz": "Tarjima", "ru": "Перевод", "en": "Translation"},
    "ai_mode_summarize": {"uz": "Qisqacha mazmun", "ru": "Краткое содержание", "en": "Summarize"},
    "ai_mode_homework": {"uz": "Uy vazifasi", "ru": "Домашнее задание", "en": "Homework help"},
    "ai_mode_creative": {"uz": "Ijodiy yozuv", "ru": "Творческое письмо", "en": "Creative writing"},
    "ai_mode_code": {"uz": "Kod yordamchisi", "ru": "Помощник по коду", "en": "Coding assistant"},
    "ai_mode_qa": {"uz": "Savol-javob", "ru": "Вопрос-ответ", "en": "Q/A"},
    "ai_hint_chat": {"uz": "Istalgan mavzuda yozing — suhbatlashamiz!", "ru": "Пишите на любую тему — поболтаем!", "en": "Write about anything — let's chat!"},
    "ai_hint_assistant": {"uz": "Vazifangizni yozing, masalan: «Ertangi kunimni rejalashtir».", "ru": "Опишите задачу, например: «Спланируй мой завтрашний день».", "en": "Describe your task, e.g. \"Plan my day tomorrow\"."},
    "ai_hint_generate": {"uz": "Qanday matn kerakligini yozing: post, xat, tavsif...", "ru": "Напишите, какой текст нужен: пост, письмо, описание...", "en": "Tell me what to write: a post, letter, description..."},
    "ai_hint_translate": {"uz": "Tarjima qilinadigan matnni yuboring.", "ru": "Отправьте текст для перевода.", "en": "Send the text to translate."},
    "ai_hint_summarize": {"uz": "Uzun matnni yuboring — qisqacha mazmunini beraman.", "ru": "Отправьте длинный текст — сделаю краткое содержание.", "en": "Send a long text — I'll summarize it."},
    "ai_hint_homework": {"uz": "Masala yoki savolni yuboring — bosqichma-bosqich tushuntiraman.", "ru": "Отправьте задачу — объясню пошагово.", "en": "Send the problem — I'll explain it step by step."},
    "ai_hint_creative": {"uz": "Mavzu bering: hikoya, she'r, ssenariy yoki shior.", "ru": "Дайте тему: рассказ, стих, сценарий или слоган.", "en": "Give me a topic: story, poem, script or slogan."},
    "ai_hint_code": {"uz": "Kod yoki dasturlash savolingizni yuboring.", "ru": "Отправьте код или вопрос по программированию.", "en": "Send your code or programming question."},
    "ai_hint_qa": {"uz": "Savolingizni yozing.", "ru": "Напишите ваш вопрос.", "en": "Type your question."},
    "ai_mode_started": {
        "uz": "🤖 Rejim: <b>{mode}</b>\n\n{hint}\n\n<i>Chiqish uchun «⏹ To'xtatish» tugmasini bosing.</i>",
        "ru": "🤖 Режим: <b>{mode}</b>\n\n{hint}\n\n<i>Для выхода нажмите «⏹ Стоп».</i>",
        "en": "🤖 Mode: <b>{mode}</b>\n\n{hint}\n\n<i>Press \"⏹ Stop\" to exit.</i>",
    },
    "ai_choose_target": {"uz": "🌐 Qaysi tilga tarjima qilamiz?", "ru": "🌐 На какой язык перевести?", "en": "🌐 Translate into which language?"},
    "btn_ai_reset": {"uz": "🧹 Suhbatni tozalash", "ru": "🧹 Очистить диалог", "en": "🧹 Clear chat"},
    "btn_ai_stop": {"uz": "⏹ To'xtatish", "ru": "⏹ Стоп", "en": "⏹ Stop"},
    "ai_history_cleared": {"uz": "🧹 Suhbat tarixi tozalandi.", "ru": "🧹 История диалога очищена.", "en": "🧹 Chat history cleared."},
    "ai_too_long": {"uz": "⚠️ Matn bo'sh yoki juda uzun (maksimum {max} belgi).", "ru": "⚠️ Текст пустой или слишком длинный (максимум {max} символов).", "en": "⚠️ Text is empty or too long (max {max} characters)."},
    "ai_cooldown": {"uz": "⏳ Biroz kuting, keyingi so'rovni bir necha soniyadan so'ng yuboring.", "ru": "⏳ Подождите несколько секунд перед следующим запросом.", "en": "⏳ Please wait a few seconds before the next request."},
    "ai_limit": {"uz": "📭 Bugungi AI limitingiz tugadi ({limit} ta). Ertaga yana urinib ko'ring!", "ru": "📭 Дневной лимит AI исчерпан ({limit}). Попробуйте завтра!", "en": "📭 You've reached today's AI limit ({limit}). Try again tomorrow!"},
    "ai_text_only": {"uz": "✍️ Iltimos, matn yuboring.", "ru": "✍️ Пожалуйста, отправьте текст.", "en": "✍️ Please send text."},
    "ai_error_disabled": {"uz": "🔴 AI sozlanmagan.", "ru": "🔴 AI не настроен.", "en": "🔴 AI is not configured."},
    "ai_error_timeout": {"uz": "⌛️ AI javob berishga ulgurmadi. Qayta urinib ko'ring.", "ru": "⌛️ AI не успел ответить. Попробуйте ещё раз.", "en": "⌛️ The AI took too long. Please try again."},
    "ai_error_rate_limit": {"uz": "🚦 AI xizmati band. Bir daqiqadan so'ng urinib ko'ring.", "ru": "🚦 AI-сервис перегружен. Попробуйте через минуту.", "en": "🚦 The AI service is busy. Try again in a minute."},
    "ai_error_api": {"uz": "⚠️ AI xizmatida xatolik. Keyinroq urinib ko'ring.", "ru": "⚠️ Ошибка AI-сервиса. Попробуйте позже.", "en": "⚠️ AI service error. Please try again later."},
    "ai_error_network": {"uz": "📡 AI serveriga ulanib bo'lmadi. Keyinroq urinib ko'ring.", "ru": "📡 Не удалось подключиться к AI-серверу. Попробуйте позже.", "en": "📡 Couldn't reach the AI server. Please try again later."},

    # ================================================================ O'YINLAR
    "games_menu": {
        "uz": "🎮 <b>GAMING CENTER</b>\n━━━━━━━━━━━━━━━\n🕹 O'ynalgan: <b>{played}</b> · 🏆 G'alabalar: <b>{won}</b>\n📅 Bugun: <b>{today}</b> ta o'yin\n\n"
              "Har bir g'alaba uchun XP va tangalar olasiz. O'yinni tanlang 👇",
        "ru": "🎮 <b>GAMING CENTER</b>\n━━━━━━━━━━━━━━━\n🕹 Сыграно: <b>{played}</b> · 🏆 Побед: <b>{won}</b>\n📅 Сегодня: <b>{today}</b> игр\n\n"
              "За каждую победу — XP и монеты. Выберите игру 👇",
        "en": "🎮 <b>GAMING CENTER</b>\n━━━━━━━━━━━━━━━\n🕹 Played: <b>{played}</b> · 🏆 Wins: <b>{won}</b>\n📅 Today: <b>{today}</b> games\n\n"
              "Every win gives XP and coins. Choose a game 👇",
    },
    "btn_quiz": {"uz": "❓ Viktorina", "ru": "❓ Викторина", "en": "❓ Quiz"},
    "btn_math": {"uz": "🧮 Matematika", "ru": "🧮 Математика", "en": "🧮 Math"},
    "btn_word": {"uz": "🔤 So'z topish", "ru": "🔤 Собери слово", "en": "🔤 Word scramble"},
    "btn_riddle": {"uz": "🧩 Topishmoq", "ru": "🧩 Загадка", "en": "🧩 Riddle"},
    "btn_truefalse": {"uz": "✅❌ Rostmi?", "ru": "✅❌ Правда?", "en": "✅❌ True or false"},
    "btn_guess": {"uz": "🔢 Sonni top", "ru": "🔢 Угадай число", "en": "🔢 Guess the number"},
    "btn_giveup": {"uz": "🏳️ Taslim bo'lish", "ru": "🏳️ Сдаться", "en": "🏳️ Give up"},
    "btn_play_again": {"uz": "🔄 Yana o'ynash", "ru": "🔄 Играть ещё", "en": "🔄 Play again"},
    "btn_true": {"uz": "✅ Rost", "ru": "✅ Правда", "en": "✅ True"},
    "btn_false": {"uz": "❌ Yolg'on", "ru": "❌ Ложь", "en": "❌ False"},
    "math_choose": {"uz": "🧮 Qiyinlik darajasini tanlang:", "ru": "🧮 Выберите сложность:", "en": "🧮 Choose difficulty:"},
    "math_easy": {"uz": "🟢 Oson", "ru": "🟢 Легко", "en": "🟢 Easy"},
    "math_medium": {"uz": "🟡 O'rta", "ru": "🟡 Средне", "en": "🟡 Medium"},
    "math_hard": {"uz": "🔴 Qiyin", "ru": "🔴 Сложно", "en": "🔴 Hard"},
    "quiz_question": {
        "uz": "❓ <b>Viktorina</b>\n\n{question}\n\n⏱ Vaqt: {sec} soniya",
        "ru": "❓ <b>Викторина</b>\n\n{question}\n\n⏱ Время: {sec} секунд",
        "en": "❓ <b>Quiz</b>\n\n{question}\n\n⏱ Time: {sec} seconds",
    },
    "tf_question": {
        "uz": "✅❌ <b>Rostmi yoki yolg'on?</b>\n\n«{statement}»\n\n⏱ Vaqt: {sec} soniya",
        "ru": "✅❌ <b>Правда или ложь?</b>\n\n«{statement}»\n\n⏱ Время: {sec} секунд",
        "en": "✅❌ <b>True or false?</b>\n\n\"{statement}\"\n\n⏱ Time: {sec} seconds",
    },
    "math_question": {
        "uz": "🧮 <b>Matematika</b> · {level}\n\n<code>{expr} = ?</code>\n\n✍️ Javobni raqam bilan yozing. ⏱ {sec} soniya",
        "ru": "🧮 <b>Математика</b> · {level}\n\n<code>{expr} = ?</code>\n\n✍️ Напишите ответ числом. ⏱ {sec} секунд",
        "en": "🧮 <b>Math</b> · {level}\n\n<code>{expr} = ?</code>\n\n✍️ Type the answer as a number. ⏱ {sec} seconds",
    },
    "daily_challenge_question": {
        "uz": "🔥 <b>Kunlik sinov</b>\nFaqat bitta urinish! Katta mukofot 💰\n\n<code>{expr} = ?</code>\n\n"
              "(Amallar tartibi: avval ko'paytirish va bo'lish)\n⏱ {sec} soniya",
        "ru": "🔥 <b>Испытание дня</b>\nТолько одна попытка! Большая награда 💰\n\n<code>{expr} = ?</code>\n\n"
              "(Порядок действий: сначала умножение и деление)\n⏱ {sec} секунд",
        "en": "🔥 <b>Daily challenge</b>\nOnly one attempt! Big reward 💰\n\n<code>{expr} = ?</code>\n\n"
              "(Order of operations: multiply and divide first)\n⏱ {sec} seconds",
    },
    "daily_challenge_done": {
        "uz": "✅ Bugungi kunlik sinovni bajargansiz. Ertaga yangi sinov!",
        "ru": "✅ Вы уже прошли испытание дня. Завтра будет новое!",
        "en": "✅ You've already done today's challenge. A new one tomorrow!",
    },
    "word_question": {
        "uz": "🔤 <b>So'z topish</b>\n\nHarflardan to'g'ri so'zni tuzing:\n\n<b>{letters}</b>\n\n✍️ So'zni yozing. ⏱ {sec} soniya",
        "ru": "🔤 <b>Собери слово</b>\n\nСоставьте слово из букв:\n\n<b>{letters}</b>\n\n✍️ Напишите слово. ⏱ {sec} секунд",
        "en": "🔤 <b>Word scramble</b>\n\nUnscramble the letters:\n\n<b>{letters}</b>\n\n✍️ Type the word. ⏱ {sec} seconds",
    },
    "riddle_question": {
        "uz": "🧩 <b>Topishmoq</b>\n\n{riddle}\n\n✍️ Javobingizni yozing. ⏱ {sec} soniya",
        "ru": "🧩 <b>Загадка</b>\n\n{riddle}\n\n✍️ Напишите ответ. ⏱ {sec} секунд",
        "en": "🧩 <b>Riddle</b>\n\n{riddle}\n\n✍️ Type your answer. ⏱ {sec} seconds",
    },
    "guess_question": {
        "uz": "🔢 <b>Sonni top</b>\n\nMen 1 dan 100 gacha son o'yladim. Sizda <b>{attempts}</b> ta urinish bor.\n✍️ Sonni yozing:",
        "ru": "🔢 <b>Угадай число</b>\n\nЯ загадал число от 1 до 100. У вас <b>{attempts}</b> попыток.\n✍️ Напишите число:",
        "en": "🔢 <b>Guess the number</b>\n\nI'm thinking of a number from 1 to 100. You have <b>{attempts}</b> attempts.\n✍️ Type a number:",
    },
    "guess_higher": {"uz": "⬆️ Kattaroq son! Qolgan urinishlar: {left}", "ru": "⬆️ Больше! Осталось попыток: {left}", "en": "⬆️ Higher! Attempts left: {left}"},
    "guess_lower": {"uz": "⬇️ Kichikroq son! Qolgan urinishlar: {left}", "ru": "⬇️ Меньше! Осталось попыток: {left}", "en": "⬇️ Lower! Attempts left: {left}"},
    "guess_range": {"uz": "⚠️ 1 dan 100 gacha butun son yozing.", "ru": "⚠️ Введите целое число от 1 до 100.", "en": "⚠️ Enter a whole number from 1 to 100."},
    "game_won": {"uz": "🎉 <b>To'g'ri! Ajoyib!</b>", "ru": "🎉 <b>Верно! Отлично!</b>", "en": "🎉 <b>Correct! Awesome!</b>"},
    "game_lost": {"uz": "😔 <b>Afsus, noto'g'ri.</b>\nTo'g'ri javob: <b>{answer}</b>", "ru": "😔 <b>Увы, неверно.</b>\nПравильный ответ: <b>{answer}</b>", "en": "😔 <b>Sorry, that's wrong.</b>\nCorrect answer: <b>{answer}</b>"},
    "game_expired": {"uz": "⌛️ <b>Vaqt tugadi!</b>\nTo'g'ri javob: <b>{answer}</b>", "ru": "⌛️ <b>Время вышло!</b>\nПравильный ответ: <b>{answer}</b>", "en": "⌛️ <b>Time's up!</b>\nCorrect answer: <b>{answer}</b>"},
    "game_invalid": {"uz": "⚠️ Bu o'yin allaqachon yakunlangan. Yangisini boshlang!", "ru": "⚠️ Эта игра уже завершена. Начните новую!", "en": "⚠️ This game has already ended. Start a new one!"},
    "game_unavailable": {"uz": "⚠️ Bu o'yin hozircha mavjud emas.", "ru": "⚠️ Эта игра сейчас недоступна.", "en": "⚠️ This game is unavailable right now."},
    "game_text_only": {"uz": "✍️ Javobni matn ko'rinishida yuboring.", "ru": "✍️ Отправьте ответ текстом.", "en": "✍️ Please send your answer as text."},
    "game_coin_limit": {
        "uz": "ℹ️ Bugungi o'yin tangalari limitiga yetdingiz — endi faqat XP beriladi.",
        "ru": "ℹ️ Дневной лимит монет за игры достигнут — теперь начисляется только XP.",
        "en": "ℹ️ You've hit today's game coin limit — only XP is awarded now.",
    },

    # ================================================================ MUKOFOTLAR
    "reward_coins": {"uz": "💰 +{coins} tanga", "ru": "💰 +{coins} монет", "en": "💰 +{coins} coins"},
    "reward_xp": {"uz": "✨ +{xp} XP", "ru": "✨ +{xp} XP", "en": "✨ +{xp} XP"},
    "level_up": {
        "uz": "🆙 <b>Yangi daraja: {level}!</b> Bonus: +{bonus} 💰",
        "ru": "🆙 <b>Новый уровень: {level}!</b> Бонус: +{bonus} 💰",
        "en": "🆙 <b>Level up: {level}!</b> Bonus: +{bonus} 💰",
    },
    "achievement_unlocked": {
        "uz": "🏅 Yangi yutuq: {icon} <b>{name}</b>", "ru": "🏅 Новое достижение: {icon} <b>{name}</b>", "en": "🏅 Achievement unlocked: {icon} <b>{name}</b>",
    },

    # ================================================================ KO'NGILOCHAR
    "fun_menu": {
        "uz": "🌌 <b>ENTERTAINMENT</b>\n━━━━━━━━━━━━━━━\nQiziqarli faktlar, savollar, hazil, ilhom va mini-o'yinlar. Tanlang 👇",
        "ru": "🌌 <b>ENTERTAINMENT</b>\n━━━━━━━━━━━━━━━\nИнтересные факты, вопросы, юмор, вдохновение и мини-игры. Выбирайте 👇",
        "en": "🌌 <b>ENTERTAINMENT</b>\n━━━━━━━━━━━━━━━\nFun facts, questions, jokes, inspiration and mini-games. Pick one 👇",
    },
    "btn_fact": {"uz": "🧠 Qiziqarli fakt", "ru": "🧠 Интересный факт", "en": "🧠 Fun fact"},
    "btn_question": {"uz": "💭 Qiziqarli savol", "ru": "💭 Интересный вопрос", "en": "💭 Interesting question"},
    "btn_joke": {"uz": "😂 Kulgili javob", "ru": "😂 Смешное", "en": "😂 Something funny"},
    "btn_inspire": {"uz": "✨ Kunlik ilhom", "ru": "✨ Вдохновение дня", "en": "✨ Daily inspiration"},
    "btn_personality": {"uz": "🔮 Shaxsiyat testi", "ru": "🔮 Тест личности", "en": "🔮 Personality quiz"},
    "btn_trivia": {"uz": "🎲 Trivia", "ru": "🎲 Тривия", "en": "🎲 Trivia"},
    "btn_rps": {"uz": "✊ Tosh-qaychi-qog'oz", "ru": "✊ Камень-ножницы-бумага", "en": "✊ Rock-paper-scissors"},
    "fact_title": {"uz": "🧠 <b>Qiziqarli fakt</b>", "ru": "🧠 <b>Интересный факт</b>", "en": "🧠 <b>Fun fact</b>"},
    "question_title": {"uz": "💭 <b>O'ylab ko'ring...</b>", "ru": "💭 <b>Задумайтесь...</b>", "en": "💭 <b>Think about it...</b>"},
    "joke_title": {"uz": "😂 <b>Kayfiyat uchun</b>", "ru": "😂 <b>Для настроения</b>", "en": "😂 <b>For your mood</b>"},
    "inspire_daily_title": {"uz": "✨ <b>Bugungi ilhom</b>", "ru": "✨ <b>Вдохновение дня</b>", "en": "✨ <b>Today's inspiration</b>"},
    "inspire_title": {"uz": "✨ <b>Ilhom</b>", "ru": "✨ <b>Вдохновение</b>", "en": "✨ <b>Inspiration</b>"},
    "personality_question": {
        "uz": "🔮 <b>Shaxsiyat testi</b> · {n}/{total}\n\n{question}",
        "ru": "🔮 <b>Тест личности</b> · {n}/{total}\n\n{question}",
        "en": "🔮 <b>Personality quiz</b> · {n}/{total}\n\n{question}",
    },
    "personality_result": {"uz": "🔮 <b>Sizning natijangiz:</b>", "ru": "🔮 <b>Ваш результат:</b>", "en": "🔮 <b>Your result:</b>"},
    "rps_start": {
        "uz": "✊ <b>Tosh-qaychi-qog'oz</b>\nTanlovingizni qiling 👇",
        "ru": "✊ <b>Камень-ножницы-бумага</b>\nСделайте выбор 👇",
        "en": "✊ <b>Rock-paper-scissors</b>\nMake your move 👇",
    },
    "rps_round": {
        "uz": "✊ <b>Tosh-qaychi-qog'oz</b>\n\nSiz: {you}   NEXUS: {bot}\n{result}\n\n📊 Hisob — Siz {score_you} : {score_bot} NEXUS",
        "ru": "✊ <b>Камень-ножницы-бумага</b>\n\nВы: {you}   NEXUS: {bot}\n{result}\n\n📊 Счёт — Вы {score_you} : {score_bot} NEXUS",
        "en": "✊ <b>Rock-paper-scissors</b>\n\nYou: {you}   NEXUS: {bot}\n{result}\n\n📊 Score — You {score_you} : {score_bot} NEXUS",
    },
    "rps_win": {"uz": "🎉 Siz yutdingiz!", "ru": "🎉 Вы победили!", "en": "🎉 You win!"},
    "rps_lose": {"uz": "🤖 NEXUS yutdi!", "ru": "🤖 NEXUS победил!", "en": "🤖 NEXUS wins!"},
    "rps_draw": {"uz": "🤝 Durang!", "ru": "🤝 Ничья!", "en": "🤝 It's a draw!"},

    # ================================================================ PROFIL
    "profile": {
        "uz": "👤 <b>MY PROFILE</b>\n━━━━━━━━━━━━━━━\n{badge} <b>{name}</b> ({username})\n"
              "🆔 NEXUS ID: <code>{uid}</code>\n📅 Ro'yxatdan o'tgan: {reg}\n\n"
              "⭐ Daraja: <b>{level}</b> — {title}\n{bar} {cur}/{need} XP\n✨ Jami XP: <b>{xp}</b>\n"
              "💰 Tangalar: <b>{coins}</b>\n🏆 Reyting: <b>#{rank}</b>\n🏅 Yutuqlar: <b>{ach}/{ach_total}</b>\n"
              "🔥 Kunlik seriya: <b>{streak}</b>\n🌐 Til: {language}",
        "ru": "👤 <b>MY PROFILE</b>\n━━━━━━━━━━━━━━━\n{badge} <b>{name}</b> ({username})\n"
              "🆔 NEXUS ID: <code>{uid}</code>\n📅 Регистрация: {reg}\n\n"
              "⭐ Уровень: <b>{level}</b> — {title}\n{bar} {cur}/{need} XP\n✨ Всего XP: <b>{xp}</b>\n"
              "💰 Монеты: <b>{coins}</b>\n🏆 Рейтинг: <b>#{rank}</b>\n🏅 Достижения: <b>{ach}/{ach_total}</b>\n"
              "🔥 Серия дней: <b>{streak}</b>\n🌐 Язык: {language}",
        "en": "👤 <b>MY PROFILE</b>\n━━━━━━━━━━━━━━━\n{badge} <b>{name}</b> ({username})\n"
              "🆔 NEXUS ID: <code>{uid}</code>\n📅 Joined: {reg}\n\n"
              "⭐ Level: <b>{level}</b> — {title}\n{bar} {cur}/{need} XP\n✨ Total XP: <b>{xp}</b>\n"
              "💰 Coins: <b>{coins}</b>\n🏆 Rank: <b>#{rank}</b>\n🏅 Achievements: <b>{ach}/{ach_total}</b>\n"
              "🔥 Daily streak: <b>{streak}</b>\n🌐 Language: {language}",
    },
    "profile_boost": {"uz": "⚡ XP x2 faol: {until} gacha", "ru": "⚡ XP x2 активен до {until}", "en": "⚡ XP x2 active until {until}"},
    "stats_view": {
        "uz": "📊 <b>Statistika</b>\n━━━━━━━━━━━━━━━\n🕹 O'yinlar: {played}\n🏆 G'alabalar: {won} ({winrate}%)\n"
              "❓ To'g'ri viktorina javoblari: {quiz}\n🤖 AI so'rovlar: {ai}\n🛠 Vositalar: {tools}\n"
              "🔥 Seriya: {streak} (rekord: {best})\n💰 Topilgan: {earned} · Sarflangan: {spent}\n\n"
              "📅 Bugun: {today_games} o'yin · {daily_xp} XP",
        "ru": "📊 <b>Статистика</b>\n━━━━━━━━━━━━━━━\n🕹 Игр: {played}\n🏆 Побед: {won} ({winrate}%)\n"
              "❓ Верных ответов в викторинах: {quiz}\n🤖 AI-запросов: {ai}\n🛠 Инструментов: {tools}\n"
              "🔥 Серия: {streak} (рекорд: {best})\n💰 Заработано: {earned} · Потрачено: {spent}\n\n"
              "📅 Сегодня: {today_games} игр · {daily_xp} XP",
        "en": "📊 <b>Statistics</b>\n━━━━━━━━━━━━━━━\n🕹 Games: {played}\n🏆 Wins: {won} ({winrate}%)\n"
              "❓ Correct quiz answers: {quiz}\n🤖 AI requests: {ai}\n🛠 Tools used: {tools}\n"
              "🔥 Streak: {streak} (best: {best})\n💰 Earned: {earned} · Spent: {spent}\n\n"
              "📅 Today: {today_games} games · {daily_xp} XP",
    },
    "achievements_title": {"uz": "🏅 <b>Yutuqlar</b> — {have}/{total}", "ru": "🏅 <b>Достижения</b> — {have}/{total}", "en": "🏅 <b>Achievements</b> — {have}/{total}"},
    "referral_view": {
        "uz": "🤝 <b>Do'stlarni taklif qiling</b>\n━━━━━━━━━━━━━━━\nSizning havolangiz:\n<code>{link}</code>\n\n"
              "👥 Taklif qilinganlar: <b>{total}</b>\n✅ Faollashganlar: <b>{active}</b>\n\n"
              "🎁 Do'stingiz birinchi o'yinini yakunlaganda siz <b>{reward}</b> 💰, u esa <b>{welcome}</b> 💰 oladi.\n"
              "🛡 Suiiste'mollikka qarshi: faqat yangi foydalanuvchilar, kuniga {limit} tagacha taklif.",
        "ru": "🤝 <b>Приглашайте друзей</b>\n━━━━━━━━━━━━━━━\nВаша ссылка:\n<code>{link}</code>\n\n"
              "👥 Приглашено: <b>{total}</b>\n✅ Активировано: <b>{active}</b>\n\n"
              "🎁 Когда друг завершит первую игру, вы получите <b>{reward}</b> 💰, а он — <b>{welcome}</b> 💰.\n"
              "🛡 Защита от злоупотреблений: только новые пользователи, до {limit} приглашений в день.",
        "en": "🤝 <b>Invite friends</b>\n━━━━━━━━━━━━━━━\nYour link:\n<code>{link}</code>\n\n"
              "👥 Invited: <b>{total}</b>\n✅ Activated: <b>{active}</b>\n\n"
              "🎁 When your friend finishes their first game, you get <b>{reward}</b> 💰 and they get <b>{welcome}</b> 💰.\n"
              "🛡 Anti-abuse: new users only, up to {limit} invites per day.",
    },
    "referral_registered": {
        "uz": "🤝 Siz do'stingiz taklifi orqali keldingiz! Birinchi o'yiningizni yakunlang va bonus oling.",
        "ru": "🤝 Вы пришли по приглашению друга! Завершите первую игру и получите бонус.",
        "en": "🤝 You joined via a friend's invite! Finish your first game to get a bonus.",
    },
    "referral_activated": {
        "uz": "🎉 Taklif qilgan do'stingiz faollashdi! Sizga +{coins} 💰 berildi.",
        "ru": "🎉 Приглашённый друг активировался! Вам начислено +{coins} 💰.",
        "en": "🎉 Your invited friend is now active! You received +{coins} 💰.",
    },
    "referral_welcome_bonus": {"uz": "🤝 Taklif bonusi: +{coins} 💰", "ru": "🤝 Бонус за приглашение: +{coins} 💰", "en": "🤝 Invite bonus: +{coins} 💰"},

    # ================================================================ IQTISOD
    "economy_menu": {
        "uz": "💎 <b>NEXUS ECONOMY</b>\n━━━━━━━━━━━━━━━\n💰 Balans: <b>{balance}</b> tanga\n📈 Jami topilgan: {earned}\n"
              "📉 Jami sarflangan: {spent}\n🎒 Inventarda: {items} ta buyum\n\n<i>NEXUS tangalari virtual va real pul qiymatiga ega emas.</i>",
        "ru": "💎 <b>NEXUS ECONOMY</b>\n━━━━━━━━━━━━━━━\n💰 Баланс: <b>{balance}</b> монет\n📈 Всего заработано: {earned}\n"
              "📉 Всего потрачено: {spent}\n🎒 В инвентаре: {items} предм.\n\n<i>Монеты NEXUS виртуальные и не имеют реальной стоимости.</i>",
        "en": "💎 <b>NEXUS ECONOMY</b>\n━━━━━━━━━━━━━━━\n💰 Balance: <b>{balance}</b> coins\n📈 Total earned: {earned}\n"
              "📉 Total spent: {spent}\n🎒 Inventory: {items} items\n\n<i>NEXUS coins are virtual and have no real-money value.</i>",
    },
    "shop_title": {
        "uz": "🛒 <b>NEXUS do'koni</b>\n💰 Balans: <b>{balance}</b>\n\nMahsulotni tanlang 👇",
        "ru": "🛒 <b>Магазин NEXUS</b>\n💰 Баланс: <b>{balance}</b>\n\nВыберите товар 👇",
        "en": "🛒 <b>NEXUS shop</b>\n💰 Balance: <b>{balance}</b>\n\nPick an item 👇",
    },
    "shop_item": {
        "uz": "{icon} <b>{name}</b>\n\n{desc}\n\n💵 Narxi: <b>{price}</b> 💰\n💰 Balansingiz: {balance}\n\nSotib olasizmi?",
        "ru": "{icon} <b>{name}</b>\n\n{desc}\n\n💵 Цена: <b>{price}</b> 💰\n💰 Ваш баланс: {balance}\n\nКупить?",
        "en": "{icon} <b>{name}</b>\n\n{desc}\n\n💵 Price: <b>{price}</b> 💰\n💰 Your balance: {balance}\n\nBuy it?",
    },
    "shop_bought": {
        "uz": "✅ Xarid muvaffaqiyatli: {icon} <b>{name}</b>\n💰 Qolgan balans: {balance}",
        "ru": "✅ Покупка совершена: {icon} <b>{name}</b>\n💰 Остаток: {balance}",
        "en": "✅ Purchase complete: {icon} <b>{name}</b>\n💰 Balance left: {balance}",
    },
    "shop_no_money": {"uz": "💸 Tangalar yetarli emas. Balans: {balance}", "ru": "💸 Недостаточно монет. Баланс: {balance}", "en": "💸 Not enough coins. Balance: {balance}"},
    "shop_owned": {"uz": "ℹ️ Bu nishon sizda allaqachon bor.", "ru": "ℹ️ Этот значок у вас уже есть.", "en": "ℹ️ You already own this badge."},
    "shop_no_item": {"uz": "⚠️ Mahsulot topilmadi.", "ru": "⚠️ Товар не найден.", "en": "⚠️ Item not found."},
    "boost_active": {"uz": "⚡ XP x2 faol: {until} gacha", "ru": "⚡ XP x2 активен до {until}", "en": "⚡ XP x2 active until {until}"},
    "badge_hint": {"uz": "🎒 Nishonni inventarda taqib oling!", "ru": "🎒 Наденьте значок в инвентаре!", "en": "🎒 Equip the badge in your inventory!"},
    "badge_equipped": {"uz": "✅ Nishon taqildi!", "ru": "✅ Значок надет!", "en": "✅ Badge equipped!"},
    "equipped": {"uz": "✅ taqilgan", "ru": "✅ надет", "en": "✅ equipped"},
    "inventory_title": {"uz": "🎒 <b>Inventar</b>", "ru": "🎒 <b>Инвентарь</b>", "en": "🎒 <b>Inventory</b>"},
    "inventory_empty": {
        "uz": "🎒 Inventaringiz bo'sh. Do'kondan biror narsa xarid qiling!",
        "ru": "🎒 Инвентарь пуст. Купите что-нибудь в магазине!",
        "en": "🎒 Your inventory is empty. Buy something in the shop!",
    },
    "item_badge_star": {"uz": "Yulduz nishoni", "ru": "Значок «Звезда»", "en": "Star badge"},
    "item_badge_star_desc": {"uz": "Profilingiz va reytingda ismingiz yonida 🌟 ko'rinadi.", "ru": "🌟 рядом с вашим именем в профиле и рейтинге.", "en": "Shows 🌟 next to your name in profile and leaderboard."},
    "item_badge_fire": {"uz": "Olov nishoni", "ru": "Значок «Огонь»", "en": "Fire badge"},
    "item_badge_fire_desc": {"uz": "Ismingiz yonida 🔥 — faol o'yinchilar uchun.", "ru": "🔥 рядом с именем — для активных игроков.", "en": "🔥 next to your name — for active players."},
    "item_badge_diamond": {"uz": "Olmos nishoni", "ru": "Значок «Алмаз»", "en": "Diamond badge"},
    "item_badge_diamond_desc": {"uz": "Ismingiz yonida 💎 — boylik va omad belgisi.", "ru": "💎 рядом с именем — символ богатства и удачи.", "en": "💎 next to your name — a sign of wealth and luck."},
    "item_badge_crown": {"uz": "Toj nishoni", "ru": "Значок «Корона»", "en": "Crown badge"},
    "item_badge_crown_desc": {"uz": "Ismingiz yonida 👑 — NEXUS qiroli!", "ru": "👑 рядом с именем — король NEXUS!", "en": "👑 next to your name — the NEXUS royalty!"},
    "item_badge_rocket": {"uz": "Raketa nishoni", "ru": "Значок «Ракета»", "en": "Rocket badge"},
    "item_badge_rocket_desc": {"uz": "Ismingiz yonida 🚀 — eng noyob nishon.", "ru": "🚀 рядом с именем — самый редкий значок.", "en": "🚀 next to your name — the rarest badge."},
    "item_xp_boost": {"uz": "XP x2 kuchaytirgich", "ru": "Усилитель XP x2", "en": "XP x2 booster"},
    "item_xp_boost_desc": {"uz": "{minutes} daqiqa davomida barcha XP ikki baravar ko'payadi. Qayta sotib olinsa, vaqt uzayadi.", "ru": "В течение {minutes} минут весь XP удваивается. Повторная покупка продлевает время.", "en": "All XP is doubled for {minutes} minutes. Buying again extends the time."},
    "item_streak_freeze": {"uz": "Seriya himoyasi", "ru": "Защита серии", "en": "Streak freeze"},
    "item_streak_freeze_desc": {"uz": "Bir kun kunlik mukofotni o'tkazib yuborsangiz, seriyangiz saqlanib qoladi (avtomatik ishlatiladi).", "ru": "Если пропустите один день, серия сохранится (используется автоматически).", "en": "If you miss one day of daily rewards, your streak is kept (used automatically)."},
    "tx_title": {"uz": "📜 <b>Tranzaksiyalar</b> (jami {total})", "ru": "📜 <b>Транзакции</b> (всего {total})", "en": "📜 <b>Transactions</b> ({total} total)"},
    "tx_empty": {"uz": "📜 Hali tranzaksiyalar yo'q.", "ru": "📜 Транзакций пока нет.", "en": "📜 No transactions yet."},
    "tx_daily": {"uz": "Kunlik mukofot", "ru": "Ежедневная награда", "en": "Daily reward"},
    "tx_game": {"uz": "O'yin", "ru": "Игра", "en": "Game"},
    "tx_purchase": {"uz": "Xarid", "ru": "Покупка", "en": "Purchase"},
    "tx_achievement": {"uz": "Yutuq", "ru": "Достижение", "en": "Achievement"},
    "tx_mission": {"uz": "Missiya", "ru": "Миссия", "en": "Mission"},
    "tx_referral": {"uz": "Referal", "ru": "Реферал", "en": "Referral"},
    "tx_referral_welcome": {"uz": "Taklif bonusi", "ru": "Бонус приглашения", "en": "Invite bonus"},
    "tx_level_up": {"uz": "Yangi daraja", "ru": "Новый уровень", "en": "Level up"},
    "tx_community": {"uz": "Jamoaviy sinov", "ru": "Общее испытание", "en": "Community challenge"},
    "tx_admin": {"uz": "Administrator", "ru": "Администратор", "en": "Administrator"},

    # ================================================================ MISSIYALAR
    "missions_title": {"uz": "🎯 <b>Kunlik missiyalar</b>", "ru": "🎯 <b>Ежедневные миссии</b>", "en": "🎯 <b>Daily missions</b>"},
    "missions_reset": {"uz": "🔄 Missiyalar har kuni 00:00 da yangilanadi.", "ru": "🔄 Миссии обновляются каждый день в 00:00.", "en": "🔄 Missions reset every day at 00:00."},
    "mission_daily_bonus": {"uz": "Kunlik bonusni olish", "ru": "Забрать ежедневный бонус", "en": "Claim the daily bonus"},
    "mission_play_games": {"uz": "{target} ta o'yin o'ynash", "ru": "Сыграть {target} игры", "en": "Play {target} games"},
    "mission_win_games": {"uz": "{target} ta o'yinda g'alaba", "ru": "Победить в {target} играх", "en": "Win {target} games"},
    "mission_use_ai": {"uz": "AI ga {target} ta savol berish", "ru": "Задать AI {target} вопроса", "en": "Ask the AI {target} questions"},
    "mission_use_tools": {"uz": "{target} marta vositadan foydalanish", "ru": "Использовать инструмент {target} раз", "en": "Use a tool {target} time(s)"},
    "mission_not_done": {"uz": "⏳ Missiya hali bajarilmagan.", "ru": "⏳ Миссия ещё не выполнена.", "en": "⏳ Mission not completed yet."},
    "mission_claimed": {"uz": "✅ Mukofot allaqachon olingan.", "ru": "✅ Награда уже получена.", "en": "✅ Reward already claimed."},
    "mission_unknown": {"uz": "⚠️ Missiya topilmadi.", "ru": "⚠️ Миссия не найдена.", "en": "⚠️ Mission not found."},

    # ================================================================ JAMOAVIY SINOV
    "community_view": {
        "uz": "🌍 <b>Jamoaviy sinov</b>\n━━━━━━━━━━━━━━━\nBugun barcha foydalanuvchilar birgalikda <b>{goal}</b> ta o'yinda g'alaba qozonishi kerak!\n\n"
              "{bar}\n<b>{progress}</b> / {goal}\n\n🙋 Sizning hissangiz: <b>{mine}</b> g'alaba\n"
              "🎁 Mukofot: {coins} 💰 + {xp} XP (kamida 1 g'alaba bilan qatnashganlarga)",
        "ru": "🌍 <b>Общее испытание</b>\n━━━━━━━━━━━━━━━\nСегодня все пользователи вместе должны одержать <b>{goal}</b> побед!\n\n"
              "{bar}\n<b>{progress}</b> / {goal}\n\n🙋 Ваш вклад: <b>{mine}</b> побед\n"
              "🎁 Награда: {coins} 💰 + {xp} XP (для участников хотя бы с 1 победой)",
        "en": "🌍 <b>Community challenge</b>\n━━━━━━━━━━━━━━━\nToday all users together must win <b>{goal}</b> games!\n\n"
              "{bar}\n<b>{progress}</b> / {goal}\n\n🙋 Your contribution: <b>{mine}</b> wins\n"
              "🎁 Reward: {coins} 💰 + {xp} XP (for everyone with at least 1 win)",
    },
    "community_claimed": {"uz": "✅ Bugungi jamoaviy mukofotni olgansiz.", "ru": "✅ Вы уже получили сегодняшнюю общую награду.", "en": "✅ You've already claimed today's community reward."},
    "community_not_reached": {"uz": "⏳ Jamoaviy maqsadga hali erishilmagan.", "ru": "⏳ Общая цель ещё не достигнута.", "en": "⏳ The community goal hasn't been reached yet."},
    "community_no_contribution": {"uz": "🙋 Mukofot uchun bugun kamida 1 ta o'yinda g'alaba qozoning.", "ru": "🙋 Для награды одержите сегодня хотя бы 1 победу.", "en": "🙋 Win at least 1 game today to get the reward."},
    "community_ok": {"uz": "🎉 Jamoaviy mukofot: +{coins} 💰 +{xp} XP", "ru": "🎉 Общая награда: +{coins} 💰 +{xp} XP", "en": "🎉 Community reward: +{coins} 💰 +{xp} XP"},

    # ================================================================ KUNLIK MUKOFOT
    "daily_view": {
        "uz": "🎁 <b>DAILY REWARDS</b>\n━━━━━━━━━━━━━━━\n🔥 Joriy seriya: <b>{streak}</b> kun (rekord: {best})\n\n{status}\n\n"
              "💡 Har kuni kirsangiz, mukofot o'sib boradi (7-kundan boshlab {max_bonus} 💰).",
        "ru": "🎁 <b>DAILY REWARDS</b>\n━━━━━━━━━━━━━━━\n🔥 Текущая серия: <b>{streak}</b> дн. (рекорд: {best})\n\n{status}\n\n"
              "💡 Заходите каждый день — награда растёт (с 7-го дня {max_bonus} 💰).",
        "en": "🎁 <b>DAILY REWARDS</b>\n━━━━━━━━━━━━━━━\n🔥 Current streak: <b>{streak}</b> days (best: {best})\n\n{status}\n\n"
              "💡 Come back every day — the reward grows ({max_bonus} 💰 from day 7).",
    },
    "daily_available": {"uz": "✅ Bugungi mukofot tayyor: <b>{coins}</b> 💰", "ru": "✅ Награда за сегодня готова: <b>{coins}</b> 💰", "en": "✅ Today's reward is ready: <b>{coins}</b> 💰"},
    "daily_claimed_today": {"uz": "⏳ Bugungi mukofot olingan. Ertaga: <b>{coins}</b> 💰", "ru": "⏳ Сегодняшняя награда получена. Завтра: <b>{coins}</b> 💰", "en": "⏳ Today's reward claimed. Tomorrow: <b>{coins}</b> 💰"},
    "daily_success": {"uz": "🎉 <b>Kunlik mukofot olindi!</b>\n🔥 Seriya: {streak} kun", "ru": "🎉 <b>Ежедневная награда получена!</b>\n🔥 Серия: {streak} дн.", "en": "🎉 <b>Daily reward claimed!</b>\n🔥 Streak: {streak} days"},
    "daily_freeze_used": {"uz": "🧊 Seriya himoyasi ishlatildi — seriyangiz saqlandi!", "ru": "🧊 Использована защита серии — серия сохранена!", "en": "🧊 Streak freeze used — your streak is safe!"},
    "daily_next": {"uz": "📅 Ertangi mukofot: {coins} 💰", "ru": "📅 Завтрашняя награда: {coins} 💰", "en": "📅 Tomorrow's reward: {coins} 💰"},
    "daily_already": {"uz": "⏳ Bugungi mukofotni allaqachon olgansiz.", "ru": "⏳ Вы уже получили сегодняшнюю награду.", "en": "⏳ You've already claimed today's reward."},

    # ================================================================ REYTING
    "lb_tab_xp": {"uz": "⭐ XP", "ru": "⭐ XP", "en": "⭐ XP"},
    "lb_tab_coins": {"uz": "💰 Tangalar", "ru": "💰 Монеты", "en": "💰 Coins"},
    "lb_tab_today": {"uz": "📅 Bugun", "ru": "📅 Сегодня", "en": "📅 Today"},
    "lb_tab_ref": {"uz": "🤝 Referallar", "ru": "🤝 Рефералы", "en": "🤝 Referrals"},
    "lb_title_xp": {"uz": "🏆 <b>LEADERBOARD</b> · XP bo'yicha", "ru": "🏆 <b>LEADERBOARD</b> · по XP", "en": "🏆 <b>LEADERBOARD</b> · by XP"},
    "lb_title_coins": {"uz": "🏆 <b>LEADERBOARD</b> · tangalar bo'yicha", "ru": "🏆 <b>LEADERBOARD</b> · по монетам", "en": "🏆 <b>LEADERBOARD</b> · by coins"},
    "lb_title_today": {"uz": "🏆 <b>Kunlik musobaqa</b> · bugungi XP", "ru": "🏆 <b>Ежедневное соревнование</b> · XP за сегодня", "en": "🏆 <b>Daily competition</b> · today's XP"},
    "lb_title_ref": {"uz": "🏆 <b>Eng faol taklifchilar</b>", "ru": "🏆 <b>Лучшие пригласители</b>", "en": "🏆 <b>Top inviters</b>"},
    "lb_empty": {"uz": "Hozircha bo'sh — birinchi bo'ling! 🚀", "ru": "Пока пусто — будьте первым! 🚀", "en": "Empty for now — be the first! 🚀"},
    "lb_your_rank": {"uz": "📍 Sizning o'rningiz: <b>#{rank}</b> ({xp} XP)", "ru": "📍 Ваше место: <b>#{rank}</b> ({xp} XP)", "en": "📍 Your rank: <b>#{rank}</b> ({xp} XP)"},
    "lb_today_hint": {"uz": "⏱ Kunlik musobaqa har kuni 00:00 da yangilanadi.", "ru": "⏱ Ежедневное соревнование обновляется в 00:00.", "en": "⏱ The daily competition resets at 00:00."},

    # ================================================================ VOSITALAR
    "tools_menu": {
        "uz": "🛠 <b>TOOLS CENTER</b>\n━━━━━━━━━━━━━━━\nKundalik foydali vositalar. Tanlang 👇",
        "ru": "🛠 <b>TOOLS CENTER</b>\n━━━━━━━━━━━━━━━\nПолезные инструменты на каждый день. Выбирайте 👇",
        "en": "🛠 <b>TOOLS CENTER</b>\n━━━━━━━━━━━━━━━\nHandy everyday tools. Pick one 👇",
    },
    "btn_calc": {"uz": "🧮 Kalkulyator", "ru": "🧮 Калькулятор", "en": "🧮 Calculator"},
    "btn_conv": {"uz": "📐 Birlik konvertori", "ru": "📐 Конвертер единиц", "en": "📐 Unit converter"},
    "btn_text": {"uz": "🔠 Matn vositalari", "ru": "🔠 Работа с текстом", "en": "🔠 Text tools"},
    "btn_pass": {"uz": "🔐 Parol generatori", "ru": "🔐 Генератор паролей", "en": "🔐 Password generator"},
    "btn_qr": {"uz": "🔳 QR kod", "ru": "🔳 QR-код", "en": "🔳 QR code"},
    "btn_rand": {"uz": "🎲 Tasodifiy son", "ru": "🎲 Случайное число", "en": "🎲 Random number"},
    "btn_date": {"uz": "📅 Sana va vaqt", "ru": "📅 Дата и время", "en": "📅 Date and time"},
    "tool_text_only": {"uz": "✍️ Iltimos, matn yuboring yoki /cancel bosing.", "ru": "✍️ Отправьте текст или нажмите /cancel.", "en": "✍️ Please send text or press /cancel."},
    "calc_prompt": {
        "uz": "🧮 <b>Kalkulyator</b>\n\nIfodani yuboring, masalan:\n<code>2+2*3</code>, <code>(15-3)/4</code>, <code>2^10</code>, <code>sqrt(144)</code>, "
              "<code>sin(30)</code>, <code>15%4</code>\n\nFunksiyalar: sqrt, abs, round, sin, cos, tan, log, ln, floor, ceil, factorial, pi, e",
        "ru": "🧮 <b>Калькулятор</b>\n\nОтправьте выражение, например:\n<code>2+2*3</code>, <code>(15-3)/4</code>, <code>2^10</code>, <code>sqrt(144)</code>, "
              "<code>sin(30)</code>, <code>15%4</code>\n\nФункции: sqrt, abs, round, sin, cos, tan, log, ln, floor, ceil, factorial, pi, e",
        "en": "🧮 <b>Calculator</b>\n\nSend an expression, e.g.:\n<code>2+2*3</code>, <code>(15-3)/4</code>, <code>2^10</code>, <code>sqrt(144)</code>, "
              "<code>sin(30)</code>, <code>15%4</code>\n\nFunctions: sqrt, abs, round, sin, cos, tan, log, ln, floor, ceil, factorial, pi, e",
    },
    "calc_result": {"uz": "🧮 <code>{expr}</code>\n= <b>{result}</b>", "ru": "🧮 <code>{expr}</code>\n= <b>{result}</b>", "en": "🧮 <code>{expr}</code>\n= <b>{result}</b>"},
    "calc_error_syntax": {"uz": "⚠️ Ifodani tushunmadim. Masalan: <code>(2+3)*4</code>", "ru": "⚠️ Не удалось разобрать выражение. Пример: <code>(2+3)*4</code>", "en": "⚠️ Couldn't parse the expression. Example: <code>(2+3)*4</code>"},
    "calc_error_zero": {"uz": "⚠️ Nolga bo'lish mumkin emas.", "ru": "⚠️ Деление на ноль невозможно.", "en": "⚠️ Division by zero is not allowed."},
    "calc_error_big": {"uz": "⚠️ Natija juda katta.", "ru": "⚠️ Результат слишком большой.", "en": "⚠️ The result is too large."},
    "calc_error_power": {"uz": "⚠️ Daraja ko'rsatkichi juda katta.", "ru": "⚠️ Слишком большая степень.", "en": "⚠️ The exponent is too large."},
    "conv_choose": {"uz": "📐 Kategoriyani tanlang:", "ru": "📐 Выберите категорию:", "en": "📐 Choose a category:"},
    "conv_length": {"uz": "📏 Uzunlik", "ru": "📏 Длина", "en": "📏 Length"},
    "conv_mass": {"uz": "⚖️ Massa", "ru": "⚖️ Масса", "en": "⚖️ Mass"},
    "conv_temperature": {"uz": "🌡 Harorat", "ru": "🌡 Температура", "en": "🌡 Temperature"},
    "conv_speed": {"uz": "🚀 Tezlik", "ru": "🚀 Скорость", "en": "🚀 Speed"},
    "conv_area": {"uz": "🗺 Maydon", "ru": "🗺 Площадь", "en": "🗺 Area"},
    "conv_volume": {"uz": "🧪 Hajm", "ru": "🧪 Объём", "en": "🧪 Volume"},
    "conv_data": {"uz": "💾 Ma'lumot hajmi", "ru": "💾 Объём данных", "en": "💾 Data size"},
    "conv_time": {"uz": "⏱ Vaqt", "ru": "⏱ Время", "en": "⏱ Time"},
    "conv_prompt": {
        "uz": "📐 <b>{category}</b>\n\nFormat: <code>qiymat birlik birlik</code>\nMasalan: <code>{example}</code>\n\nBirliklar: <code>{units}</code>",
        "ru": "📐 <b>{category}</b>\n\nФормат: <code>значение ед ед</code>\nНапример: <code>{example}</code>\n\nЕдиницы: <code>{units}</code>",
        "en": "📐 <b>{category}</b>\n\nFormat: <code>value unit unit</code>\nExample: <code>{example}</code>\n\nUnits: <code>{units}</code>",
    },
    "conv_result": {"uz": "📐 {value} {src} = <b>{result} {dst}</b>", "ru": "📐 {value} {src} = <b>{result} {dst}</b>", "en": "📐 {value} {src} = <b>{result} {dst}</b>"},
    "conv_error": {"uz": "⚠️ Format noto'g'ri. Birliklar: <code>{units}</code>", "ru": "⚠️ Неверный формат. Единицы: <code>{units}</code>", "en": "⚠️ Wrong format. Units: <code>{units}</code>"},
    "text_choose": {"uz": "🔠 Amalni tanlang:", "ru": "🔠 Выберите действие:", "en": "🔠 Choose an action:"},
    "textop_upper": {"uz": "🔠 KATTA HARF", "ru": "🔠 ЗАГЛАВНЫЕ", "en": "🔠 UPPERCASE"},
    "textop_lower": {"uz": "🔡 kichik harf", "ru": "🔡 строчные", "en": "🔡 lowercase"},
    "textop_title": {"uz": "🔤 Bosh Harflar", "ru": "🔤 Каждое Слово", "en": "🔤 Title Case"},
    "textop_reverse": {"uz": "🔁 Teskari", "ru": "🔁 Наоборот", "en": "🔁 Reverse"},
    "textop_count": {"uz": "📊 Hisoblash", "ru": "📊 Подсчёт", "en": "📊 Count"},
    "textop_lat2cyr": {"uz": "🇺🇿 Lotin → Kirill", "ru": "🇺🇿 Латиница → Кириллица", "en": "🇺🇿 Latin → Cyrillic"},
    "textop_cyr2lat": {"uz": "🇺🇿 Kirill → Lotin", "ru": "🇺🇿 Кириллица → Латиница", "en": "🇺🇿 Cyrillic → Latin"},
    "textop_nospace": {"uz": "🧹 Ortiqcha bo'shliqlar", "ru": "🧹 Лишние пробелы", "en": "🧹 Extra spaces"},
    "text_prompt": {"uz": "{op}\n\n✍️ Matnni yuboring:", "ru": "{op}\n\n✍️ Отправьте текст:", "en": "{op}\n\n✍️ Send the text:"},
    "text_too_long": {"uz": "⚠️ Matn bo'sh yoki juda uzun (maksimum {max} belgi).", "ru": "⚠️ Текст пустой или слишком длинный (максимум {max} символов).", "en": "⚠️ Text is empty or too long (max {max} characters)."},
    "text_stats": {
        "uz": "📊 <b>Matn tahlili</b>\n\nBelgilar: {chars}\nBo'shliqsiz: {nospace}\nSo'zlar: {words}\nQatorlar: {lines}\nGaplar: {sentences}",
        "ru": "📊 <b>Анализ текста</b>\n\nСимволов: {chars}\nБез пробелов: {nospace}\nСлов: {words}\nСтрок: {lines}\nПредложений: {sentences}",
        "en": "📊 <b>Text analysis</b>\n\nCharacters: {chars}\nWithout spaces: {nospace}\nWords: {words}\nLines: {lines}\nSentences: {sentences}",
    },
    "text_as_file": {"uz": "📄 Natija uzun bo'lgani uchun fayl ko'rinishida yuborildi.", "ru": "📄 Результат длинный, поэтому отправлен файлом.", "en": "📄 The result is long, so it was sent as a file."},
    "pass_choose": {"uz": "🔐 Parol uzunligini tanlang:", "ru": "🔐 Выберите длину пароля:", "en": "🔐 Choose password length:"},
    "pass_simple": {"uz": "🔤 Belgilarsiz (16)", "ru": "🔤 Без спецсимволов (16)", "en": "🔤 No symbols (16)"},
    "pass_result": {
        "uz": "🔐 <b>Yangi parol</b> ({length} belgi):\n\n<code>{password}</code>\n\n<i>Nusxa olish uchun parolni bosing. Xavfsizlik uchun bu xabarni keyin o'chirib tashlang.</i>",
        "ru": "🔐 <b>Новый пароль</b> ({length} симв.):\n\n<code>{password}</code>\n\n<i>Нажмите на пароль, чтобы скопировать. Для безопасности удалите это сообщение.</i>",
        "en": "🔐 <b>New password</b> ({length} chars):\n\n<code>{password}</code>\n\n<i>Tap the password to copy it. For safety, delete this message afterwards.</i>",
    },
    "qr_prompt": {"uz": "🔳 QR kod uchun matn yoki havola yuboring (maks. {max} belgi):", "ru": "🔳 Отправьте текст или ссылку для QR-кода (макс. {max} символов):", "en": "🔳 Send text or a link for the QR code (max {max} characters):"},
    "qr_done": {"uz": "🔳 QR kodingiz tayyor!", "ru": "🔳 Ваш QR-код готов!", "en": "🔳 Your QR code is ready!"},
    "rand_choose": {"uz": "🎲 Oraliqni tanlang:", "ru": "🎲 Выберите диапазон:", "en": "🎲 Choose a range:"},
    "rand_dice": {"uz": "🎲 Zar", "ru": "🎲 Кубик", "en": "🎲 Dice"},
    "rand_coin": {"uz": "🪙 Tanga", "ru": "🪙 Монетка", "en": "🪙 Coin"},
    "rand_custom": {"uz": "✏️ O'z oralig'im", "ru": "✏️ Свой диапазон", "en": "✏️ Custom range"},
    "rand_custom_prompt": {"uz": "✏️ Oraliqni yozing, masalan: <code>5 50</code> yoki <code>1-1000000</code>", "ru": "✏️ Напишите диапазон, например: <code>5 50</code> или <code>1-1000000</code>", "en": "✏️ Type a range, e.g. <code>5 50</code> or <code>1-1000000</code>"},
    "rand_range_error": {"uz": "⚠️ Format noto'g'ri. Masalan: <code>1 100</code>", "ru": "⚠️ Неверный формат. Пример: <code>1 100</code>", "en": "⚠️ Wrong format. Example: <code>1 100</code>"},
    "rand_result": {"uz": "🎲 {low} – {high} oralig'ida:\n\n<b>{result}</b>", "ru": "🎲 В диапазоне {low} – {high}:\n\n<b>{result}</b>", "en": "🎲 Between {low} and {high}:\n\n<b>{result}</b>"},
    "rand_coin_result": {"uz": "🪙 Natija: <b>{result}</b>", "ru": "🪙 Результат: <b>{result}</b>", "en": "🪙 Result: <b>{result}</b>"},
    "rand_dice_done": {"uz": "🎲 Zar tashlandi!", "ru": "🎲 Кубик брошен!", "en": "🎲 The dice is rolled!"},
    "coin_heads": {"uz": "Gerb", "ru": "Орёл", "en": "Heads"},
    "coin_tails": {"uz": "Raqam", "ru": "Решка", "en": "Tails"},
    "date_choose": {"uz": "📅 Amalni tanlang:", "ru": "📅 Выберите действие:", "en": "📅 Choose an action:"},
    "dateop_now": {"uz": "🕒 Hozirgi vaqt", "ru": "🕒 Текущее время", "en": "🕒 Current time"},
    "dateop_until": {"uz": "⏳ Sanagacha necha kun", "ru": "⏳ Дней до даты", "en": "⏳ Days until date"},
    "dateop_age": {"uz": "🎂 Yosh hisoblash", "ru": "🎂 Расчёт возраста", "en": "🎂 Age calculator"},
    "dateop_weekday": {"uz": "📆 Hafta kuni", "ru": "📆 День недели", "en": "📆 Day of week"},
    "date_now": {
        "uz": "🕒 <b>Hozir</b> ({tz})\n\n📅 Sana: <b>{date}</b>\n⏰ Vaqt: <b>{time}</b>\n📆 {weekday}\n🔢 Yilning {doy}-kuni, {week}-hafta",
        "ru": "🕒 <b>Сейчас</b> ({tz})\n\n📅 Дата: <b>{date}</b>\n⏰ Время: <b>{time}</b>\n📆 {weekday}\n🔢 {doy}-й день года, {week}-я неделя",
        "en": "🕒 <b>Now</b> ({tz})\n\n📅 Date: <b>{date}</b>\n⏰ Time: <b>{time}</b>\n📆 {weekday}\n🔢 Day {doy} of the year, week {week}",
    },
    "date_prompt_until": {"uz": "⏳ Sanani yuboring (KK.OO.YYYY), masalan: <code>31.12.2026</code>", "ru": "⏳ Отправьте дату (ДД.ММ.ГГГГ), например: <code>31.12.2026</code>", "en": "⏳ Send a date (DD.MM.YYYY), e.g. <code>31.12.2026</code>"},
    "date_prompt_age": {"uz": "🎂 Tug'ilgan sanani yuboring (KK.OO.YYYY):", "ru": "🎂 Отправьте дату рождения (ДД.ММ.ГГГГ):", "en": "🎂 Send a birth date (DD.MM.YYYY):"},
    "date_prompt_weekday": {"uz": "📆 Sanani yuboring (KK.OO.YYYY):", "ru": "📆 Отправьте дату (ДД.ММ.ГГГГ):", "en": "📆 Send a date (DD.MM.YYYY):"},
    "date_error": {"uz": "⚠️ Sana noto'g'ri. Format: <code>KK.OO.YYYY</code>", "ru": "⚠️ Неверная дата. Формат: <code>ДД.ММ.ГГГГ</code>", "en": "⚠️ Invalid date. Format: <code>DD.MM.YYYY</code>"},
    "date_until_future": {"uz": "⏳ {date} gacha <b>{days}</b> kun qoldi (~{weeks} hafta).", "ru": "⏳ До {date} осталось <b>{days}</b> дн. (~{weeks} нед.).", "en": "⏳ <b>{days}</b> days left until {date} (~{weeks} weeks)."},
    "date_until_today": {"uz": "🎉 {date} — bu bugun! ({days} kun, {weeks} hafta)", "ru": "🎉 {date} — это сегодня! ({days} дн., {weeks} нед.)", "en": "🎉 {date} is today! ({days} days, {weeks} weeks)"},
    "date_until_past": {"uz": "⌛️ {date} dan beri <b>{days}</b> kun o'tdi (~{weeks} hafta).", "ru": "⌛️ С {date} прошло <b>{days}</b> дн. (~{weeks} нед.).", "en": "⌛️ <b>{days}</b> days have passed since {date} (~{weeks} weeks)."},
    "date_age": {"uz": "🎂 Yoshingiz: <b>{years}</b> yil\n📅 Yashagan kunlaringiz: <b>{days}</b>", "ru": "🎂 Ваш возраст: <b>{years}</b> лет\n📅 Прожито дней: <b>{days}</b>", "en": "🎂 Your age: <b>{years}</b> years\n📅 Days lived: <b>{days}</b>"},
    "date_age_future": {"uz": "⚠️ Tug'ilgan sana kelajakda bo'lishi mumkin emas.", "ru": "⚠️ Дата рождения не может быть в будущем.", "en": "⚠️ A birth date can't be in the future."},
    "date_weekday": {"uz": "📆 {date} — <b>{weekday}</b>", "ru": "📆 {date} — <b>{weekday}</b>", "en": "📆 {date} is a <b>{weekday}</b>"},
    "weekday_0": {"uz": "Dushanba", "ru": "Понедельник", "en": "Monday"},
    "weekday_1": {"uz": "Seshanba", "ru": "Вторник", "en": "Tuesday"},
    "weekday_2": {"uz": "Chorshanba", "ru": "Среда", "en": "Wednesday"},
    "weekday_3": {"uz": "Payshanba", "ru": "Четверг", "en": "Thursday"},
    "weekday_4": {"uz": "Juma", "ru": "Пятница", "en": "Friday"},
    "weekday_5": {"uz": "Shanba", "ru": "Суббота", "en": "Saturday"},
    "weekday_6": {"uz": "Yakshanba", "ru": "Воскресенье", "en": "Sunday"},

    # ================================================================ SOZLAMALAR
    "settings_menu": {
        "uz": "⚙️ <b>SETTINGS</b>\n━━━━━━━━━━━━━━━\n🌐 Joriy til: {language}\n\nSozlamani tanlang 👇",
        "ru": "⚙️ <b>SETTINGS</b>\n━━━━━━━━━━━━━━━\n🌐 Текущий язык: {language}\n\nВыберите настройку 👇",
        "en": "⚙️ <b>SETTINGS</b>\n━━━━━━━━━━━━━━━\n🌐 Current language: {language}\n\nChoose a setting 👇",
    },

    # ================================================================ YUTUQLAR
    "ach_first_game": {"uz": "Birinchi qadam", "ru": "Первый шаг", "en": "First step"},
    "ach_first_game_desc": {"uz": "Birinchi o'yiningizni yakunlang", "ru": "Завершите первую игру", "en": "Finish your first game"},
    "ach_games_25": {"uz": "Geymer", "ru": "Геймер", "en": "Gamer"},
    "ach_games_25_desc": {"uz": "25 ta o'yin o'ynang", "ru": "Сыграйте 25 игр", "en": "Play 25 games"},
    "ach_games_100": {"uz": "O'yin ustasi", "ru": "Мастер игр", "en": "Game master"},
    "ach_games_100_desc": {"uz": "100 ta o'yin o'ynang", "ru": "Сыграйте 100 игр", "en": "Play 100 games"},
    "ach_quiz_master": {"uz": "Bilimdon", "ru": "Эрудит", "en": "Quiz master"},
    "ach_quiz_master_desc": {"uz": "Viktorinalarda 25 ta to'g'ri javob bering", "ru": "Дайте 25 верных ответов в викторинах", "en": "Give 25 correct quiz answers"},
    "ach_ai_explorer": {"uz": "AI kashfiyotchisi", "ru": "Исследователь AI", "en": "AI explorer"},
    "ach_ai_explorer_desc": {"uz": "AI ga 10 ta so'rov yuboring", "ru": "Отправьте AI 10 запросов", "en": "Send 10 requests to the AI"},
    "ach_streak_7": {"uz": "Haftalik olov", "ru": "Огонь недели", "en": "Weekly fire"},
    "ach_streak_7_desc": {"uz": "7 kunlik seriyaga erishing", "ru": "Достигните серии в 7 дней", "en": "Reach a 7-day streak"},
    "ach_streak_30": {"uz": "Temir iroda", "ru": "Железная воля", "en": "Iron will"},
    "ach_streak_30_desc": {"uz": "30 kunlik seriyaga erishing", "ru": "Достигните серии в 30 дней", "en": "Reach a 30-day streak"},
    "ach_level_5": {"uz": "Yulduzcha", "ru": "Звёздочка", "en": "Rising star"},
    "ach_level_5_desc": {"uz": "5-darajaga chiqing", "ru": "Достигните 5 уровня", "en": "Reach level 5"},
    "ach_level_10": {"uz": "Nexus yulduzi", "ru": "Звезда Nexus", "en": "Nexus star"},
    "ach_level_10_desc": {"uz": "10-darajaga chiqing", "ru": "Достигните 10 уровня", "en": "Reach level 10"},
    "ach_rich": {"uz": "Boy o'yinchi", "ru": "Богач", "en": "Tycoon"},
    "ach_rich_desc": {"uz": "Jami 5000 tanga ishlab toping", "ru": "Заработайте всего 5000 монет", "en": "Earn 5,000 coins in total"},
    "ach_referral_3": {"uz": "Jamoa yig'uvchi", "ru": "Собиратель команды", "en": "Team builder"},
    "ach_referral_3_desc": {"uz": "3 ta do'stingizni faollashtiring", "ru": "Активируйте 3 приглашённых друзей", "en": "Get 3 invited friends activated"},
    "ach_tool_master": {"uz": "Vositalar ustasi", "ru": "Мастер инструментов", "en": "Tool master"},
    "ach_tool_master_desc": {"uz": "Vositalardan 25 marta foydalaning", "ru": "Используйте инструменты 25 раз", "en": "Use tools 25 times"},
    "ach_shopper": {"uz": "Xaridor", "ru": "Покупатель", "en": "Shopper"},
    "ach_shopper_desc": {"uz": "Do'kondan birinchi xaridni qiling", "ru": "Сделайте первую покупку в магазине", "en": "Make your first shop purchase"},

    # ================================================================ ADMIN
    "adm_menu": {
        "uz": "🔐 <b>ADMIN PANEL</b>\n━━━━━━━━━━━━━━━\n🛠 Texnik rejim: {maint}\n\nBo'limni tanlang 👇",
        "ru": "🔐 <b>АДМИН-ПАНЕЛЬ</b>\n━━━━━━━━━━━━━━━\n🛠 Режим обслуживания: {maint}\n\nВыберите раздел 👇",
        "en": "🔐 <b>ADMIN PANEL</b>\n━━━━━━━━━━━━━━━\n🛠 Maintenance mode: {maint}\n\nChoose a section 👇",
    },
    "adm_btn_stats": {"uz": "📊 Statistika", "ru": "📊 Статистика", "en": "📊 Statistics"},
    "adm_btn_db": {"uz": "🗄 Baza statistikasi", "ru": "🗄 Статистика БД", "en": "🗄 Database stats"},
    "adm_btn_broadcast": {"uz": "📢 Xabar tarqatish", "ru": "📢 Рассылка", "en": "📢 Broadcast"},
    "adm_btn_users": {"uz": "👥 Foydalanuvchilar", "ru": "👥 Пользователи", "en": "👥 Users"},
    "adm_btn_find": {"uz": "🔎 Foydalanuvchini topish", "ru": "🔎 Найти пользователя", "en": "🔎 Find user"},
    "adm_btn_maint_on": {"uz": "🛠 Texnik rejimni yoqish", "ru": "🛠 Включить обслуживание", "en": "🛠 Enable maintenance"},
    "adm_btn_maint_off": {"uz": "✅ Texnik rejimni o'chirish", "ru": "✅ Выключить обслуживание", "en": "✅ Disable maintenance"},
    "adm_btn_settings": {"uz": "⚙️ Bot sozlamalari", "ru": "⚙️ Настройки бота", "en": "⚙️ Bot settings"},
    "adm_btn_errors": {"uz": "🐞 Xatolar logi", "ru": "🐞 Журнал ошибок", "en": "🐞 Error logs"},
    "adm_btn_logs": {"uz": "📋 Admin amallari", "ru": "📋 Действия админов", "en": "📋 Admin actions"},
    "adm_btn_ban": {"uz": "⛔️ Bloklash", "ru": "⛔️ Заблокировать", "en": "⛔️ Ban"},
    "adm_btn_unban": {"uz": "✅ Blokdan chiqarish", "ru": "✅ Разблокировать", "en": "✅ Unban"},
    "adm_btn_add_coins": {"uz": "➕ Tanga qo'shish", "ru": "➕ Добавить монеты", "en": "➕ Add coins"},
    "adm_btn_sub_coins": {"uz": "➖ Tanga ayirish", "ru": "➖ Списать монеты", "en": "➖ Remove coins"},
    "adm_stats": {
        "uz": "📊 <b>Bot statistikasi</b>\n━━━━━━━━━━━━━━━\n👥 Jami foydalanuvchilar: <b>{total}</b>\n🟢 Bugun faol: <b>{today}</b>\n"
              "📅 7 kunda faol: <b>{week}</b>\n🆕 Bugun yangi: <b>{new}</b>\n⛔️ Bloklangan: {banned} · 💤 Botni bloklagan: {blocked}\n\n"
              "🎮 Bugungi o'yinlar: {games_today} (jami {games_total})\n🤖 Jami AI so'rovlar: {ai}\n"
              "💰 Muomaladagi tangalar: {coins}\n💳 Bugungi tranzaksiyalar: {tx}",
        "ru": "📊 <b>Статистика бота</b>\n━━━━━━━━━━━━━━━\n👥 Всего пользователей: <b>{total}</b>\n🟢 Активны сегодня: <b>{today}</b>\n"
              "📅 Активны за 7 дней: <b>{week}</b>\n🆕 Новых сегодня: <b>{new}</b>\n⛔️ Забанено: {banned} · 💤 Заблокировали бота: {blocked}\n\n"
              "🎮 Игр сегодня: {games_today} (всего {games_total})\n🤖 Всего AI-запросов: {ai}\n"
              "💰 Монет в обороте: {coins}\n💳 Транзакций сегодня: {tx}",
        "en": "📊 <b>Bot statistics</b>\n━━━━━━━━━━━━━━━\n👥 Total users: <b>{total}</b>\n🟢 Active today: <b>{today}</b>\n"
              "📅 Active in 7 days: <b>{week}</b>\n🆕 New today: <b>{new}</b>\n⛔️ Banned: {banned} · 💤 Blocked the bot: {blocked}\n\n"
              "🎮 Games today: {games_today} ({games_total} total)\n🤖 Total AI requests: {ai}\n"
              "💰 Coins in circulation: {coins}\n💳 Transactions today: {tx}",
    },
    "adm_db_title": {"uz": "🗄 <b>Ma'lumotlar bazasi</b> · hajmi: {size}", "ru": "🗄 <b>База данных</b> · размер: {size}", "en": "🗄 <b>Database</b> · size: {size}"},
    "adm_bc_prompt": {
        "uz": "📢 Tarqatiladigan xabarni yuboring (matn, rasm, video — istalgan turdagi).\nBekor qilish: /cancel",
        "ru": "📢 Отправьте сообщение для рассылки (текст, фото, видео — любой тип).\nОтмена: /cancel",
        "en": "📢 Send the message to broadcast (text, photo, video — any type).\nCancel: /cancel",
    },
    "adm_bc_preview": {"uz": "👀 Ko'rinishi:", "ru": "👀 Предпросмотр:", "en": "👀 Preview:"},
    "adm_bc_confirm": {"uz": "📢 Ushbu xabarni barcha foydalanuvchilarga yuboraymi?", "ru": "📢 Отправить это сообщение всем пользователям?", "en": "📢 Send this message to all users?"},
    "adm_bc_started": {
        "uz": "🚀 Tarqatish boshlandi. Tugagach hisobot yuboriladi.",
        "ru": "🚀 Рассылка запущена. По завершении придёт отчёт.",
        "en": "🚀 Broadcast started. You'll get a report when it's done.",
    },
    "adm_bc_done": {
        "uz": "📢 <b>Tarqatish yakunlandi</b>\n\nJami: {total}\n✅ Yuborildi: {sent}\n💤 Botni bloklagan: {blocked}\n❌ Xato: {failed}",
        "ru": "📢 <b>Рассылка завершена</b>\n\nВсего: {total}\n✅ Отправлено: {sent}\n💤 Заблокировали бота: {blocked}\n❌ Ошибки: {failed}",
        "en": "📢 <b>Broadcast finished</b>\n\nTotal: {total}\n✅ Sent: {sent}\n💤 Blocked the bot: {blocked}\n❌ Failed: {failed}",
    },
    "adm_bc_started_inline": {
        "uz": "📢 Tarqatilmoqda... Iltimos, kuting (taxminan 1 daqiqa).",
        "ru": "📢 Идёт рассылка... Пожалуйста, подождите (около минуты).",
        "en": "📢 Broadcasting... Please wait (about a minute).",
    },
    "adm_bc_partial": {
        "uz": "⏸ Vaqt chegarasi sababli tarqatish to'xtatildi. Qolganlarga yuborish uchun «Davom ettirish» ni bosing.",
        "ru": "⏸ Рассылка приостановлена из-за лимита времени. Нажмите «Продолжить», чтобы отправить остальным.",
        "en": "⏸ Broadcast paused due to the time limit. Press \"Continue\" to send to the rest.",
    },
    "adm_btn_bc_continue": {"uz": "▶️ Davom ettirish", "ru": "▶️ Продолжить", "en": "▶️ Continue"},
    "adm_users_title": {"uz": "👥 <b>Foydalanuvchilar</b> (jami {total})", "ru": "👥 <b>Пользователи</b> (всего {total})", "en": "👥 <b>Users</b> ({total} total)"},
    "adm_user_card": {
        "uz": "👤 <b>Foydalanuvchi</b>\n━━━━━━━━━━━━━━━\n🆔 <code>{uid}</code>\nIsm: {name}\nUsername: {username}\nTil: {lang_code}\n"
              "⭐ Daraja: {level} · XP: {xp}\n💰 Tangalar: {coins}\n🎮 O'yinlar: {games} · 🤖 AI: {ai}\n"
              "📅 Ro'yxatdan o'tgan: {reg}\n🕒 Oxirgi faollik: {last}\nHolat: {status}",
        "ru": "👤 <b>Пользователь</b>\n━━━━━━━━━━━━━━━\n🆔 <code>{uid}</code>\nИмя: {name}\nUsername: {username}\nЯзык: {lang_code}\n"
              "⭐ Уровень: {level} · XP: {xp}\n💰 Монеты: {coins}\n🎮 Игр: {games} · 🤖 AI: {ai}\n"
              "📅 Регистрация: {reg}\n🕒 Последняя активность: {last}\nСтатус: {status}",
        "en": "👤 <b>User</b>\n━━━━━━━━━━━━━━━\n🆔 <code>{uid}</code>\nName: {name}\nUsername: {username}\nLanguage: {lang_code}\n"
              "⭐ Level: {level} · XP: {xp}\n💰 Coins: {coins}\n🎮 Games: {games} · 🤖 AI: {ai}\n"
              "📅 Joined: {reg}\n🕒 Last active: {last}\nStatus: {status}",
    },
    "adm_banned": {"uz": "⛔️ bloklangan", "ru": "⛔️ заблокирован", "en": "⛔️ banned"},
    "adm_active": {"uz": "🟢 faol", "ru": "🟢 активен", "en": "🟢 active"},
    "adm_user_not_found": {"uz": "⚠️ Foydalanuvchi topilmadi.", "ru": "⚠️ Пользователь не найден.", "en": "⚠️ User not found."},
    "adm_find_prompt": {"uz": "🔎 Foydalanuvchi ID raqamini yoki @username ni yuboring:", "ru": "🔎 Отправьте ID пользователя или @username:", "en": "🔎 Send the user ID or @username:"},
    "adm_cant_ban_admin": {"uz": "⚠️ Adminni bloklab bo'lmaydi.", "ru": "⚠️ Нельзя заблокировать администратора.", "en": "⚠️ You can't ban an administrator."},
    "adm_coins_prompt": {"uz": "💰 Tangalar miqdorini yuboring (musbat butun son):", "ru": "💰 Отправьте количество монет (целое положительное число):", "en": "💰 Send the coin amount (positive whole number):"},
    "adm_bad_number": {"uz": "⚠️ Noto'g'ri son. Qayta kiriting yoki /cancel.", "ru": "⚠️ Неверное число. Введите снова или /cancel.", "en": "⚠️ Invalid number. Try again or /cancel."},
    "adm_not_enough": {"uz": "⚠️ Foydalanuvchida yetarli tanga yo'q.", "ru": "⚠️ У пользователя недостаточно монет.", "en": "⚠️ The user doesn't have enough coins."},
    "adm_coins_done": {"uz": "✅ Bajarildi. Yangi balans: {balance}", "ru": "✅ Готово. Новый баланс: {balance}", "en": "✅ Done. New balance: {balance}"},
    "adm_maint_on": {"uz": "🛠 Texnik rejim yoqildi. Faqat adminlar botdan foydalana oladi.", "ru": "🛠 Режим обслуживания включён. Бот доступен только админам.", "en": "🛠 Maintenance enabled. Only admins can use the bot."},
    "adm_maint_off": {"uz": "✅ Texnik rejim o'chirildi.", "ru": "✅ Режим обслуживания выключен.", "en": "✅ Maintenance disabled."},
    "adm_settings_title": {"uz": "⚙️ <b>Bot sozlamalari</b>", "ru": "⚙️ <b>Настройки бота</b>", "en": "⚙️ <b>Bot settings</b>"},
    "adm_setting_prompt": {"uz": "✏️ <b>{name}</b> uchun yangi qiymat yuboring ({low} – {high}):", "ru": "✏️ Отправьте новое значение для <b>{name}</b> ({low} – {high}):", "en": "✏️ Send a new value for <b>{name}</b> ({low} – {high}):"},
    "adm_setting_saved": {"uz": "✅ Saqlandi: {name} = <b>{value}</b>", "ru": "✅ Сохранено: {name} = <b>{value}</b>", "en": "✅ Saved: {name} = <b>{value}</b>"},
    "adm_errors_title": {"uz": "🐞 <b>Xatolar logi</b> (jami {total})", "ru": "🐞 <b>Журнал ошибок</b> (всего {total})", "en": "🐞 <b>Error logs</b> ({total} total)"},
    "adm_no_errors": {"uz": "✅ Xatolar yo'q.", "ru": "✅ Ошибок нет.", "en": "✅ No errors."},
    "adm_logs_title": {"uz": "📋 <b>Admin amallari</b> (jami {total})", "ru": "📋 <b>Действия админов</b> (всего {total})", "en": "📋 <b>Admin actions</b> ({total} total)"},
    "adm_no_logs": {"uz": "Hozircha amallar yo'q.", "ru": "Пока действий нет.", "en": "No actions yet."},
    "set_daily_reward_base": {"uz": "Kunlik mukofot (asosiy)", "ru": "Ежедневная награда (база)", "en": "Daily reward (base)"},
    "set_daily_reward_step": {"uz": "Kunlik mukofot qadami", "ru": "Шаг ежедневной награды", "en": "Daily reward step"},
    "set_ai_daily_limit": {"uz": "AI kunlik limiti", "ru": "Дневной лимит AI", "en": "AI daily limit"},
    "set_game_daily_coin_limit": {"uz": "Tanga beruvchi o'yinlar/kun", "ru": "Игр с монетами в день", "en": "Coin-paying games per day"},
    "set_referral_reward_coins": {"uz": "Referal mukofoti", "ru": "Награда за реферала", "en": "Referral reward"},
    "set_community_goal": {"uz": "Jamoaviy maqsad", "ru": "Общая цель", "en": "Community goal"},
}
