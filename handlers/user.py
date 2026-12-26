from aiogram import Bot, F, Router
from aiogram.filters import Command, CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, ChatMemberUpdated, Message

from config import ADMIN_IDS
from keyboards import (
    back_home_keyboard,
    groups_keyboard,
    lang_keyboard,
    main_menu_keyboard,
    pick_group_for_campaign_keyboard,
    premium_keyboard,
    required_channels_keyboard,
)
from locales import t
from storage import storage

router = Router()


class GroupState(StatesGroup):
    waiting_group = State()


class CampaignState(StatesGroup):
    waiting_name = State()
    waiting_sources = State()


class PromoState(StatesGroup):
    waiting_code = State()


def _status_text(user: dict, lang: str) -> str:
    if storage.is_premium(user):
        return t(lang, "status_premium", until=storage.premium_until_str(user))
    return t(lang, "status_free")


def _group_limit(user: dict) -> int:
    if storage.is_premium(user):
        return int(storage.settings["premium_group_limit"])
    return int(storage.settings["free_group_limit"])


def _blocked_reason(user: dict, uid: int) -> str | None:
    if uid in ADMIN_IDS:
        return None
    lang = user.get('lang', 'uz')
    if user.get('banned'):
        return t(lang, 'banned_msg')
    if storage.settings.get('maintenance_mode'):
        return t(lang, 'maint_msg')
    return None


async def check_required_subs(bot: Bot, user_id: int) -> bool:
    channels = storage.settings.get("required_channels", [])
    if not channels:
        return True
    for ch in channels:
        try:
            member = await bot.get_chat_member(ch["chat_id"], user_id)
            if member.status in ("left", "kicked"):
                return False
        except Exception:
            # Agar bot kanalda admin bo'lmasa tekshirib bo'lmaydi, o'tkazib yuboramiz
            continue
    return True


async def maybe_reward_referral(bot: Bot, user: dict) -> None:
    if user.get("referral_rewarded"):
        return
    ref_id = user.get("referrer_id")
    if not ref_id:
        return
    referrer = storage.get_user(int(ref_id))
    if not referrer:
        return
    bonus = int(storage.settings["referral_bonus_tokens"])
    user["referral_rewarded"] = True
    referrer["tokens"] = int(referrer.get("tokens", 0)) + bonus
    referrer["referrals_count"] = int(referrer.get("referrals_count", 0)) + 1
    await storage.save(bot)
    try:
        ref_lang = referrer.get("lang", "uz")
        msg_map = {
            "uz": f"🎉 Yangi referal tasdiqlandi!\nHisobingizga <b>+{bonus} token</b> qo‘shildi.",
            "ru": f"🎉 Новый реферал подтверждён!\nНачислено <b>+{bonus} токенов</b>.",
            "en": f"🎉 New referral verified!\nYou received <b>+{bonus} tokens</b>.",
        }
        await bot.send_message(int(ref_id), msg_map.get(ref_lang, msg_map["uz"]))
    except Exception:
        pass


async def show_home(target: Message | CallbackQuery, user: dict, edit: bool = False) -> None:
    lang = user.get("lang", "uz")
    text = t(
        lang,
        "welcome",
        name=user.get("full_name") or "Foydalanuvchi",
        status=_status_text(user, lang),
        tokens=int(user.get("tokens", 0)),
        cash=int(user.get("cash_uzs", 0)),
    )
    markup = main_menu_keyboard(lang, is_admin=user["id"] in ADMIN_IDS)
    if isinstance(target, CallbackQuery):
        if edit and target.message:
            try:
                await target.message.edit_text(text, reply_markup=markup)
                return
            except Exception:
                pass
        await target.message.answer(text, reply_markup=markup)
    else:
        await target.answer(text, reply_markup=markup)


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    user, _ = storage.ensure_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    await state.clear()
    await message.answer(t(user.get("lang", "uz"), "cancelled"), reply_markup=back_home_keyboard(user.get("lang", "uz")))


