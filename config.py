import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN topilmadi! .env faylini yoki Render Environment Variables ni tekshiring.")

_raw_admins = os.getenv("ADMIN_IDS", "")
ADMIN_IDS: list[int] = [
    int(x.strip()) for x in _raw_admins.split(",") if x.strip().lstrip("-").isdigit()
]

_raw_storage = os.getenv("STORAGE_CHAT_ID", "").strip()
STORAGE_CHAT_ID: int | None = int(_raw_storage) if _raw_storage.lstrip("-").isdigit() else None

PORT = int(os.getenv("PORT", "10000"))
DATA_FILE = os.getenv("DATA_FILE", "bot_data.json")
