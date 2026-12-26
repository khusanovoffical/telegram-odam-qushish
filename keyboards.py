from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from locales import t


def lang_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="🇺🇿 O‘zbekcha", callback_data="lang:uz"),
        InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang:ru"),
        InlineKeyboardButton(text="🇬🇧 English", callback_data="lang:en"),
    )
    return kb.as_markup()


def main_menu_keyboard(lang: str, is_admin: bool = False) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text=t(lang, "btn_groups"), callback_data="menu:groups"),
        InlineKeyboardButton(text=t(lang, "btn_campaign"), callback_data="menu:campaign"),
    )
    kb.row(
        InlineKeyboardButton(text=t(lang, "btn_balance"), callback_data="menu:balance"),
        InlineKeyboardButton(text=t(lang, "btn_premium"), callback_data="menu:premium"),
    )
    kb.row(
        InlineKeyboardButton(text=t(lang, "btn_referral"), callback_data="menu:referral"),
        InlineKeyboardButton(text=t(lang, "btn_promo"), callback_data="menu:promo"),
    )
    kb.row(
        InlineKeyboardButton(text=t(lang, "btn_support"), callback_data="menu:support"),
        InlineKeyboardButton(text=t(lang, "btn_lang"), callback_data="menu:lang"),
    )
    if is_admin:
        kb.row(InlineKeyboardButton(text=t(lang, "btn_admin"), callback_data="admin:home"))
    return kb.as_markup()


def back_home_keyboard(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="menu:home"))
    return kb.as_markup()


def required_channels_keyboard(lang: str, channels: list[dict]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for ch in channels:
        url = ch.get("url")
        if not url and str(ch.get("chat_id", "")).startswith("@"):
            url = f"https://t.me/{ch['chat_id'].lstrip('@')}"
        if url:
            kb.row(InlineKeyboardButton(text=f"📢 {ch.get('title', ch['chat_id'])}", url=url))
    kb.row(InlineKeyboardButton(text=t(lang, "btn_check_sub"), callback_data="check_sub"))
    return kb.as_markup()


def premium_keyboard(lang: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text=t(lang, "btn_send_receipt"), callback_data="pay:premium"))
    kb.row(InlineKeyboardButton(text=t(lang, "btn_send_token_receipt"), callback_data="pay:tokens"))
    kb.row(InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="menu:home"))
    return kb.as_markup()


def groups_keyboard(lang: str, groups: list[dict]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text=t(lang, "btn_add_group"), callback_data="groups:add"))
    for idx, g in enumerate(groups):
        kb.row(
            InlineKeyboardButton(
                text=f"🗑 {g.get('title', 'Guruh')[:28]}",
                callback_data=f"groups:del:{idx}",
            )
        )
    kb.row(InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="menu:home"))
    return kb.as_markup()


def pick_group_for_campaign_keyboard(lang: str, groups: list[dict]) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for idx, g in enumerate(groups):
        kb.row(
            InlineKeyboardButton(
                text=f"👥 {g.get('title', 'Guruh')}",
                callback_data=f"camp:group:{idx}",
            )
        )
    kb.row(InlineKeyboardButton(text=t(lang, "btn_back"), callback_data="menu:home"))
    return kb.as_markup()


def admin_payment_keyboard(pid: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="✅ Qabul qilindi", callback_data=f"payadm:ok:{pid}"),
        InlineKeyboardButton(text="❌ Rad etildi", callback_data=f"payadm:no:{pid}"),
    )
    kb.row(
        InlineKeyboardButton(text="💬 Izoh yozish", callback_data=f"payadm:note:{pid}"),
        InlineKeyboardButton(text="💰 Token/Hisob yozish", callback_data=f"payadm:tok:{pid}"),
    )
    return kb.as_markup()


def user_followup_keyboard(lang: str, pid: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(
            text=t(lang, "btn_send_followup"),
            callback_data=f"pay:followup:{pid}",
        )
    )
    return kb.as_markup()


def admin_home_keyboard(maintenance: bool = False) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    # Shablon asosida tezkor amallar
    kb.row(
        InlineKeyboardButton(text="➕➖ Token berish/olish", callback_data="admin:give_tok"),
        InlineKeyboardButton(text="💵 Summa qo‘shish/olish", callback_data="admin:give_cash"),
    )
    kb.row(
        InlineKeyboardButton(text="⭐️ Premium berish/olish", callback_data="admin:give_prem"),
        InlineKeyboardButton(text="📊 Foizlarni sozlash", callback_data="admin:pct_cfg"),
    )
    # Asosiy sozlamalar
    kb.row(
        InlineKeyboardButton(text="📈 Statistika", callback_data="admin:stats"),
        InlineKeyboardButton(text="💳 Karta & Kontakt", callback_data="admin:contacts"),
    )
    kb.row(
        InlineKeyboardButton(text="💎 Premium sozlama", callback_data="admin:premium_cfg"),
        InlineKeyboardButton(text="🎟 Token & Referal", callback_data="admin:token_cfg"),
    )
    kb.row(
        InlineKeyboardButton(text="📢 Majburiy kanallar", callback_data="admin:channels"),
        InlineKeyboardButton(text="📣 Reklama tarqatish", callback_data="admin:broadcast"),
    )
    # Yangi 10 ta admin funksiya
    kb.row(
        InlineKeyboardButton(text="🎟 Promokodlar", callback_data="admin:promos"),
        InlineKeyboardButton(text="⛔️ Ban / Unban", callback_data="admin:ban"),
    )
    kb.row(
        InlineKeyboardButton(text="✉️ Userga xabar", callback_data="admin:dm"),
        InlineKeyboardButton(text="🧾 Kutilayotgan cheklar", callback_data="admin:pending_pay"),
    )
    kb.row(
        InlineKeyboardButton(text="🏆 TOP foydalanuvchilar", callback_data="admin:top"),
        InlineKeyboardButton(text="⚡️ Hammaga bonus", callback_data="admin:bonus_drop"),
    )
    kb.row(
        InlineKeyboardButton(text="📝 Premium matni", callback_data="admin:perks_edit"),
        InlineKeyboardButton(text="💾 Baza & CSV eksport", callback_data="admin:export"),
    )
    m_txt = "🔧 Texnik rejim: YOQILGAN" if maintenance else "🔧 Texnik rejim: O‘CHIQ"
    kb.row(InlineKeyboardButton(text=m_txt, callback_data="admin:toggle_maint"))
    kb.row(InlineKeyboardButton(text="⬅️ Asosiy menyu", callback_data="menu:home"))
    return kb.as_markup()


def admin_broadcast_target_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="👥 Hammaga", callback_data="bc:all"),
        InlineKeyboardButton(text="⭐️ Faqat Premium", callback_data="bc:premium"),
    )
    kb.row(
        InlineKeyboardButton(text="🆓 Faqat Oddiy", callback_data="bc:free"),
        InlineKeyboardButton(text="🇺🇿 UZ", callback_data="bc:uz"),
    )
    kb.row(
        InlineKeyboardButton(text="🇷🇺 RU", callback_data="bc:ru"),
        InlineKeyboardButton(text="🇬🇧 EN", callback_data="bc:en"),
    )
    kb.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin:home"))
    return kb.as_markup()