@router.message(CommandStart())
async def cmd_start(message: Message, command: CommandObject, bot: Bot, state: FSMContext) -> None:
    await state.clear()
    referrer_id = None
    if command.args and command.args.startswith("ref_"):
        raw = command.args.replace("ref_", "").strip()
        if raw.isdigit():
            referrer_id = int(raw)

    user, is_new = storage.ensure_user(
        message.from_user.id,
        message.from_user.username,
        message.from_user.full_name,
        referrer_id=referrer_id,
    )
    if is_new:
        await storage.save(bot)

    reason = _blocked_reason(user, message.from_user.id)
    if reason:
        await message.answer(reason)
        return

    if not user.get("lang_selected"):
        await message.answer(t("uz", "choose_lang"), reply_markup=lang_keyboard())
        return

    if not await check_required_subs(bot, message.from_user.id):
        await message.answer(
            t(user["lang"], "must_sub"),
            reply_markup=required_channels_keyboard(user["lang"], storage.settings["required_channels"]),
        )
        return

    await maybe_reward_referral(bot, user)
    await show_home(message, user)


@router.callback_query(F.data.startswith("lang:"))
async def cb_lang(call: CallbackQuery, bot: Bot) -> None:
    lang = call.data.split(":")[1]
    if lang not in ("uz", "ru", "en"):
        lang = "uz"
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    user["lang"] = lang
    user["lang_selected"] = True
    await storage.save(bot)
    await call.answer()

    if not await check_required_subs(bot, call.from_user.id):
        await call.message.edit_text(
            t(lang, "must_sub"),
            reply_markup=required_channels_keyboard(lang, storage.settings["required_channels"]),
        )
        return

    await maybe_reward_referral(bot, user)
    await show_home(call, user, edit=True)


@router.callback_query(F.data == "check_sub")
async def cb_check_sub(call: CallbackQuery, bot: Bot) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    if await check_required_subs(bot, call.from_user.id):
        await maybe_reward_referral(bot, user)
        await call.answer(t(lang, "sub_ok"), show_alert=False)
        await show_home(call, user, edit=True)
    else:
        await call.answer(t(lang, "sub_fail"), show_alert=True)


