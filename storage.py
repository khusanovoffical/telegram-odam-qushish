import asyncio
import json
import os
import time
from datetime import datetime, timezone, timedelta
from typing import Any

from aiogram import Bot
from aiogram.types import FSInputFile

from config import DATA_FILE, STORAGE_CHAT_ID

UZ_TZ = timezone(timedelta(hours=5))

DEFAULT_SETTINGS: dict[str, Any] = {
    "premium_price_uzs": 10000,
    "premium_discount_pct": 0,       # Aksiya/chegirma foizi (0..90%)
    "premium_days": 30,
    "token_price_uzs": 250,          # 1 token narxi (admin o'zgartira oladi)
    "free_start_tokens": 40,         # Yangi foydalanuvchiga beriladigan bepul token
    "referral_bonus_tokens": 10,     # Har bir tasdiqlangan referal uchun token
    "referral_commission_pct": 10,   # Referal to'lov qilganda beriladigan foiz (%)
    "free_group_limit": 1,           # Oddiy user ulay oladigan guruhlar soni
    "premium_group_limit": 5,        # Premium user ulay oladigan guruhlar soni
    "maintenance_mode": False,       # Texnik ishlar rejimi
    "card_number": "8600 0000 0000 0000",
    "card_holder": "ADMIN ISM FAMILIYA",
    "admin_tg": "@admin_username",
    "admin_ig": "@admin_instagram",
    "required_channels": [],         # [{"chat_id": "@kanal", "title": "Kanal nomi", "url": "https://t.me/kanal"}]
    "premium_perks_uz": (
        "• Cheksiz kampaniya va taklif havolalari\n"
        "• 5 tagacha guruhni bir vaqtda boshqarish\n"
        "• Batafsil statistika va konversiya hisoboti\n"
        "• Ustuvor qo‘llab-quvvatlash\n"
        "• Reklamasiz qulay interfeys"
    ),
    "premium_perks_ru": (
        "• Безлимитные кампании и пригласительные ссылки\n"
        "• Управление до 5 групп одновременно\n"
        "• Подробная статистика и отчёты\n"
        "• Приоритетная поддержка\n"
        "• Удобный интерфейс без рекламы"
    ),
    "premium_perks_en": (
        "• Unlimited campaigns & invite links\n"
        "• Manage up to 5 groups simultaneously\n"
        "• Detailed analytics & conversion reports\n"
        "• Priority support\n"
        "• Clean ad-free experience"
    ),
}


def now_uz_str() -> str:
    return datetime.now(UZ_TZ).strftime("%Y-%m-%d %H:%M:%S (UTC+5)")


