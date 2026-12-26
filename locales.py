TEXTS: dict[str, dict[str, str]] = {
    "uz": {
        "choose_lang": "🌐 Tilni tanlang / Выберите язык / Choose language:",
        "lang_saved": "✅ Til saqlandi: <b>O‘zbekcha</b>",
        "welcome": (
            "👋 Assalomu alaykum, <b>{name}</b>!\n\n"
            "Bu bot yordamida o‘z guruhingiz uchun <b>rasmiy taklif havolalari (invite links)</b>, "
            "<b>kampaniyalar</b>, <b>referal bonusi</b> va <b>statistikani</b> qulay boshqarishingiz mumkin.\n\n"
            "💎 <b>Status:</b> {status}\n"
            "🎟 <b>Tokenlar:</b> {tokens} ta\n"
            "💰 <b>Referal balansi:</b> {cash:,} so‘m"
        ),
        "status_free": "Oddiy (Bepul)",
        "status_premium": "⭐️ Premium ({until} gacha)",
        "btn_groups": "👥 Mening guruhlarim",
        "btn_campaign": "🔗 Yangi kampaniya",
        "btn_balance": "💳 Balans",
        "btn_premium": "💎 Premium olish",
        "btn_referral": "🎁 Do‘stlarni taklif qilish",
        "btn_support": "📞 Admin bilan aloqa",
        "btn_lang": "🌐 Til",
        "btn_promo": "🎟 Promokod",
        "ask_promo": "🎟 Promokodni kiriting (masalan: <code>YANGIYIL</code>):\nBekor qilish: /cancel",
        "promo_ok": "🎉 Promokod faollashtirildi! Hisobingizga <b>+{tokens} token</b> qo‘shildi.",
        "promo_bad": "❌ Bunday promokod topilmadi, muddati tugagan yoki siz allaqachon ishlatgansiz.",
        "banned_msg": "⛔️ Sizning hisobingiz admin tomonidan bloklangan.",
        "maint_msg": "🔧 Botda vaqtincha texnik ishlar olib borilmoqda. Tez orada qaytamiz!",
        "btn_admin": "🛠 Admin panel",
        "btn_back": "⬅️ Orqaga",
        "btn_check_sub": "✅ Obunani tekshirish",
        "must_sub": (
            "📢 Botdan to‘liq foydalanish va referal bonus olish uchun quyidagi kanallarga obuna bo‘ling:"
        ),
        "sub_ok": "✅ Rahmat! Obunangiz tasdiqlandi.",
        "sub_fail": "❌ Hali barcha kanallarga obuna bo‘lmagansiz. Obuna bo‘lib qayta tekshiring.",
        "balance_text": (
            "💳 <b>Sizning balansingiz</b>\n\n"
            "💎 Status: {status}\n"
            "🎟 Tokenlar: <b>{tokens} ta</b> (1 token = 1 so‘m ekvivalenti: {token_price:,} so‘m)\n"
            "💰 Referal keshbek balansi: <b>{cash:,} so‘m</b>\n"
            "👥 Taklif qilingan do‘stlar: <b>{refs} ta</b>\n"
            "🔗 Ulangan guruhlar: <b>{groups}/{group_limit} ta</b>"
        ),
        "premium_info": (
            "💎 <b>Premium obuna imkoniyatlari</b>\n\n"
            "{perks}\n\n"
            "💵 Narxi: <b>{price:,} so‘m</b>\n"
            "⏳ Muddati: <b>{days} kun</b>\n"
            "🎟 Token narxi (alohida xarid): <b>1 token = {token_price:,} so‘m</b>\n\n"
            "💳 <b>To‘lov kartasi:</b>\n"
            "<code>{card}</code>\n"
            "👤 Egasi: <b>{holder}</b>\n\n"
            "To‘lov qilgach, pastdagi tugma orqali <b>chek rasmi yoki PDF</b> yuboring."
        ),
        "btn_send_receipt": "🧾 Chek yuborish (Premium)",
        "btn_send_token_receipt": "🎟 Token uchun chek yuborish",
        "ask_receipt": (
            "🧾 Iltimos, to‘lov chekini (<b>rasm</b> yoki <b>PDF/fayl</b>) yuboring.\n"
            "Xohlasangiz izoh ham yozishingiz mumkin.\n\n"
            "Bekor qilish: /cancel"
        ),
        "receipt_sent": (
            "✅ Chekingiz (#{pid}) adminga yuborildi!\n"
            "🕒 Vaqt: <b>{ts}</b>\n"
            "Admin tekshirishi bilan sizga xabar beriladi."
        ),
        "referral_text": (
            "🎁 <b>Do‘stlarni taklif qilish dasturi</b>\n\n"
            "Sizning shaxsiy havolangiz:\n"
            "<code>{link}</code>\n\n"
            "🎉 <b>Bonuslar:</b>\n"
            "• Har bir tasdiqlangan do‘st uchun: <b>+{bonus} token</b>\n"
            "• Do‘stingiz to‘lov qilsa: <b>+{pct}% keshbek</b> hisobingizga!\n\n"
            "👥 Jami taklif qilganlar: <b>{refs} ta</b>\n"
            "💰 Referal balansingiz: <b>{cash:,} so‘m</b>\n\n"
            "<i>Eslatma: Do‘stingiz majburiy kanallarga obuna bo‘lgach bonus yoziladi.</i>"
        ),
        "support_text": (
            "📞 <b>Admin bilan bog‘lanish</b>\n\n"
            "✈️ Telegram: {tg}\n"
            "📸 Instagram: {ig}\n\n"
            "To‘lov yoki savollar bo‘yicha bemalol murojaat qilishingiz mumkin."
        ),
        "groups_empty": (
            "👥 Hozircha ulangan guruhingiz yo‘q.\n\n"
            "Botni shaxsiy guruhingizga <b>admin</b> qilib qo‘shing (invite link yaratish huquqi bilan), "
            "so‘ng guruh <code>@username</code> yoki ID raqamini yuboring."
        ),
        "groups_list": "👥 <b>Ulangan guruhlaringiz ({count}/{limit}):</b>\n\n{items}",
        "btn_add_group": "➕ Guruh qo‘shish",
        "ask_group": (
            "Guruhingiz <code>@username</code> yoki ID raqamini yuboring.\n"
            "⚠️ Bot o‘sha guruhda <b>admin</b> bo‘lishi kerak!\n\n"
            "Bekor qilish: /cancel"
        ),
        "group_limit_reached": (
            "🚫 Guruhlar limitiga yetdingiz ({limit} ta).\n"
            "💎 Premium obuna bilan {prem_limit} tagacha guruh ulashingiz mumkin!"
        ),
        "group_added": "✅ Guruh ulandi: <b>{title}</b>",
        "group_err": "❌ Guruhni ulab bo‘lmadi. Bot guruhda admin ekanini va username/ID to‘g‘riligini tekshiring.",
        "ask_camp_name": (
            "🔗 <b>Yangi kampaniya</b>\n\n"
            "Avval kampaniya nomini kiriting (masalan: <i>Reklama-1</i>).\n"
            "Bekor qilish: /cancel"
        ),
        "ask_camp_sources": (
            "📌 Ixtiyoriy: bu havola qaysi manba/guruhlarda ulashilishini vergul bilan yozing "
            "(maksimal 10 ta, masalan: <code>@group1, @group2</code>).\n"
            "O‘tkazib yuborish uchun <code>-</code> yuboring."
        ),
        "camp_created": (
            "✅ <b>Kampaniya yaratildi!</b>\n\n"
            "🏷 Nomi: <b>{name}</b>\n"
            "👥 Guruh: <b>{title}</b>\n"
            "🔗 Rasmiy taklif havolasi:\n<code>{link}</code>\n\n"
            "📌 Manbalar: {sources}\n"
            "ℹ️ Ushbu havola orqali qo‘shilgan barcha foydalanuvchilar avtomatik hisoblab boriladi."
        ),
        "no_groups_for_camp": "Avval <b>👥 Mening guruhlarim</b> bo‘limidan kamida 1 ta guruh ulang.",
        "followup_prompt": (
            "📩 <b>Admin izohi (Chek #{pid}):</b>\n"
            "{note}\n\n"
            "📎 Agar admin qo‘shimcha kvitansiya yoki hujjat so‘ragan bo‘lsa, pastdagi tugmani bosib yuboring."
        ),
        "btn_send_followup": "📎 Qo‘shimcha fayl/chek yuborish",
        "cancelled": "❌ Bekor qilindi.",
        "payment_approved": (
            "🎉 Tabriklaymiz! Chekingiz (#{pid}) <b>tasdiqlandi</b>!\n"
            "{detail}"
        ),
        "payment_rejected": (
            "❌ Afsus, chekingiz (#{pid}) <b>rad etildi</b>.\n"
            "{note}"
        ),
    },
    "ru": {
        "choose_lang": "🌐 Выберите язык:",
        "lang_saved": "✅ Язык сохранён: <b>Русский</b>",
        "welcome": (
            "👋 Здравствуйте, <b>{name}</b>!\n\n"
            "Этот бот помогает управлять <b>официальными пригласительными ссылками</b>, "
            "<b>кампаниями</b>, <b>реферальной программой</b> и <b>статистикой</b> ваших групп.\n\n"
            "💎 <b>Статус:</b> {status}\n"
            "🎟 <b>Токены:</b> {tokens} шт.\n"
            "💰 <b>Реферальный баланс:</b> {cash:,} сум"
        ),
        "status_free": "Обычный (Бесплатный)",
        "status_premium": "⭐️ Premium (до {until})",
        "btn_groups": "👥 Мои группы",
        "btn_campaign": "🔗 Новая кампания",
        "btn_balance": "💳 Баланс",
        "btn_premium": "💎 Купить Premium",
        "btn_referral": "🎁 Пригласить друзей",
        "btn_support": "📞 Связь с админом",
        "btn_lang": "🌐 Язык",
        "btn_promo": "🎟 Промокод",
        "ask_promo": "🎟 Введите промокод (например: <code>NEWYEAR</code>):\nОтмена: /cancel",
        "promo_ok": "🎉 Промокод активирован! Начислено <b>+{tokens} токенов</b>.",
        "promo_bad": "❌ Промокод не найден, исчерпан или уже использован.",
        "banned_msg": "⛔️ Ваш аккаунт заблокирован администратором.",
        "maint_msg": "🔧 В боте ведутся технические работы. Скоро вернёмся!",
        "btn_admin": "🛠 Админ-панель",
        "btn_back": "⬅️ Назад",
        "btn_check_sub": "✅ Проверить подписку",
        "must_sub": "📢 Для продолжения подпишитесь на обязательные каналы:",
        "sub_ok": "✅ Спасибо! Подписка подтверждена.",
        "sub_fail": "❌ Вы ещё не подписались на все каналы.",
        "balance_text": (
            "💳 <b>Ваш баланс</b>\n\n"
            "💎 Статус: {status}\n"
            "🎟 Токены: <b>{tokens} шт.</b> (1 токен = {token_price:,} сум)\n"
            "💰 Реферальный кешбэк: <b>{cash:,} сум</b>\n"
            "👥 Приглашено друзей: <b>{refs}</b>\n"
            "🔗 Подключённые группы: <b>{groups}/{group_limit}</b>"
        ),
        "premium_info": (
            "💎 <b>Преимущества Premium</b>\n\n"
            "{perks}\n\n"
            "💵 Цена: <b>{price:,} сум</b>\n"
            "⏳ Срок: <b>{days} дн.</b>\n"
            "🎟 Цена токена: <b>1 токен = {token_price:,} сум</b>\n\n"
            "💳 <b>Карта для оплаты:</b>\n"
            "<code>{card}</code>\n"
            "👤 Владелец: <b>{holder}</b>\n\n"
            "После оплаты отправьте <b>чек (фото или PDF)</b>."
        ),
        "btn_send_receipt": "🧾 Отправить чек (Premium)",
        "btn_send_token_receipt": "🎟 Оплатить токены",
        "ask_receipt": "🧾 Отправьте чек оплаты (<b>фото</b> или <b>файл/PDF</b>).\nОтмена: /cancel",
        "receipt_sent": "✅ Ваш чек (#{pid}) отправлен админу!\n🕒 Время: <b>{ts}</b>",
        "referral_text": (
            "🎁 <b>Реферальная программа</b>\n\n"
            "Ваша ссылка:\n<code>{link}</code>\n\n"
            "🎉 <b>Бонусы:</b>\n"
            "• За каждого подтверждённого друга: <b>+{bonus} токенов</b>\n"
            "• От оплат друзей: <b>+{pct}% кешбэк</b>!\n\n"
            "👥 Приглашено: <b>{refs}</b>\n"
            "💰 Реферальный баланс: <b>{cash:,} сум</b>"
        ),
        "support_text": (
            "📞 <b>Контакты администратора</b>\n\n"
            "✈️ Telegram: {tg}\n"
            "📸 Instagram: {ig}"
        ),
        "groups_empty": "👥 У вас пока нет подключённых групп. Добавьте бота админом и отправьте @username или ID.",
        "groups_list": "👥 <b>Ваши группы ({count}/{limit}):</b>\n\n{items}",
        "btn_add_group": "➕ Добавить группу",
        "ask_group": "Отправьте <code>@username</code> или ID группы.\n⚠️ Бот должен быть <b>админом</b>!\nОтмена: /cancel",
        "group_limit_reached": "🚫 Достигнут лимит групп ({limit}). С Premium доступно до {prem_limit}!",
        "group_added": "✅ Группа подключена: <b>{title}</b>",
        "group_err": "❌ Не удалось подключить группу. Проверьте права админа.",
        "ask_camp_name": "🔗 Введите название кампании.\nОтмена: /cancel",
        "ask_camp_sources": "📌 Укажите до 10 источников через запятую или отправьте <code>-</code>.",
        "camp_created": (
            "✅ <b>Кампания создана!</b>\n\n"
            "🏷 Название: <b>{name}</b>\n"
            "👥 Группа: <b>{title}</b>\n"
            "🔗 Ссылка:\n<code>{link}</code>\n\n"
            "📌 Источники: {sources}"
        ),
        "no_groups_for_camp": "Сначала подключите группу в разделе <b>👥 Мои группы</b>.",
        "followup_prompt": "📩 <b>Комментарий админа (Чек #{pid}):</b>\n{note}",
        "btn_send_followup": "📎 Отправить доп. файл/чек",
        "cancelled": "❌ Отменено.",
        "payment_approved": "🎉 Чек (#{pid}) <b>подтверждён</b>!\n{detail}",
        "payment_rejected": "❌ Чек (#{pid}) <b>отклонён</b>.\n{note}",
    },
    "en": {
        "choose_lang": "🌐 Choose your language:",
        "lang_saved": "✅ Language saved: <b>English</b>",
        "welcome": (
            "👋 Welcome, <b>{name}</b>!\n\n"
            "Manage <b>official Telegram invite links</b>, <b>campaigns</b>, "
            "<b>referral rewards</b>, and <b>analytics</b> for your groups.\n\n"
            "💎 <b>Status:</b> {status}\n"
            "🎟 <b>Tokens:</b> {tokens}\n"
            "💰 <b>Referral Balance:</b> {cash:,} UZS"
        ),
        "status_free": "Free Plan",
        "status_premium": "⭐️ Premium (until {until})",
        "btn_groups": "👥 My Groups",
        "btn_campaign": "🔗 New Campaign",
        "btn_balance": "💳 Balance",
        "btn_premium": "💎 Get Premium",
        "btn_referral": "🎁 Invite Friends",
        "btn_support": "📞 Contact Admin",
        "btn_lang": "🌐 Language",
        "btn_promo": "🎟 Promo Code",
        "ask_promo": "🎟 Enter a promo code (e.g., <code>NEWYEAR</code>):\nCancel: /cancel",
        "promo_ok": "🎉 Promo code activated! You received <b>+{tokens} tokens</b>.",
        "promo_bad": "❌ Promo code not found, expired, or already used.",
        "banned_msg": "⛔️ Your account has been banned by an admin.",
        "maint_msg": "🔧 Bot is under temporary maintenance. We will be back soon!",
        "btn_admin": "🛠 Admin Panel",
        "btn_back": "⬅️ Back",
        "btn_check_sub": "✅ Check Subscription",
        "must_sub": "📢 Please subscribe to the required channels to continue:",
        "sub_ok": "✅ Thank you! Subscription verified.",
        "sub_fail": "❌ You have not joined all required channels yet.",
        "balance_text": (
            "💳 <b>Your Balance</b>\n\n"
            "💎 Status: {status}\n"
            "🎟 Tokens: <b>{tokens}</b> (1 token = {token_price:,} UZS)\n"
            "💰 Referral cashback: <b>{cash:,} UZS</b>\n"
            "👥 Invited friends: <b>{refs}</b>\n"
            "🔗 Connected groups: <b>{groups}/{group_limit}</b>"
        ),
        "premium_info": (
            "💎 <b>Premium Plan Benefits</b>\n\n"
            "{perks}\n\n"
            "💵 Price: <b>{price:,} UZS</b>\n"
            "⏳ Duration: <b>{days} days</b>\n"
            "🎟 Token price: <b>1 token = {token_price:,} UZS</b>\n\n"
            "💳 <b>Payment Card:</b>\n"
            "<code>{card}</code>\n"
            "👤 Holder: <b>{holder}</b>\n\n"
            "After payment, send your <b>receipt screenshot or PDF</b> below."
        ),
        "btn_send_receipt": "🧾 Upload Receipt (Premium)",
        "btn_send_token_receipt": "🎟 Upload Receipt (Tokens)",
        "ask_receipt": "🧾 Send your payment receipt (<b>photo</b> or <b>PDF/document</b>).\nCancel: /cancel",
        "receipt_sent": "✅ Your receipt (#{pid}) was sent to the admin!\n🕒 Time: <b>{ts}</b>",
        "referral_text": (
            "🎁 <b>Referral Program</b>\n\n"
            "Your link:\n<code>{link}</code>\n\n"
            "🎉 <b>Rewards:</b>\n"
            "• Per verified friend: <b>+{bonus} tokens</b>\n"
            "• Friend's payment commission: <b>+{pct}%</b>!\n\n"
            "👥 Total invited: <b>{refs}</b>\n"
            "💰 Referral balance: <b>{cash:,} UZS</b>"
        ),
        "support_text": (
            "📞 <b>Admin Contacts</b>\n\n"
            "✈️ Telegram: {tg}\n"
            "📸 Instagram: {ig}"
        ),
        "groups_empty": "👥 No connected groups yet. Add the bot as an admin, then send your @username or chat ID.",
        "groups_list": "👥 <b>Your Groups ({count}/{limit}):</b>\n\n{items}",
        "btn_add_group": "➕ Add Group",
        "ask_group": "Send group <code>@username</code> or ID.\n⚠️ The bot must be an <b>admin</b>!\nCancel: /cancel",
        "group_limit_reached": "🚫 Group limit reached ({limit}). Upgrade to Premium for up to {prem_limit}!",
        "group_added": "✅ Group connected: <b>{title}</b>",
        "group_err": "❌ Could not connect group. Make sure the bot is admin.",
        "ask_camp_name": "🔗 Enter a campaign name.\nCancel: /cancel",
        "ask_camp_sources": "📌 Optional: list up to 10 source labels separated by commas, or send <code>-</code>.",
        "camp_created": (
            "✅ <b>Campaign Created!</b>\n\n"
            "🏷 Name: <b>{name}</b>\n"
            "👥 Group: <b>{title}</b>\n"
            "🔗 Official invite link:\n<code>{link}</code>\n\n"
            "📌 Sources: {sources}"
        ),
        "no_groups_for_camp": "Please connect a group first in <b>👥 My Groups</b>.",
        "followup_prompt": "📩 <b>Admin Comment (Receipt #{pid}):</b>\n{note}",
        "btn_send_followup": "📎 Upload Additional File",
        "cancelled": "❌ Cancelled.",
        "payment_approved": "🎉 Your receipt (#{pid}) was <b>approved</b>!\n{detail}",
        "payment_rejected": "❌ Your receipt (#{pid}) was <b>rejected</b>.\n{note}",
    },
}


def t(lang: str, key: str, **kwargs) -> str:
    bucket = TEXTS.get(lang, TEXTS["uz"])
    text = bucket.get(key, TEXTS["uz"].get(key, key))
    return text.format(**kwargs) if kwargs else text