@router.callback_query(F.data == "menu:home")
async def cb_home(call: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    await call.answer()
    await show_home(call, user, edit=True)


@router.callback_query(F.data == "menu:lang")
async def cb_menu_lang(call: CallbackQuery) -> None:
    await call.answer()
    await call.message.edit_text(t("uz", "choose_lang"), reply_markup=lang_keyboard())


@router.callback_query(F.data == "menu:balance")
async def cb_balance(call: CallbackQuery) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    text = t(
        lang,
        "balance_text",
        status=_status_text(user, lang),
        tokens=int(user.get("tokens", 0)),
        token_price=int(storage.settings["token_price_uzs"]),
        cash=int(user.get("cash_uzs", 0)),
        refs=int(user.get("referrals_count", 0)),
        groups=len(user.get("groups", [])),
        group_limit=_group_limit(user),
    )
    await call.answer()
    await call.message.edit_text(text, reply_markup=back_home_keyboard(lang))


@router.callback_query(F.data == "menu:premium")
async def cb_premium(call: CallbackQuery) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    s = storage.settings
    perks = s.get(f"premium_perks_{lang}", s["premium_perks_uz"])
    text = t(
        lang,
        "premium_info",
        perks=perks,
        price=storage.effective_premium_price(),
        days=int(s["premium_days"]),
        token_price=int(s["token_price_uzs"]),
        card=s["card_number"],
        holder=s["card_holder"],
    )
    await call.answer()
    disc = int(s.get('premium_discount_pct', 0))
    if disc > 0:
        text = f'🔥 <b>Aksiya: -{disc}% chegirma!</b> (Oldingi narx: <s>{int(s["premium_price_uzs"]):,} so‘m</s>)\n\n' + text
    await call.message.edit_text(text, reply_markup=premium_keyboard(lang))


@router.callback_query(F.data == "menu:referral")
async def cb_referral(call: CallbackQuery, bot: Bot) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    me = await bot.get_me()
    link = f"https://t.me/{me.username}?start=ref_{user['id']}"
    text = t(
        lang,
        "referral_text",
        link=link,
        bonus=int(storage.settings["referral_bonus_tokens"]),
        pct=int(storage.settings["referral_commission_pct"]),
        refs=int(user.get("referrals_count", 0)),
        cash=int(user.get("cash_uzs", 0)),
    )
    await call.answer()
    await call.message.edit_text(text, reply_markup=back_home_keyboard(lang))


@router.callback_query(F.data == "menu:support")
async def cb_support(call: CallbackQuery) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    s = storage.settings
    await call.answer()
    await call.message.edit_text(
        t(lang, "support_text", tg=s["admin_tg"], ig=s["admin_ig"]),
        reply_markup=back_home_keyboard(lang),
    )


@router.callback_query(F.data == "menu:groups")
async def cb_groups(call: CallbackQuery) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    groups = user.get("groups", [])
    limit = _group_limit(user)
    await call.answer()
    if not groups:
        await call.message.edit_text(t(lang, "groups_empty"), reply_markup=groups_keyboard(lang, []))
        return
    items = "\n".join(
        f"{i + 1}. <b>{g['title']}</b> (<code>{g.get('username') or g['chat_id']}</code>)"
        for i, g in enumerate(groups)
    )
    await call.message.edit_text(
        t(lang, "groups_list", count=len(groups), limit=limit, items=items),
        reply_markup=groups_keyboard(lang, groups),
    )


@router.callback_query(F.data == "groups:add")
async def cb_groups_add(call: CallbackQuery, state: FSMContext) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    limit = _group_limit(user)
    if len(user.get("groups", [])) >= limit:
        await call.answer(
            t(
                lang,
                "group_limit_reached",
                limit=limit,
                prem_limit=int(storage.settings["premium_group_limit"]),
            ),
            show_alert=True,
        )
        return
    await state.set_state(GroupState.waiting_group)
    await call.answer()
    await call.message.answer(t(lang, "ask_group"))


@router.message(GroupState.waiting_group)
async def msg_group_input(message: Message, state: FSMContext, bot: Bot) -> None:
    user, _ = storage.ensure_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    lang = user.get("lang", "uz")
    raw = (message.text or "").strip()
    target = int(raw) if raw.lstrip("-").isdigit() else raw
    try:
        chat = await bot.get_chat(target)
        me = await bot.get_me()
        member = await bot.get_chat_member(chat.id, me.id)
        if member.status not in ("administrator", "creator"):
            raise ValueError("Bot admin emas")
    except Exception:
        await message.answer(t(lang, "group_err"))
        return

    groups = user.setdefault("groups", [])
    if any(g["chat_id"] == chat.id for g in groups):
        await state.clear()
        await message.answer(t(lang, "group_added", title=chat.title or str(chat.id)), reply_markup=back_home_keyboard(lang))
        return

    groups.append(
        {
            "chat_id": chat.id,
            "title": chat.title or str(chat.id),
            "username": f"@{chat.username}" if chat.username else "",
        }
    )
    await storage.save(bot)
    await state.clear()
    await message.answer(t(lang, "group_added", title=chat.title or str(chat.id)), reply_markup=back_home_keyboard(lang))


@router.callback_query(F.data.startswith("groups:del:"))
async def cb_groups_del(call: CallbackQuery, bot: Bot) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    idx = int(call.data.split(":")[2])
    groups = user.get("groups", [])
    if 0 <= idx < len(groups):
        groups.pop(idx)
        await storage.save(bot)
    await call.answer("🗑 O‘chirildi")
    await cb_groups(call)


@router.callback_query(F.data == "menu:campaign")
async def cb_campaign(call: CallbackQuery) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    groups = user.get("groups", [])
    await call.answer()
    if not groups:
        await call.message.edit_text(t(lang, "no_groups_for_camp"), reply_markup=back_home_keyboard(lang))
        return
    await call.message.edit_text(
        t(lang, "ask_camp_name") if len(groups) == 1 else "🔗 Qaysi guruh uchun kampaniya yaratamiz?",
        reply_markup=pick_group_for_campaign_keyboard(lang, groups),
    )


@router.callback_query(F.data.startswith("camp:group:"))
async def cb_camp_group(call: CallbackQuery, state: FSMContext) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    idx = int(call.data.split(":")[2])
    groups = user.get("groups", [])
    if not (0 <= idx < len(groups)):
        await call.answer("Guruh topilmadi", show_alert=True)
        return
    await state.update_data(group=groups[idx])
    await state.set_state(CampaignState.waiting_name)
    await call.answer()
    await call.message.answer(t(lang, "ask_camp_name"))


@router.message(CampaignState.waiting_name)
async def msg_camp_name(message: Message, state: FSMContext) -> None:
    user, _ = storage.ensure_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    lang = user.get("lang", "uz")
    name = (message.text or "").strip()[:50]
    if not name:
        await message.answer(t(lang, "ask_camp_name"))
        return
    await state.update_data(name=name)
    await state.set_state(CampaignState.waiting_sources)
    await message.answer(t(lang, "ask_camp_sources"))


@router.message(CampaignState.waiting_sources)
async def msg_camp_sources(message: Message, state: FSMContext, bot: Bot) -> None:
    user, _ = storage.ensure_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    lang = user.get("lang", "uz")
    data = await state.get_data()
    group = data["group"]
    name = data["name"]
    raw = (message.text or "").strip()
    sources = [] if raw == "-" else [x.strip() for x in raw.split(",") if x.strip()][:10]

    try:
        invite = await bot.create_chat_invite_link(
            chat_id=group["chat_id"],
            name=name[:32],
        )
        link = invite.invite_link
    except Exception:
        await state.clear()
        await message.answer(t(lang, "group_err"), reply_markup=back_home_keyboard(lang))
        return

    storage.create_campaign(
        user_id=user["id"],
        chat_id=group["chat_id"],
        chat_title=group["title"],
        name=name,
        invite_link=link,
        source_labels=sources,
    )
    await storage.save(bot)
    await state.clear()
    await message.answer(
        t(
            lang,
            "camp_created",
            name=name,
            title=group["title"],
            link=link,
            sources=", ".join(sources) if sources else "—",
        ),
        reply_markup=back_home_keyboard(lang),
    )


@router.callback_query(F.data == "menu:promo")
async def cb_promo(call: CallbackQuery, state: FSMContext) -> None:
    user, _ = storage.ensure_user(call.from_user.id, call.from_user.username, call.from_user.full_name)
    lang = user.get("lang", "uz")
    reason = _blocked_reason(user, call.from_user.id)
    if reason:
        await call.answer(reason, show_alert=True)
        return
    await state.set_state(PromoState.waiting_code)
    await call.answer()
    await call.message.answer(t(lang, "ask_promo"))


@router.message(PromoState.waiting_code)
async def msg_promo_code(message: Message, state: FSMContext, bot: Bot) -> None:
    user, _ = storage.ensure_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    lang = user.get("lang", "uz")
    code = (message.text or "").strip().upper()
    await state.clear()
    promo = storage.data.setdefault("promos", {}).get(code)
    if (
        not promo
        or message.from_user.id in promo.get("used_by", [])
        or len(promo.get("used_by", [])) >= int(promo.get("max_uses", 0))
    ):
        await message.answer(t(lang, "promo_bad"), reply_markup=back_home_keyboard(lang))
        return
    bonus = int(promo["tokens"])
    promo.setdefault("used_by", []).append(message.from_user.id)
    user["tokens"] = int(user.get("tokens", 0)) + bonus
    await storage.save(bot)
    await message.answer(t(lang, "promo_ok", tokens=bonus), reply_markup=back_home_keyboard(lang))


@router.chat_member()
async def on_chat_member(event: ChatMemberUpdated, bot: Bot) -> None:
    """Rasmiy invite link orqali guruhga qo'shilgan foydalanuvchilarni hisoblash."""
    if not event.invite_link:
        return
    if event.new_chat_member.status not in ("member", "restricted"):
        return
    old_status = event.old_chat_member.status
    if old_status in ("member", "administrator", "creator"):
        return
    link = event.invite_link.invite_link
    changed = False
    for camp in storage.data["campaigns"].values():
        if camp.get("invite_link") == link:
            camp["joins"] = int(camp.get("joins", 0)) + 1
            changed = True
            owner = storage.get_user(int(camp["user_id"]))
            if owner and not storage.is_premium(owner) and int(owner.get("tokens", 0)) > 0:
                owner["tokens"] = int(owner["tokens"]) - 1
            break
    if changed:
        await storage.save(bot)