class Storage:
    def __init__(self) -> None:
        self._lock = asyncio.Lock()
        self.data: dict[str, Any] = {
            "settings": dict(DEFAULT_SETTINGS),
            "users": {},
            "payments": {},
            "campaigns": {},
            "promos": {},        # {"CODE": {"tokens": 20, "max_uses": 50, "used_by": [uid, ...]}}
            "counters": {"payment_id": 1, "campaign_id": 1},
        }
        self._pinned_msg_id: int | None = None

    async def load(self, bot: Bot) -> None:
        loaded = False
        if STORAGE_CHAT_ID:
            try:
                chat = await bot.get_chat(STORAGE_CHAT_ID)
                if chat.pinned_message and chat.pinned_message.document:
                    doc = chat.pinned_message.document
                    if doc.file_name and doc.file_name.endswith(".json"):
                        file = await bot.get_file(doc.file_id)
                        await bot.download_file(file.file_path, destination=DATA_FILE)
                        self._pinned_msg_id = chat.pinned_message.message_id
                        loaded = True
            except Exception as e:
                print(f"[STORAGE] Telegram baza kanalidan yuklashda xato: {e}")

        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    raw = json.load(f)
                self._merge_defaults(raw)
                loaded = True
            except Exception as e:
                print(f"[STORAGE] Lokal {DATA_FILE} o'qishda xato: {e}")

        if not loaded:
            await self.save(bot)

    def _merge_defaults(self, raw: dict[str, Any]) -> None:
        settings = dict(DEFAULT_SETTINGS)
        settings.update(raw.get("settings", {}))
        self.data["settings"] = settings
        self.data["users"] = raw.get("users", {})
        self.data["payments"] = raw.get("payments", {})
        self.data["campaigns"] = raw.get("campaigns", {})
        self.data["promos"] = raw.get("promos", {})
        counters = {"payment_id": 1, "campaign_id": 1}
        counters.update(raw.get("counters", {}))
        self.data["counters"] = counters

    async def save(self, bot: Bot | None = None) -> None:
        async with self._lock:
            tmp = DATA_FILE + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False, indent=2)
            os.replace(tmp, DATA_FILE)

            if bot and STORAGE_CHAT_ID:
                try:
                    msg = await bot.send_document(
                        chat_id=STORAGE_CHAT_ID,
                        document=FSInputFile(DATA_FILE, filename="bot_data.json"),
                        caption=f"💾 Baza yangilandi: {now_uz_str()}\n👥 Foydalanuvchilar: {len(self.data['users'])}",
                        disable_notification=True,
                    )
                    try:
                        await bot.pin_chat_message(
                            chat_id=STORAGE_CHAT_ID,
                            message_id=msg.message_id,
                            disable_notification=True,
                        )
                    except Exception:
                        pass
                    self._pinned_msg_id = msg.message_id
                except Exception as e:
                    print(f"[STORAGE] Telegram baza kanaliga saqlashda xato: {e}")

    @property
    def settings(self) -> dict[str, Any]:
        return self.data["settings"]

    def effective_premium_price(self) -> int:
        base = int(self.settings.get("premium_price_uzs", 10000))
        disc = max(0, min(95, int(self.settings.get("premium_discount_pct", 0))))
        return int(round(base * (100 - disc) / 100))

    def get_user(self, user_id: int) -> dict[str, Any] | None:
        return self.data["users"].get(str(user_id))

    def ensure_user(
        self,
        user_id: int,
        username: str | None = None,
        full_name: str = "",
        referrer_id: int | None = None,
    ) -> tuple[dict[str, Any], bool]:
        uid = str(user_id)
        is_new = uid not in self.data["users"]
        if is_new:
            self.data["users"][uid] = {
                "id": user_id,
                "username": username or "",
                "full_name": full_name,
                "lang": "uz",
                "lang_selected": False,
                "tokens": int(self.settings["free_start_tokens"]),
                "cash_uzs": 0,
                "premium_until": 0,
                "banned": False,
                "referrer_id": referrer_id if referrer_id and referrer_id != user_id else None,
                "referral_rewarded": False,
                "referrals_count": 0,
                "groups": [],
                "joined_at": int(time.time()),
                "joined_at_str": now_uz_str(),
            }
        else:
            u = self.data["users"][uid]
            if username is not None:
                u["username"] = username
            if full_name:
                u["full_name"] = full_name
            u.setdefault("banned", False)
        return self.data["users"][uid], is_new

    def is_premium(self, user: dict[str, Any]) -> bool:
        return float(user.get("premium_until", 0)) > time.time()

    def premium_until_str(self, user: dict[str, Any]) -> str:
        ts = float(user.get("premium_until", 0))
        if ts <= time.time():
            return "—"
        return datetime.fromtimestamp(ts, tz=UZ_TZ).strftime("%Y-%m-%d %H:%M (UTC+5)")

    def add_premium_days(self, user_id: int, days: int) -> str:
        u = self.data["users"][str(user_id)]
        if days == 0:
            u["premium_until"] = 0
            return "—"
        base = max(float(u.get("premium_until", 0)), time.time())
        new_ts = base + days * 86400
        u["premium_until"] = int(max(0, new_ts))
        return self.premium_until_str(u)

    def create_payment(
        self,
        user_id: int,
        payment_type: str,
        file_id: str,
        file_kind: str,
        caption: str = "",
        amount_uzs: int = 0,
    ) -> dict[str, Any]:
        pid = str(self.data["counters"]["payment_id"])
        self.data["counters"]["payment_id"] += 1
        payment = {
            "id": pid,
            "user_id": user_id,
            "type": payment_type,
            "file_id": file_id,
            "file_kind": file_kind,
            "caption": caption,
            "amount_uzs": amount_uzs,
            "status": "pending",
            "admin_note": "",
            "created_at": now_uz_str(),
            "created_ts": int(time.time()),
        }
        self.data["payments"][pid] = payment
        return payment

    def create_campaign(
        self,
        user_id: int,
        chat_id: int,
        chat_title: str,
        name: str,
        invite_link: str,
        source_labels: list[str],
    ) -> dict[str, Any]:
        cid = str(self.data["counters"]["campaign_id"])
        self.data["counters"]["campaign_id"] += 1
        camp = {
            "id": cid,
            "user_id": user_id,
            "chat_id": chat_id,
            "chat_title": chat_title,
            "name": name,
            "invite_link": invite_link,
            "source_labels": source_labels,
            "joins": 0,
            "created_at": now_uz_str(),
        }
        self.data["campaigns"][cid] = camp
        return camp


storage = Storage()
