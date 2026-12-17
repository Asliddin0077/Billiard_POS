"""Tasdiqlash: tayyor video admin'ga Telegram'da keladi — ✅ Joylash / ❌ Bekor.

Posik botining tokenidan FOYDALANMANG: ikkita dastur bitta botni polling qilsa, xabarlar
o'g'irlanadi. @BotFather'dan alohida kichik bot oching (masalan @billiardpos_video_bot)."""
import json
import logging
from pathlib import Path

import httpx

from . import sozlamalar as S

log = logging.getLogger("telegram")
_offset = 0


def _api(metod: str) -> str:
    return f"https://api.telegram.org/bot{S.TG_BOT_TOKEN}/{metod}"


def ulangan() -> bool:
    return bool(S.TG_BOT_TOKEN and S.TG_ADMIN_CHAT_ID)


def xabar(matn: str) -> None:
    if ulangan():
        httpx.post(_api("sendMessage"), data={"chat_id": S.TG_ADMIN_CHAT_ID, "text": matn}, timeout=30)


def tasdiqqa_yubor(video: Path, izoh: str, yozuv_id) -> None:
    tugmalar = {"inline_keyboard": [[{"text": "✅ Joylash", "callback_data": f"ok:{yozuv_id}"},
                                      {"text": "❌ Bekor", "callback_data": f"no:{yozuv_id}"}]]}
    with video.open("rb") as f:
        r = httpx.post(_api("sendVideo"), timeout=300, files={"video": (video.name, f, "video/mp4")},
                       data={"chat_id": S.TG_ADMIN_CHAT_ID, "caption": izoh[:1000], "supports_streaming": "true",
                             "reply_markup": json.dumps(tugmalar)})
    if r.status_code != 200:
        log.error("Telegram'ga video ketmadi: %s", r.text[:300])


def javoblar() -> dict:
    """Yangi tugma bosishlarni o'qiydi: {yozuv_id: "ok"|"no"}."""
    global _offset
    if not ulangan():
        return {}
    r = httpx.get(_api("getUpdates"), params={"offset": _offset, "timeout": 0,
                                              "allowed_updates": json.dumps(["callback_query"])}, timeout=30)
    natija = {}
    for u in r.json().get("result", []):
        _offset = u["update_id"] + 1
        cb = u.get("callback_query")
        if not cb or str(cb["from"]["id"]) != str(S.TG_ADMIN_CHAT_ID):
            continue
        amal, _, yid = cb.get("data", "").partition(":")
        natija[yid] = amal
        httpx.post(_api("answerCallbackQuery"), timeout=30,
                   data={"callback_query_id": cb["id"], "text": "Joylanadi ✅" if amal == "ok" else "Bekor qilindi"})
    return natija
