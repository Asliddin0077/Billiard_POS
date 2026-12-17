"""AI ssenarist: epizod g'oyasidan aniq kadrma-kadr ssenariy yozadi (Claude API)."""
import json
import logging

import anthropic
from pydantic import BaseModel, Field, ValidationError

from . import sozlamalar as S
from .brend import BREND_FAKTLAR, POSIK_TASHQI_KORINISHI, POZALAR

log = logging.getLogger("ssenarist")


class Sahna(BaseModel):
    davomiylik: int = Field(ge=4, le=8)
    kadr: str        # boshlang'ich kadr uchun rasm prompti (inglizcha)
    harakat: str     # Veo uchun harakat/kamera prompti (inglizcha)
    poza: str        # happy | idle | point | wave
    posik_gapi: str  # o'zbekcha, Posik aytadigan gap ("" bo'lishi mumkin)
    ekran_matni: str  # 2–5 so'z, subtitr/yozuv


class Ssenariy(BaseModel):
    sarlavha: str
    hook: str         # birinchi 2 soniyadagi katta yozuv
    sahnalar: list[Sahna] = Field(min_length=2, max_length=3)
    caption: str
    heshteglar: list[str]
    izoh_savoli: str  # izohlarni ko'paytirish uchun savol


SXEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["sarlavha", "hook", "sahnalar", "caption", "heshteglar", "izoh_savoli"],
    "properties": {
        "sarlavha": {"type": "string"},
        "hook": {"type": "string"},
        "sahnalar": {
            "type": "array",
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["davomiylik", "kadr", "harakat", "poza", "posik_gapi", "ekran_matni"],
                "properties": {
                    "davomiylik": {"type": "integer"},
                    "kadr": {"type": "string"},
                    "harakat": {"type": "string"},
                    "poza": {"type": "string", "enum": list(POZALAR)},
                    "posik_gapi": {"type": "string"},
                    "ekran_matni": {"type": "string"},
                },
            },
        },
        "caption": {"type": "string"},
        "heshteglar": {"type": "array", "items": {"type": "string"}},
        "izoh_savoli": {"type": "string"},
    },
}

TIZIM = f"""Sen Billiard POS Instagram sahifasining ssenaristisan. Har kuni 15–24 soniyalik vertikal Reels
ssenariysini yozasan. Video to'liq AI bilan yasaladi: har sahna uchun avval boshlang'ich kadr rasmi
(Nano Banana), keyin 8 soniyagacha harakatli video (Veo) chiqariladi, oxiriga montajda
"3 kun tekin — billiardpos.uz" yakuniy kadri o'zi qo'shiladi (uni sahna qilib yozma).

{BREND_FAKTLAR}

QAHRAMON (har bir "kadr" va "harakat" promptida shu tavsifni qisqa takrorla):
{POSIK_TASHQI_KORINISHI}

QOIDALAR:
- 2 yoki 3 sahna, har biri 4–8 soniya, jami 15–24 s.
- 1-sahna — ilgak: birinchi 2 soniyada savol yoki kutilmagan kadr. Salomlashish va logo bilan boshlama.
- Joy: zamonaviy o'zbek bilyard klubi — yashil mato, lampalar, sharlar, kassa, bar. Odamlar yuzi ko'rinmaydi
  (faqat qo'l yoki orqa fon xira siluet). Ekranda o'qiladigan yozuv/logo/telefon ekrani matni chizilmasin.
- "kadr" va "harakat" inglizcha, aniq: sahna, kamera (static tripod, slow push-in...), yorug'lik, 9:16.
- "posik_gapi" o'zbekcha, sahna davomiyligidan oshmasin: 1 soniya ≈ 2 so'z. Raqamni so'z bilan yoz.
- "ekran_matni" 2–5 so'z, o'zbek lotin (o', g', sh, ch) xatosiz.
- caption: ilgak + 2–3 qator foyda + CTA ("3 kun tekin — profil'dagi havola"), 3–6 heshteg alohida.
- Epizod g'oyasidagi hook va Posik gapini saqla, faqat videoga moslab silliqla.
"""


def yoz(epizod: dict, seriya_formati: str, rubrika: str | None = None) -> Ssenariy:
    client = anthropic.Anthropic()
    vazifa = (f"Seriya formati: {seriya_formati}\n"
              f"Epizod: {json.dumps(epizod, ensure_ascii=False)}\n")
    if rubrika:
        vazifa += f"Bugungi rubrika: {rubrika}. O'zing yangi mavzu top (avvalgilarni takrorlama).\n"
    vazifa += "Shu epizod uchun ssenariy yoz."

    for urinish in range(2):
        resp = client.beta.messages.create(
            model=S.CLAUDE_MODEL,
            max_tokens=16000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": S.CLAUDE_EFFORT, "format": {"type": "json_schema", "schema": SXEMA}},
            system=TIZIM,
            messages=[{"role": "user", "content": vazifa}],
        )
        if resp.stop_reason == "refusal":
            raise RuntimeError(f"Claude ssenariyni rad etdi: {resp.stop_details}")
        if resp.stop_reason == "max_tokens":
            log.warning("Ssenariy max_tokens'da kesildi, qayta urinaman")
            continue
        matn = "".join(b.text for b in resp.content if b.type == "text")
        try:
            return Ssenariy.model_validate_json(matn)
        except ValidationError as e:
            log.warning("Ssenariy sxemaga mos emas (%s), qayta urinaman", e)
    raise RuntimeError("Ssenariy 2 urinishda ham chiqmadi")
