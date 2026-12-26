# Telegram SaaS Bot (Render.com Free Tier + Telegram `baza` kanali)

Bu loyiha **rasmiy Telegram Bot API (`aiogram 3`)** asosida yozilgan bo‘lib, quyidagi imkoniyatlarni o‘z ichiga oladi:

- 🌐 **3 til:** O‘zbekcha (standart), Ruscha, Inglizcha
- 🔗 **Rasmiy taklif havolalari (Invite Links) va kampaniyalar:** har bir manba/kampaniya uchun alohida havola yaratish va qo‘shilganlarni avtomatik hisoblash
- 🎟 **Token va Premium tizimi:** barcha narxlar, kunlar va limitlarni admin paneldan o‘zgartirish
- 🎁 **Referal dasturi:** majburiy kanallar tekshiruvi + `+10 token` bonus + do‘st to‘lovidan `10%` keshbek
- 🧾 **Chek tekshirish tizimi:** foydalanuvchi rasm/PDF chek yuboradi → adminga vaqti bilan boradi → `✅ Qabul qilindi`, `❌ Rad etildi`, `💬 Izoh yozish` (foydalanuvchidan qo‘shimcha kvitansiya so‘rash tugmasi bilan), `💰 Token/Hisob yozish`
- 🛠 **Admin panel:** karta/kontaktlar, Premium narxi/muddati, token va referal sozlamalari, majburiy kanallar, foydalanuvchiga qo‘lda Premium/token/balans berish
- 📣 **Reklama tarqatish (Broadcast):** Hammaga, faqat Premium, faqat Oddiy yoki alohida til (`UZ` / `RU` / `EN`) bo‘yicha
- 💾 **Tekin baza:** `bot_data.json` fayli avtomatik maxfiy Telegram kanalingizda (`STORAGE_CHAT_ID`) saqlanadi va pin qilinadi

## ⚠️ Xavfsizlik eslatmasi
Bot foydalanuvchilarning shaxsiy Telegram akkauntiga kirmaydi (OTP/2FA/`StringSession` yig‘maydi) va boshqa guruhlardan odamlarni majburiy qo‘shmaydi (spam/anti-ban chetlab o‘tish yo‘q). Bu Telegram qoidalariga to‘liq mos va xavfsiz arxitekturadir.

## 🚀 Render.com da bepul ishga tushirish

1. Telegramda `@BotFather` orqali yangi bot yarating va `BOT_TOKEN` oling.
2. Maxfiy Telegram kanal yarating (masalan: `baza`), botni **admin** qiling va kanal ID raqamini (`-100...`) oling.
3. Loyihani GitHub repository ga yuklang.
4. Render.com → **New +** → **Web Service** → repository ni tanlang.
5. **Build Command:** `pip install -r requirements.txt`
6. **Start Command:** `python main.py`
7. **Environment Variables:**
   - `BOT_TOKEN` = bot tokeningiz
   - `ADMIN_IDS` = Telegram ID raqamingiz (bir nechta bo‘lsa vergul bilan)
   - `STORAGE_CHAT_ID` = `-100...` (maxfiy kanal ID)
8. **UptimeRobot** yoki **cron-job.org** orqali Render URL manzilingizga har 5 daqiqada ping qo‘ying (24/7 uyg‘oq turishi uchun).
