"""Instagram Reels joylash (Instagram Graph API).

Instagram videoni o'zi ochiq havoladan yuklab oladi, shuning uchun avval video
Supabase Storage'dagi ochiq bucket'ga qo'yiladi."""
import logging
import time
from pathlib import Path

import httpx

from . import sozlamalar as S

log = logging.getLogger("instagram")


def ochiq_havola(video: Path, nom: str) -> str:
    if not (S.SUPABASE_URL and S.SUPABASE_SERVICE_KEY):
        raise RuntimeError("Video havolasi uchun SUPABASE_URL va SUPABASE_SERVICE_KEY kerak")
    yol = f"{S.SUPABASE_BUCKET}/{nom}"
    r = httpx.post(f"{S.SUPABASE_URL}/storage/v1/object/{yol}", content=video.read_bytes(), timeout=300,
                   headers={"Authorization": f"Bearer {S.SUPABASE_SERVICE_KEY}", "apikey": S.SUPABASE_SERVICE_KEY,
                            "Content-Type": "video/mp4", "x-upsert": "true"})
    r.raise_for_status()
    return f"{S.SUPABASE_URL}/storage/v1/object/public/{yol}"


def reels_joylash(video_url: str, caption: str) -> str:
    if not (S.IG_USER_ID and S.IG_ACCESS_TOKEN):
        raise RuntimeError("IG_USER_ID va IG_ACCESS_TOKEN kerak")
    base, tok = S.IG_GRAPH_URL, {"access_token": S.IG_ACCESS_TOKEN}
    with httpx.Client(timeout=60) as c:
        r = c.post(f"{base}/{S.IG_USER_ID}/media", data={**tok, "media_type": "REELS", "video_url": video_url,
                                                         "caption": caption, "share_to_feed": "true"})
        r.raise_for_status()
        konteyner = r.json()["id"]
        for _ in range(60):  # ~10 daqiqa
            time.sleep(10)
            h = c.get(f"{base}/{konteyner}", params={**tok, "fields": "status_code,status"}).json()
            if h.get("status_code") == "FINISHED":
                break
            if h.get("status_code") == "ERROR":
                raise RuntimeError(f"Instagram videoni qabul qilmadi: {h}")
        else:
            raise TimeoutError("Instagram videoni 10 daqiqada qayta ishlamadi")
        r = c.post(f"{base}/{S.IG_USER_ID}/media_publish", data={**tok, "creation_id": konteyner})
        r.raise_for_status()
        media_id = r.json()["id"]
        log.info("Reels joylandi: %s", media_id)
        return media_id
