"""Posik ovozi (ixtiyoriy). ElevenLabs kaliti bo'lmasa — ovozsiz, faqat subtitr bilan chiqadi.

Avvalgi ssenariylarda Posik ovozi Aisha'da yozilgan edi: Aisha API'si ulansa, shu yerga
`aisha()` funksiyasini qo'shib, `gapir()` ichida tanlash kifoya."""
import logging
from pathlib import Path

import httpx

from . import sozlamalar as S

log = logging.getLogger("ovoz")


def gapir(matn: str, chiqish: Path) -> Path | None:
    if not matn.strip():
        return None
    if not (S.ELEVENLABS_API_KEY and S.ELEVENLABS_VOICE_ID):
        return None
    r = httpx.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{S.ELEVENLABS_VOICE_ID}",
        params={"output_format": "mp3_44100_128"},
        headers={"xi-api-key": S.ELEVENLABS_API_KEY},
        json={"text": matn, "model_id": S.ELEVENLABS_MODEL},
        timeout=120,
    )
    if r.status_code != 200:
        log.warning("Ovoz chiqmadi (%s): %s — ovozsiz davom etamiz", r.status_code, r.text[:200])
        return None
    chiqish.write_bytes(r.content)
    return chiqish
