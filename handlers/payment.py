from aiogram import Bot, F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import ADMIN_IDS
from keyboards import admin_payment_keyboard, back_home_keyboard, user_followup_keyboard
from locales import t
from storage import storage

router = Router()


class PaymentState(StatesGroup):
    waiting_receipt = State()
    waiting_followup = State()


class AdminPayState(StatesGroup):
    waiting_note = State()
    waiting_tokens = State()


def _is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS


async def _credit_referral_commission(bot: Bot, payer: dict, amount_uzs: int) -> None:
    if amount_uzs <= 0:
        return
    ref_id = payer.get("referrer_id")
    if not ref_id:
        return
    referrer = storage.get_user(int(ref_id))
    if not referrer:
        return
    pct = int(storage.settings.get("referral_commission_pct", 10))
    reward = int(amount_uzs * pct / 100)
    if reward <= 0:
        return
    referrer["cash_uzs"] = int(referrer.get("cash_uzs", 0)) + reward
    try:
        await bot.send_message(
            int(ref_id),
            f"💰 <b>Referal keshbek!</b>\nDo‘stingiz to‘lov qildi ({amount_uzs:,} so‘m).\n"
            f"Hisobingizga <b>+{reward:,} so‘m ({pct}%)</b> qo‘shildi!",
        )
    except Exception:
        pass


@router.callback_query(F.data.in_(["pay:premium", "pay:tokens"]))
async def cb_start_payment(call: CallbackQuery, state: FSMContext) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    ptype = call.data.split(":")[1]
    await state.update_data(ptype=ptype)
    await state.set_state(PaymentState.waiting_receipt)
    await call.answer()
    await call.message.answer(t(lang, "ask_receipt"))


@router.callback_query(F.data.startswith("pay:followup:"))
async def cb_start_followup(call: CallbackQuery, state: FSMContext) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    pid = call.data.split(":")[2]
    await state.update_data(followup_pid=pid)
    await state.set_state(PaymentState.waiting_followup)
    await call.answer()
    await call.message.answer(t(lang, "ask_receipt"))


@router.message(PaymentState.waiting_receipt, F.photo | F.document)
async def msg_receive_receipt(message: Message, state: FSMContext, bot: Bot) -> None:
    user, _ = storage.ensure_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    lang = user.get("lang", "uz")
    data = await state.get_data()
    ptype = data.get("ptype", "premium")
    if message.photo:
        file_id = message.photo[-1].file_id
        file_kind = "photo"
    else:
        file_id = message.document.file_id
        file_kind = "document"

    amount = int(storage.settings["premium_price_uzs"]) if ptype == "premium" else 0
    payment = storage.create_payment(
        user_id=user["id"],
        payment_type=ptype,
        file_id=file_id,
        file_kind=file_kind,
        caption=message.caption or "",
        amount_uzs=amount,
    )
    await storage.save(bot)
    await state.clear()

    await message.answer(
        t(lang, "receipt_sent", pid=payment["id"], ts=payment["created_at"]),
        reply_markup=back_home_keyboard(lang),
    )

    adm_caption = (
        f"🧾 <b>Yangi to‘lov cheki #{payment['id']}</b>\n"
        f"👤 Foydalanuvchi: <b>{user['full_name']}</b> (@{user['username'] or 'yoq'})\n"
        f"🆔 ID: <code>{user['id']}</code>\n"
        f"📌 Turi: <b>{'💎 Premium' if ptype == 'premium' else '🎟 Tokenlar'}</b>\n"
        f"🕒 Vaqt: <b>{payment['created_at']}</b>\n"
        f"💬 Izoh: {payment['caption'] or '—'}"
    )
    kb = admin_payment_keyboard(payment["id"])
    for admin_id in ADMIN_IDS:
        try:
            if file_kind == "photo":
                await bot.send_photo(admin_id, file_id, caption=adm_caption, reply_markup=kb)
            else:
                await bot.send_document(admin_id, file_id, caption=adm_caption, reply_markup=kb)
        except Exception as e:
            print(f"[PAY] Adminga yuborishda xato ({admin_id}): {e}")


@router.message(PaymentState.waiting_followup, F.photo | F.document)
async def msg_receive_followup(message: Message, state: FSMContext, bot: Bot) -> None:
    user, _ = storage.ensure_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    lang = user.get("lang", "uz")
    data = await state.get_data()
    pid = data.get("followup_pid", "0")
    if message.photo:
        file_id = message.photo[-1].file_id
        file_kind = "photo"
    else:
        file_id = message.document.file_id
        file_kind = "document"

    new_p = storage.create_payment(
        user_id=user["id"],
        payment_type="followup",
        file_id=file_id,
        file_kind=file_kind,
        caption=f"Chek #{pid} uchun qo‘shimcha fayl. {message.caption or ''}",
    )
    await storage.save(bot)
    await state.clear()

    await message.answer(
        t(lang, "receipt_sent", pid=new_p["id"], ts=new_p["created_at"]),
        reply_markup=back_home_keyboard(lang),
    )

    adm_caption = (
        f"📎 <b>Qo‘shimcha kvitansiya (Asl chek #{pid} → #{new_p['id']})</b>\n"
        f"👤 {user['full_name']} (<code>{user['id']}</code>)\n"
        f"🕒 {new_p['created_at']}\n"
        f"💬 {message.caption or '—'}"
    )
    kb = admin_payment_keyboard(new_p["id"])
    for admin_id in ADMIN_IDS:
        try:
            if file_kind == "photo":
                await bot.send_photo(admin_id, file_id, caption=adm_caption, reply_markup=kb)
            else:
                await bot.send_document(admin_id, file_id, caption=adm_caption, reply_markup=kb)
        except Exception:
            pass


