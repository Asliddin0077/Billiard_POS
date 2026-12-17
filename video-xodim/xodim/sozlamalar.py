"""Barcha sozlamalar .env dan o'qiladi. Kalitlar hech qachon kodga yozilmaydi."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

ILDIZ = Path(__file__).resolve().parent.parent
ASSETS = ILDIZ / "assets"
POSIK_DIR = ASSETS / "posik"
ISH_PAPKA = Path(os.getenv("ISH_PAPKA", ILDIZ / "ish"))  # vaqtinchalik kliplar va tayyor videolar
ISH_PAPKA.mkdir(parents=True, exist_ok=True)


def _bool(nom: str, standart: bool = False) -> bool:
    v = os.getenv(nom)
    return standart if v is None else v.strip().lower() in ("1", "true", "ha", "yes")


# --- Ssenariy ---
# Qaysi seriya ishlaydi: ssenariylar.json dagi kalit (masalan "posik-klub", "30-kun", "erkin").
# Bo'sh bo'lsa — xodim faqat "sinov" rejimida ishlaydi, Instagram'ga hech narsa joylamaydi.
SERIYA = os.getenv("SERIYA", "").strip()

# --- Jadval (Toshkent vaqti) ---
JOYLASH_VAQTLARI = [t.strip() for t in os.getenv("JOYLASH_VAQTLARI", "12:30,20:00").split(",") if t.strip()]
TAYYORLASH_OLDIN_DAQIQA = int(os.getenv("TAYYORLASH_OLDIN_DAQIQA", "120"))  # joylashdan necha daqiqa oldin video yasaladi
AVTO_JOYLASH = _bool("AVTO_JOYLASH", False)  # False: avval Telegram'da tasdiqlaysiz

# --- Claude (ssenarist) ---
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "claude-opus-5-5")
CLAUDE_EFFORT = os.getenv("CLAUDE_EFFORT", "medium")

# --- Google (Nano Banana rasm + Veo video) ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
RASM_MODEL = os.getenv("RASM_MODEL", "gemini-2.5-flash-image")
VEO_MODEL = os.getenv("VEO_MODEL", "veo-3.1-fast-generate-preview")
VEO_SIFAT = os.getenv("VEO_SIFAT", "720p")

# --- Ovoz (ixtiyoriy) ---
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID")
ELEVENLABS_MODEL = os.getenv("ELEVENLABS_MODEL", "eleven_v3")

# --- Instagram ---
IG_USER_ID = os.getenv("IG_USER_ID")
IG_ACCESS_TOKEN = os.getenv("IG_ACCESS_TOKEN")
IG_GRAPH_URL = os.getenv("IG_GRAPH_URL", "https://graph.instagram.com/v23.0")

# --- Supabase (video ochiq havola + holat jadvali) ---
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_KEY")
SUPABASE_BUCKET = os.getenv("SUPABASE_BUCKET", "reels")

# --- Telegram (tasdiqlash uchun ALOHIDA bot — Posik botining tokeni emas) ---
TG_BOT_TOKEN = os.getenv("VIDEO_BOT_TOKEN")
TG_ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")
