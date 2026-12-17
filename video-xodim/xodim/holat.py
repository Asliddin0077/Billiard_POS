"""Qaysi epizod chiqqanini eslab qolish. Supabase bo'lsa — `video_posts` jadvali,
bo'lmasa — ish/holat.json (faqat lokal sinov uchun: Railway qayta ishga tushsa o'chib ketadi)."""
import json
from datetime import datetime, timezone

import httpx

from . import sozlamalar as S

_JSON = S.ISH_PAPKA / "holat.json"
# Shu holatdagi epizod qayta tanlanmaydi. "bekor" / "xato" / "muddati_otdi" bo'lsa — keyinroq qayta yasaladi.
BAND_HOLATLAR = ("tayyorlanmoqda", "tasdiq_kutilmoqda", "tasdiqlandi", "joylandi")


def _sb_headers() -> dict:
    return {
        "apikey": S.SUPABASE_SERVICE_KEY,
        "Authorization": f"Bearer {S.SUPABASE_SERVICE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=representation",
    }


def _sb() -> bool:
    return bool(S.SUPABASE_URL and S.SUPABASE_SERVICE_KEY)


def _lokal() -> list[dict]:
    return json.loads(_JSON.read_text(encoding="utf-8")) if _JSON.exists() else []


def yozuvlar(seriya: str) -> list[dict]:
    if _sb():
        r = httpx.get(f"{S.SUPABASE_URL}/rest/v1/video_posts",
                      params={"seriya": f"eq.{seriya}", "select": "*", "order": "created_at.asc"},
                      headers=_sb_headers(), timeout=20)
        r.raise_for_status()
        return r.json()
    return [y for y in _lokal() if y["seriya"] == seriya]


def keyingi_epizod(seriya: str, epizodlar: list[dict]) -> dict | None:
    """Hali joylanmagan (yoki bekor qilinmagan) birinchi epizod."""
    band = {y["epizod"] for y in yozuvlar(seriya) if y["holat"] in BAND_HOLATLAR}
    for e in epizodlar:
        if e["n"] not in band:
            return e
    return None


def saqlash(yozuv: dict) -> dict:
    yozuv = {**yozuv, "updated_at": datetime.now(timezone.utc).isoformat()}
    if _sb():
        if yozuv.get("id"):
            r = httpx.patch(f"{S.SUPABASE_URL}/rest/v1/video_posts", params={"id": f"eq.{yozuv['id']}"},
                            json={k: v for k, v in yozuv.items() if k != "id"}, headers=_sb_headers(), timeout=20)
        else:
            r = httpx.post(f"{S.SUPABASE_URL}/rest/v1/video_posts", json=yozuv, headers=_sb_headers(), timeout=20)
        r.raise_for_status()
        return r.json()[0]
    hammasi = _lokal()
    if yozuv.get("id"):
        hammasi = [yozuv if y["id"] == yozuv["id"] else y for y in hammasi]
    else:
        yozuv["id"] = len(hammasi) + 1
        yozuv["created_at"] = yozuv["updated_at"]
        hammasi.append(yozuv)
    _JSON.write_text(json.dumps(hammasi, ensure_ascii=False, indent=2), encoding="utf-8")
    return yozuv
