import asyncio
import csv
import os

from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, FSInputFile, InlineKeyboardButton, Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import ADMIN_IDS, DATA_FILE
from keyboards import admin_broadcast_target_keyboard, admin_home_keyboard
from storage import now_uz_str, storage

router = Router()


class AdminState(StatesGroup):
    waiting_setting = State()
    waiting_add_channel = State()
    waiting_give_tok = State()
    waiting_give_cash = State()
    waiting_give_prem = State()
    waiting_add_promo = State()
    waiting_ban = State()
    waiting_dm = State()
    waiting_bonus_drop = State()
    waiting_perks = State()
    waiting_broadcast = State()


def _is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS


def _kb() -> object:
    return admin_home_keyboard(bool(storage.settings.get("maintenance_mode", False)))


@router.callback_query(F.data == "admin:home")
async def cb_admin_home(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        await call.answer("⛔ Ruxsat yo‘q!", show_alert=True)
        return
    await state.clear()
    await call.answer()
    await call.message.edit_text(
        "🛠 <b>Admin boshqaruv paneli</b>\n"
        "Har bir tugmani bossangiz, bot sizga tayyor <b>shablon (Masalan: ...)</b> ko‘rsatadi.",
        reply_markup=_kb(),
    )


# ─── SHABLONLI TEZKOR AMALLAR (TOKEN / SUMMA / PREMIUM / FOIZ) ───

@router.callback_query(F.data == "admin:give_tok")
async def cb_give_tok(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    await state.set_state(AdminState.waiting_give_tok)
    await call.answer()
    await call.message.answer(
        "➕➖ <b>Token berish yoki olish</b>\n\n"
        "Quyidagi shablonda yozing (<code>USER_ID SONI</code>):\n"
        "• Token qo‘shish: <code>123456789 500</code>\n"
        "• Token ayirish: <code>123456789 -100</code>\n\n"
        "Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_give_tok)
async def msg_give_tok(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    parts = (message.text or "").strip().split()
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].lstrip("-").isdigit():
        await message.answer(
            "❌ Shablon noto‘g‘ri!\n"
            "Masalan: <code>123456789 500</code> yoki <code>123456789 -100</code>"
        )
        return
    uid, delta = int(parts[0]), int(parts[1])
    u = storage.get_user(uid)
    if not u:
        await message.answer("❌ Bunday ID raqamli foydalanuvchi topilmadi.")
        return
    old_val = int(u.get("tokens", 0))
    u["tokens"] = max(0, old_val + delta)
    await storage.save(bot)
    await state.clear()
    await message.answer(
        f"✅ <b>Token yangilandi!</b>\n"
        f"👤 ID: <code>{uid}</code>\n"
        f"🔄 O‘zgarish: <b>{delta:+d} token</b> ({old_val} → <b>{u['tokens']}</b>)",
        reply_markup=_kb(),
    )
    try:
        sign_txt = f"qo‘shildi (+{delta})" if delta >= 0 else f"ayirildi ({delta})"
        await bot.send_message(uid, f"🎟 Admin hisobingizdagi tokenlarni yangiladi: <b>{sign_txt}</b>.\nJoriy balans: <b>{u['tokens']} token</b>.")
    except Exception:
        pass


@router.callback_query(F.data == "admin:give_cash")
async def cb_give_cash(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    await state.set_state(AdminState.waiting_give_cash)
    await call.answer()
    await call.message.answer(
        "💵 <b>Summa (balans) qo‘shish yoki olish</b>\n\n"
        "Quyidagi shablonda yozing (<code>USER_ID SUMMA</code>):\n"
        "• Qo‘shish: <code>123456789 15000</code>\n"
        "• Ayirish: <code>123456789 -5000</code>\n\n"
        "Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_give_cash)
async def msg_give_cash(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    parts = (message.text or "").strip().split()
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].lstrip("-").isdigit():
        await message.answer(
            "❌ Shablon noto‘g‘ri!\n"
            "Masalan: <code>123456789 15000</code> yoki <code>123456789 -5000</code>"
        )
        return
    uid, delta = int(parts[0]), int(parts[1])
    u = storage.get_user(uid)
    if not u:
        await message.answer("❌ Bunday ID raqamli foydalanuvchi topilmadi.")
        return
    old_val = int(u.get("cash_uzs", 0))
    u["cash_uzs"] = max(0, old_val + delta)
    await storage.save(bot)
    await state.clear()
    await message.answer(
        f"✅ <b>Balans yangilandi!</b>\n"
        f"👤 ID: <code>{uid}</code>\n"
        f"🔄 O‘zgarish: <b>{delta:+,} so‘m</b> ({old_val:,} → <b>{u['cash_uzs']:,} so‘m</b>)",
        reply_markup=_kb(),
    )


@router.callback_query(F.data == "admin:give_prem")
async def cb_give_prem(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    await state.set_state(AdminState.waiting_give_prem)
    await call.answer()
    await call.message.answer(
        "⭐️ <b>Premium berish yoki olish</b>\n\n"
        "Quyidagi shablonda yozing (<code>USER_ID KUN</code>):\n"
        "• 30 kun berish: <code>123456789 30</code>\n"
        "• 7 kun qo‘shish: <code>123456789 7</code>\n"
        "• Premiumni bekor qilish: <code>123456789 0</code>\n\n"
        "Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_give_prem)
async def msg_give_prem(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    parts = (message.text or "").strip().split()
    if len(parts) != 2 or not parts[0].isdigit() or not parts[1].lstrip("-").isdigit():
        await message.answer(
            "❌ Shablon noto‘g‘ri!\n"
            "Masalan: <code>123456789 30</code> yoki bekor qilish: <code>123456789 0</code>"
        )
        return
    uid, days = int(parts[0]), int(parts[1])
    u = storage.get_user(uid)
    if not u:
        await message.answer("❌ Bunday ID raqamli foydalanuvchi topilmadi.")
        return
    until = storage.add_premium_days(uid, days)
    await storage.save(bot)
    await state.clear()
    await message.answer(
        f"✅ <b>Premium yangilandi!</b>\n👤 ID: <code>{uid}</code>\n⏳ Muddat: <b>{until}</b>",
        reply_markup=_kb(),
    )
    try:
        if days > 0:
            await bot.send_message(uid, f"🎉 Admin sizga <b>{days} kunlik Premium</b> berdi! ({until} gacha)")
        elif days == 0:
            await bot.send_message(uid, "ℹ️ Premium obunangiz admin tomonidan bekor qilindi.")
    except Exception:
        pass


@router.callback_query(F.data == "admin:pct_cfg")
async def cb_admin_pct_cfg(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        return
    s = storage.settings
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="💸 Referal keshbek (%)", callback_data="set:referral_commission_pct"),
        InlineKeyboardButton(text="🔥 Premium chegirma (%)", callback_data="set:premium_discount_pct"),
    )
    kb.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin:home"))
    await call.answer()
    await call.message.edit_text(
        "📊 <b>Foiz sozlamalari</b>\n\n"
        f"• Referal keshbeki: <b>{s['referral_commission_pct']}%</b> (Masalan: <code>10</code>)\n"
        f"• Premium chegirmasi: <b>{s.get('premium_discount_pct', 0)}%</b> (Masalan: <code>20</code>)\n"
        f"• Chegirmali narx: <b>{storage.effective_premium_price():,} so‘m</b>",
        reply_markup=kb.as_markup(),
    )


# ─── STATISTIKA / KARTA / PREMIUM / TOKEN ───

@router.callback_query(F.data == "admin:stats")
async def cb_admin_stats(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        return
    users = list(storage.data["users"].values())
    prem_count = sum(1 for u in users if storage.is_premium(u))
    banned_count = sum(1 for u in users if u.get("banned"))
    free_count = len(users) - prem_count
    total_joins = sum(int(c.get("joins", 0)) for c in storage.data["campaigns"].values())
    payments = list(storage.data["payments"].values())
    approved = sum(1 for p in payments if p.get("status") in ("approved", "approved_tokens"))
    pending = sum(1 for p in payments if p.get("status") in ("pending", "need_followup"))

    uz_c = sum(1 for u in users if u.get("lang") == "uz")
    ru_c = sum(1 for u in users if u.get("lang") == "ru")
    en_c = sum(1 for u in users if u.get("lang") == "en")

    text = (
        "📈 <b>Bot statistikasi</b>\n\n"
        f"👥 Jami foydalanuvchilar: <b>{len(users)}</b> (Bloklangan: <b>{banned_count}</b>)\n"
        f"⭐️ Premium: <b>{prem_count}</b> | 🆓 Oddiy: <b>{free_count}</b>\n"
        f"🌐 Tillar: UZ <b>{uz_c}</b> | RU <b>{ru_c}</b> | EN <b>{en_c}</b>\n\n"
        f"🔗 Kampaniyalar: <b>{len(storage.data['campaigns'])}</b> | Qo‘shilishlar: <b>{total_joins}</b>\n"
        f"🎟 Faol promokodlar: <b>{len(storage.data.get('promos', {}))}</b>\n"
        f"🧾 Cheklar: <b>{len(payments)}</b> (✅ {approved} | ⏳ {pending})"
    )
    await call.answer()
    await call.message.edit_text(text, reply_markup=_kb())


@router.callback_query(F.data == "admin:contacts")
async def cb_admin_contacts(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        return
    s = storage.settings
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="💳 Karta raqami", callback_data="set:card_number"),
        InlineKeyboardButton(text="👤 Karta egasi", callback_data="set:card_holder"),
    )
    kb.row(
        InlineKeyboardButton(text="✈️ Admin TG", callback_data="set:admin_tg"),
        InlineKeyboardButton(text="📸 Admin IG", callback_data="set:admin_ig"),
    )
    kb.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin:home"))
    await call.answer()
    await call.message.edit_text(
        "💳 <b>Karta va kontakt sozlamalari</b>\n\n"
        f"Karta: <code>{s['card_number']}</code>\n"
        f"Egasi: <b>{s['card_holder']}</b>\n"
        f"Telegram: {s['admin_tg']}\n"
        f"Instagram: {s['admin_ig']}",
        reply_markup=kb.as_markup(),
    )


@router.callback_query(F.data == "admin:premium_cfg")
async def cb_admin_premium_cfg(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        return
    s = storage.settings
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="💵 Narxi (so‘m)", callback_data="set:premium_price_uzs"),
        InlineKeyboardButton(text="⏳ Muddati (kun)", callback_data="set:premium_days"),
    )
    kb.row(
        InlineKeyboardButton(text="👥 Oddiy guruh limiti", callback_data="set:free_group_limit"),
        InlineKeyboardButton(text="⭐️ Premium guruh limiti", callback_data="set:premium_group_limit"),
    )
    kb.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin:home"))
    await call.answer()
    await call.message.edit_text(
        "💎 <b>Premium sozlamalari</b>\n\n"
        f"💵 Asl narx: <b>{int(s['premium_price_uzs']):,} so‘m</b> (Chegirma: <b>{s.get('premium_discount_pct', 0)}%</b>)\n"
        f"🔥 Amaldagi narx: <b>{storage.effective_premium_price():,} so‘m</b>\n"
        f"⏳ Muddat: <b>{s['premium_days']} kun</b>\n"
        f"👥 Oddiy limit: <b>{s['free_group_limit']} guruh</b> | ⭐️ Premium: <b>{s['premium_group_limit']} guruh</b>",
        reply_markup=kb.as_markup(),
    )


@router.callback_query(F.data == "admin:token_cfg")
async def cb_admin_token_cfg(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        return
    s = storage.settings
    kb = InlineKeyboardBuilder()
    kb.row(
        InlineKeyboardButton(text="🎟 1 token narxi", callback_data="set:token_price_uzs"),
        InlineKeyboardButton(text="🎁 Start tokenlar", callback_data="set:free_start_tokens"),
    )
    kb.row(
        InlineKeyboardButton(text="👥 Referal bonusi", callback_data="set:referral_bonus_tokens"),
        InlineKeyboardButton(text="💸 Keshbek (%)", callback_data="set:referral_commission_pct"),
    )
    kb.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin:home"))
    await call.answer()
    await call.message.edit_text(
        "🎟 <b>Token va referal sozlamalari</b>\n\n"
        f"1 token narxi: <b>{int(s['token_price_uzs']):,} so‘m</b>\n"
        f"Yangi userga start token: <b>{s['free_start_tokens']} ta</b>\n"
        f"Referal bonusi: <b>+{s['referral_bonus_tokens']} token</b>\n"
        f"Referal keshbeki: <b>{s['referral_commission_pct']}%</b>",
        reply_markup=kb.as_markup(),
    )


SETTING_EXAMPLES: dict[str, str] = {
    "premium_price_uzs": "10000",
    "premium_discount_pct": "20",
    "premium_days": "30",
    "token_price_uzs": "250",
    "free_start_tokens": "40",
    "referral_bonus_tokens": "10",
    "referral_commission_pct": "15",
    "free_group_limit": "1",
    "premium_group_limit": "5",
    "card_number": "8600 1234 5678 9012",
    "card_holder": "ALI VALIYEV",
    "admin_tg": "@sizning_username",
    "admin_ig": "@sizning_instagram",
}

INT_KEYS = {
    "premium_price_uzs",
    "premium_discount_pct",
    "premium_days",
    "token_price_uzs",
    "free_start_tokens",
    "referral_bonus_tokens",
    "referral_commission_pct",
    "free_group_limit",
    "premium_group_limit",
}


@router.callback_query(F.data.startswith("set:"))
async def cb_set_prompt(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    key = call.data.split(":", 1)[1]
    await state.update_data(setting_key=key)
    await state.set_state(AdminState.waiting_setting)
    await call.answer()
    ex = SETTING_EXAMPLES.get(key, "yangi_qiymat")
    await call.message.answer(
        f"✏️ <b>{key}</b> uchun yangi qiymat yuboring.\n"
        f"Hozirgi qiymat: <code>{storage.settings.get(key)}</code>\n"
        f"Masalan: <code>{ex}</code>\n\n"
        "Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_setting)
async def msg_save_setting(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    data = await state.get_data()
    key = data["setting_key"]
    val = (message.text or "").strip()
    if key in INT_KEYS:
        cleaned = val.replace(" ", "").replace(",", "").replace("%", "")
        if not cleaned.isdigit():
            await message.answer(f"❌ Faqat musbat raqam kiriting! Masalan: <code>{SETTING_EXAMPLES.get(key, '10')}</code>")
            return
        num = int(cleaned)
        if key in ("premium_discount_pct", "referral_commission_pct") and num > 95:
            await message.answer("❌ Foiz 0 dan 95 gacha bo‘lishi kerak! Masalan: <code>15</code>")
            return
        storage.settings[key] = num
    else:
        storage.settings[key] = val
    await storage.save(bot)
    await state.clear()
    await message.answer(
        f"✅ <b>{key}</b> yangilandi: <code>{storage.settings[key]}</code>",
        reply_markup=_kb(),
    )


# ─── MAJBURIY KANALLAR ───

@router.callback_query(F.data == "admin:channels")
async def cb_admin_channels(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        return
    channels = storage.settings.get("required_channels", [])
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text="➕ Kanal qo‘shish", callback_data="ch:add"))
    for i, ch in enumerate(channels):
        kb.row(InlineKeyboardButton(text=f"🗑 {ch.get('title', ch['chat_id'])}", callback_data=f"ch:del:{i}"))
    kb.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin:home"))
    txt = (
        "📢 <b>Majburiy obuna kanallari</b>\n\n"
        + (
            "\n".join(f"{i+1}. {c.get('title')} (<code>{c['chat_id']}</code>)" for i, c in enumerate(channels))
            if channels
            else "Hozircha kanal qo‘shilmagan."
        )
    )
    await call.answer()
    await call.message.edit_text(txt, reply_markup=kb.as_markup())


@router.callback_query(F.data == "ch:add")
async def cb_ch_add(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    await state.set_state(AdminState.waiting_add_channel)
    await call.answer()
    await call.message.answer(
        "Shablon: <code>@kanal_username | Kanal nomi</code>\n"
        "Masalan: <code>@rasmiy_kanal | Rasmiy Kanal</code>\n\n"
        "Yopiq kanal uchun: <code>-1001234567890 | Nomi | https://t.me/+link</code>\n"
        "⚠️ Bot kanalda admin bo‘lishi kerak! Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_add_channel)
async def msg_ch_add(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    parts = [p.strip() for p in (message.text or "").split("|")]
    if len(parts) < 2:
        await message.answer("❌ Shablon noto‘g‘ri! Masalan: <code>@rasmiy_kanal | Rasmiy Kanal</code>")
        return
    raw_id, title = parts[0], parts[1]
    chat_id = int(raw_id) if raw_id.lstrip("-").isdigit() else raw_id
    url = parts[2] if len(parts) >= 3 else (f"https://t.me/{raw_id.lstrip('@')}" if raw_id.startswith("@") else "")
    storage.settings.setdefault("required_channels", []).append(
        {"chat_id": chat_id, "title": title, "url": url}
    )
    await storage.save(bot)
    await state.clear()
    await message.answer(f"✅ Kanal qo‘shildi: <b>{title}</b>", reply_markup=_kb())


@router.callback_query(F.data.startswith("ch:del:"))
async def cb_ch_del(call: CallbackQuery, bot: Bot) -> None:
    if not _is_admin(call.from_user.id):
        return
    idx = int(call.data.split(":")[2])
    channels = storage.settings.get("required_channels", [])
    if 0 <= idx < len(channels):
        channels.pop(idx)
        await storage.save(bot)
    await call.answer("🗑 O‘chirildi")
    await cb_admin_channels(call)


# ─── YANGI 10 TA ADMIN FUNKSIYA ───

# 1. Promokodlar
@router.callback_query(F.data == "admin:promos")
async def cb_admin_promos(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        return
    promos = storage.data.setdefault("promos", {})
    kb = InlineKeyboardBuilder()
    kb.row(InlineKeyboardButton(text="➕ Promokod yaratish", callback_data="promo:add"))
    for code in list(promos.keys())[:15]:
        p = promos[code]
        used = len(p.get("used_by", []))
        kb.row(
            InlineKeyboardButton(
                text=f"🗑 {code} (+{p['tokens']}t | {used}/{p['max_uses']})",
                callback_data=f"promo:del:{code}",
            )
        )
    kb.row(InlineKeyboardButton(text="⬅️ Orqaga", callback_data="admin:home"))
    await call.answer()
    await call.message.edit_text(
        f"🎟 <b>Promokodlar ({len(promos)} ta)</b>\n"
        "Yangi promokod qo‘shish yoki eskisini o‘chirish:",
        reply_markup=kb.as_markup(),
    )


@router.callback_query(F.data == "promo:add")
async def cb_promo_add(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    await state.set_state(AdminState.waiting_add_promo)
    await call.answer()
    await call.message.answer(
        "🎟 <b>Yangi promokod yaratish</b>\n\n"
        "Shablon: <code>KOD TOKEN_SONI MAX_ODAM</code>\n"
        "Masalan: <code>YANGIYIL 25 100</code>\n"
        "(Bu: 100 ta odamga +25 token beradi)\n\n"
        "Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_add_promo)
async def msg_promo_add(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    parts = (message.text or "").strip().split()
    if len(parts) != 3 or not parts[1].isdigit() or not parts[2].isdigit():
        await message.answer("❌ Shablon noto‘g‘ri! Masalan: <code>YANGIYIL 25 100</code>")
        return
    code, tokens, max_uses = parts[0].upper(), int(parts[1]), int(parts[2])
    storage.data.setdefault("promos", {})[code] = {
        "tokens": tokens,
        "max_uses": max_uses,
        "used_by": [],
    }
    await storage.save(bot)
    await state.clear()
    await message.answer(
        f"✅ Promokod yaratildi: <code>{code}</code>\n"
        f"🎁 Bonus: <b>+{tokens} token</b> | 👥 Limit: <b>{max_uses} ta odam</b>",
        reply_markup=_kb(),
    )


@router.callback_query(F.data.startswith("promo:del:"))
async def cb_promo_del(call: CallbackQuery, bot: Bot) -> None:
    if not _is_admin(call.from_user.id):
        return
    code = call.data.split(":", 2)[2]
    storage.data.setdefault("promos", {}).pop(code, None)
    await storage.save(bot)
    await call.answer("🗑 Promokod o‘chirildi")
    await cb_admin_promos(call)


# 2. Ban / Unban
@router.callback_query(F.data == "admin:ban")
async def cb_admin_ban(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    await state.set_state(AdminState.waiting_ban)
    await call.answer()
    await call.message.answer(
        "⛔️ <b>Foydalanuvchini bloklash / ochish</b>\n\n"
        "Shablon: <code>USER_ID ban</code> yoki <code>USER_ID unban</code>\n"
        "Masalan: <code>123456789 ban</code>\n"
        "Masalan: <code>123456789 unban</code>\n\n"
        "Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_ban)
async def msg_admin_ban(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    parts = (message.text or "").strip().split()
    if len(parts) != 2 or not parts[0].isdigit() or parts[1].lower() not in ("ban", "unban"):
        await message.answer("❌ Shablon noto‘g‘ri! Masalan: <code>123456789 ban</code>")
        return
    uid, action = int(parts[0]), parts[1].lower()
    u = storage.get_user(uid)
    if not u:
        await message.answer("❌ Foydalanuvchi topilmadi.")
        return
    u["banned"] = action == "ban"
    await storage.save(bot)
    await state.clear()
    await message.answer(
        f"✅ User <code>{uid}</code>: <b>{'BLOKLANDI ⛔️' if u['banned'] else 'BLOKDAN OCHILDI ✅'}</b>",
        reply_markup=_kb(),
    )


# 3. Direct message to user
@router.callback_query(F.data == "admin:dm")
async def cb_admin_dm(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    await state.set_state(AdminState.waiting_dm)
    await call.answer()
    await call.message.answer(
        "✉️ <b>Foydalanuvchiga shaxsiy xabar yuborish</b>\n\n"
        "Shablon: <code>USER_ID | Xabar matni</code>\n"
        "Masalan: <code>123456789 | Salom! To‘lovingiz qabul qilindi.</code>\n\n"
        "Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_dm)
async def msg_admin_dm(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    raw = (message.text or "").strip()
    if "|" not in raw:
        await message.answer("❌ Shablon noto‘g‘ri! Masalan: <code>123456789 | Salom!</code>")
        return
    uid_s, text = [x.strip() for x in raw.split("|", 1)]
    if not uid_s.isdigit() or not text:
        await message.answer("❌ Shablon noto‘g‘ri! Masalan: <code>123456789 | Salom!</code>")
        return
    uid = int(uid_s)
    await state.clear()
    try:
        await bot.send_message(uid, f"📩 <b>Admin xabari:</b>\n{text}")
        await message.answer(f"✅ Xabar <code>{uid}</code> ga yuborildi!", reply_markup=_kb())
    except Exception as e:
        await message.answer(f"❌ Yuborib bo‘lmadi: {e}", reply_markup=_kb())


# 4. Pending receipts queue
@router.callback_query(F.data == "admin:pending_pay")
async def cb_pending_pay(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        return
    pend = [
        p for p in storage.data["payments"].values()
        if p.get("status") in ("pending", "need_followup")
    ]
    await call.answer()
    if not pend:
        await call.message.edit_text("✅ Kutilayotgan cheklar yo‘q!", reply_markup=_kb())
        return
    lines = [
        f"• <b>#{p['id']}</b> | ID: <code>{p['user_id']}</code> | {p['type']} | {p['status']} | {p['created_at']}"
        for p in pend[-15:]
    ]
    await call.message.edit_text(
        f"🧾 <b>Kutilayotgan cheklar ({len(pend)} ta):</b>\n\n" + "\n".join(lines),
        reply_markup=_kb(),
    )


# 5. TOP users leaderboard
@router.callback_query(F.data == "admin:top")
async def cb_admin_top(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        return
    users = list(storage.data["users"].values())
    top_refs = sorted(users, key=lambda x: int(x.get("referrals_count", 0)), reverse=True)[:5]
    top_toks = sorted(users, key=lambda x: int(x.get("tokens", 0)), reverse=True)[:5]
    ref_txt = "\n".join(
        f"{i+1}. {u.get('full_name','?')} (<code>{u['id']}</code>) — <b>{u.get('referrals_count',0)} ta</b>"
        for i, u in enumerate(top_refs)
    ) or "—"
    tok_txt = "\n".join(
        f"{i+1}. {u.get('full_name','?')} (<code>{u['id']}</code>) — <b>{u.get('tokens',0)} token</b>"
        for i, u in enumerate(top_toks)
    ) or "—"
    await call.answer()
    await call.message.edit_text(
        f"🏆 <b>TOP 5 Referalchilar:</b>\n{ref_txt}\n\n"
        f"🎟 <b>TOP 5 Token egalari:</b>\n{tok_txt}",
        reply_markup=_kb(),
    )


# 6. Bulk Bonus Drop
@router.callback_query(F.data == "admin:bonus_drop")
async def cb_bonus_drop(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    await state.set_state(AdminState.waiting_bonus_drop)
    await call.answer()
    await call.message.answer(
        "⚡️ <b>Hammaga token bonus tarqatish</b>\n\n"
        "Shablon: <code>SEGMENT TOKEN_SONI</code>\n"
        "Segmentlar: <code>ALL</code>, <code>FREE</code>, <code>PREM</code>\n"
        "Masalan: <code>ALL 10</code> (hamma foydalanuvchiga +10 token)\n"
        "Masalan: <code>PREM 50</code> (faqat Premiumlarga +50 token)\n\n"
        "Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_bonus_drop)
async def msg_bonus_drop(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    parts = (message.text or "").strip().split()
    if len(parts) != 2 or parts[0].upper() not in ("ALL", "FREE", "PREM") or not parts[1].isdigit():
        await message.answer("❌ Shablon noto‘g‘ri! Masalan: <code>ALL 10</code>")
        return
    seg, bonus = parts[0].upper(), int(parts[1])
    cnt = 0
    for u in storage.data["users"].values():
        if seg == "ALL" or (seg == "PREM" and storage.is_premium(u)) or (seg == "FREE" and not storage.is_premium(u)):
            u["tokens"] = int(u.get("tokens", 0)) + bonus
            cnt += 1
    await storage.save(bot)
    await state.clear()
    await message.answer(
        f"✅ Bonus tarqatildi!\n🎯 Segment: <b>{seg}</b> | 🎁 <b>+{bonus} token</b> | 👥 <b>{cnt} ta user</b>",
        reply_markup=_kb(),
    )


# 7. Edit Premium perks description
@router.callback_query(F.data == "admin:perks_edit")
async def cb_perks_edit(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    await state.set_state(AdminState.waiting_perks)
    await call.answer()
    await call.message.answer(
        "📝 <b>Premium tavsif matnini tahrirlash</b>\n\n"
        "Shablon: <code>TIL | Yangi matn</code>\n"
        "Til: <code>uz</code>, <code>ru</code> yoki <code>en</code>\n"
        "Masalan:\n<code>uz | • Cheksiz kampaniyalar\n• 5 ta guruh\n• Tezkor yordam</code>\n\n"
        "Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_perks)
async def msg_perks_edit(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    raw = (message.text or "").strip()
    if "|" not in raw:
        await message.answer("❌ Shablon noto‘g‘ri! Masalan: <code>uz | • Cheksiz kampaniyalar</code>")
        return
    lang, txt = [x.strip() for x in raw.split("|", 1)]
    if lang not in ("uz", "ru", "en") or not txt:
        await message.answer("❌ Til <code>uz</code>, <code>ru</code> yoki <code>en</code> bo‘lishi kerak.")
        return
    storage.settings[f"premium_perks_{lang}"] = txt
    await storage.save(bot)
    await state.clear()
    await message.answer(f"✅ Premium matni (<b>{lang.upper()}</b>) yangilandi!", reply_markup=_kb())


# 8. Export JSON backup + CSV users list
@router.callback_query(F.data == "admin:export")
async def cb_admin_export(call: CallbackQuery, bot: Bot) -> None:
    if not _is_admin(call.from_user.id):
        return
    await call.answer("💾 Tayyorlanmoqda...")
    await storage.save(bot)
    csv_path = "users_export.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["id", "username", "full_name", "lang", "tokens", "cash_uzs", "premium_until", "referrals", "banned", "joined_at"])
        for u in storage.data["users"].values():
            w.writerow([
                u.get("id"), u.get("username"), u.get("full_name"), u.get("lang"),
                u.get("tokens"), u.get("cash_uzs"), storage.premium_until_str(u),
                u.get("referrals_count"), u.get("banned"), u.get("joined_at_str"),
            ])
    try:
        if os.path.exists(DATA_FILE):
            await bot.send_document(call.from_user.id, FSInputFile(DATA_FILE, filename="bot_data.json"), caption=f"💾 JSON zaxira nusxa ({now_uz_str()})")
        await bot.send_document(call.from_user.id, FSInputFile(csv_path, filename="users_export.csv"), caption=f"📊 Foydalanuvchilar CSV ({len(storage.data['users'])} ta)")
    finally:
        if os.path.exists(csv_path):
            os.remove(csv_path)


# 9. Maintenance mode toggle
@router.callback_query(F.data == "admin:toggle_maint")
async def cb_toggle_maint(call: CallbackQuery, bot: Bot) -> None:
    if not _is_admin(call.from_user.id):
        return
    cur = bool(storage.settings.get("maintenance_mode", False))
    storage.settings["maintenance_mode"] = not cur
    await storage.save(bot)
    state_txt = "YOQILDI 🔧" if not cur else "O‘CHIRILDI ✅"
    await call.answer(f"Texnik rejim {state_txt}", show_alert=True)
    await call.message.edit_reply_markup(reply_markup=_kb())


# 10. Targeted Broadcast / Ads
@router.callback_query(F.data == "admin:broadcast")
async def cb_admin_broadcast(call: CallbackQuery) -> None:
    if not _is_admin(call.from_user.id):
        return
    await call.answer()
    await call.message.edit_text(
        "📣 <b>Reklama tarqatish</b>\nQaysi auditoriyaga yuboramiz?",
        reply_markup=admin_broadcast_target_keyboard(),
    )


@router.callback_query(F.data.startswith("bc:"))
async def cb_bc_target(call: CallbackQuery, state: FSMContext) -> None:
    if not _is_admin(call.from_user.id):
        return
    seg = call.data.split(":")[1]
    await state.update_data(bc_segment=seg)
    await state.set_state(AdminState.waiting_broadcast)
    await call.answer()
    await call.message.answer(
        f"📣 Segment: <b>{seg}</b>\n"
        "Endi reklama postini (matn, rasm yoki video) yuboring.\n"
        "Bekor qilish: /cancel"
    )


@router.message(AdminState.waiting_broadcast)
async def msg_do_broadcast(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    data = await state.get_data()
    seg = data.get("bc_segment", "all")
    await state.clear()

    targets = []
    for u in storage.data["users"].values():
        if seg == "all":
            targets.append(u["id"])
        elif seg == "premium" and storage.is_premium(u):
            targets.append(u["id"])
        elif seg == "free" and not storage.is_premium(u):
            targets.append(u["id"])
        elif seg in ("uz", "ru", "en") and u.get("lang") == seg:
            targets.append(u["id"])

    status_msg = await message.answer(f"⏳ Tarqatilmoqda... (0/{len(targets)})")
    ok, fail = 0, 0
    for uid in targets:
        try:
            await bot.copy_message(chat_id=uid, from_chat_id=message.chat.id, message_id=message.message_id)
            ok += 1
        except Exception:
            fail += 1
        await asyncio.sleep(0.05)

    await status_msg.edit_text(
        f"✅ <b>Reklama yakunlandi!</b>\n"
        f"🎯 Segment: <b>{seg}</b>\n"
        f"📬 Yetib bordi: <b>{ok}</b>\n"
        f"❌ Xato/bloklagan: <b>{fail}</b>",
        reply_markup=_kb(),
    )