@router.callback_query(F.data.startswith("payadm:"))
async def cb_admin_payment_action(call: CallbackQuery, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(call.from_user.id):
        await call.answer("⛔ Ruxsat yo‘q!", show_alert=True)
        return
    _, action, pid = call.data.split(":")
    payment = storage.data["payments"].get(pid)
    if not payment:
        await call.answer("Chek topilmadi", show_alert=True)
        return
    payer = storage.get_user(int(payment["user_id"]))
    if not payer:
        await call.answer("Foydalanuvchi topilmadi", show_alert=True)
        return
    p_lang = payer.get("lang", "uz")

    if action == "ok":
        payment["status"] = "approved"
        days = int(storage.settings["premium_days"])
        until = storage.add_premium_days(payer["id"], days)
        amount = int(payment.get("amount_uzs") or storage.settings["premium_price_uzs"])
        await _credit_referral_commission(bot, payer, amount)
        await storage.save(bot)
        await call.answer("✅ Tasdiqlandi!")
        await bot.send_message(
            payer["id"],
            t(p_lang, "payment_approved", pid=pid, detail=f"💎 Premium faollashtirildi: <b>{until} gacha</b>"),
        )
        await call.message.edit_reply_markup(reply_markup=None)
        await call.message.reply(f"✅ Chek #{pid} tasdiqlandi. Premium: {until} gacha.")

    elif action == "no":
        payment["status"] = "rejected"
        await storage.save(bot)
        await call.answer("❌ Rad etildi!")
        await bot.send_message(payer["id"], t(p_lang, "payment_rejected", pid=pid, note=""))
        await call.message.edit_reply_markup(reply_markup=None)
        await call.message.reply(f"❌ Chek #{pid} rad etildi.")

    elif action == "note":
        await state.update_data(pid=pid)
        await state.set_state(AdminPayState.waiting_note)
        await call.answer()
        await call.message.reply(
            f"💬 Chek #{pid} uchun izoh yozing (masalan: <i>Kvitansiya PDF formatini ham tashlang</i>).\n"
            "Bekor qilish: /cancel"
        )

    elif action == "tok":
        await state.update_data(pid=pid)
        await state.set_state(AdminPayState.waiting_tokens)
        await call.answer()
        await call.message.reply(
            f"💰 Chek #{pid} uchun foydalanuvchiga nechta <b>token</b> yozaylik? (raqam yuboring)\n"
            "Bekor qilish: /cancel"
        )


@router.message(AdminPayState.waiting_note)
async def msg_admin_note(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    data = await state.get_data()
    pid = data["pid"]
    note = (message.text or "").strip()
    payment = storage.data["payments"].get(pid)
    await state.clear()
    if not payment:
        return
    payment["admin_note"] = note
    payment["status"] = "need_followup"
    payer = storage.get_user(int(payment["user_id"]))
    await storage.save(bot)
    if payer:
        p_lang = payer.get("lang", "uz")
        await bot.send_message(
            payer["id"],
            t(p_lang, "followup_prompt", pid=pid, note=note),
            reply_markup=user_followup_keyboard(p_lang, pid),
        )
    await message.answer(f"✅ Izoh #{pid} foydalanuvchiga yuborildi (qo‘shimcha fayl yuborish tugmasi bilan).")


@router.message(AdminPayState.waiting_tokens)
async def msg_admin_tokens(message: Message, state: FSMContext, bot: Bot) -> None:
    if not _is_admin(message.from_user.id):
        return
    raw = (message.text or "").strip()
    if not raw.isdigit():
        await message.answer("Iltimos, faqat musbat raqam yuboring.")
        return
    tokens = int(raw)
    data = await state.get_data()
    pid = data["pid"]
    payment = storage.data["payments"].get(pid)
    await state.clear()
    if not payment:
        return
    payer = storage.get_user(int(payment["user_id"]))
    if not payer:
        return
    payer["tokens"] = int(payer.get("tokens", 0)) + tokens
    payment["status"] = "approved_tokens"
    amount = tokens * int(storage.settings["token_price_uzs"])
    await _credit_referral_commission(bot, payer, amount)
    await storage.save(bot)
    p_lang = payer.get("lang", "uz")
    await bot.send_message(
        payer["id"],
        t(p_lang, "payment_approved", pid=pid, detail=f"🎟 Hisobingizga <b>+{tokens} token</b> qo‘shildi!"),
    )
    await message.answer(f"✅ Chek #{pid}: +{tokens} token yozildi (keshbek: {amount:,} so‘m asosida hisoblandi).")
