"""Google Flow rejimi: kliplar Flow'da (bepul kunlik 50 kredit) yasaladi, montaj shu yerda.

Nega Flow: personaj ("Posik") Flow'da bir marta yaratilgan, uning ko'rinishi va ovozi (Puck)
saqlangan. Har klip shu personaj bilan yasalgani uchun yuzi ham, ovozi ham o'zgarmaydi.

Kredit: bitta 8 soniyalik klip (Omni 1.2 Flash, 9:16, x1) = 24 kredit. Kuniga 50 kredit beriladi
(19:50 da yangilanadi) => kuniga bitta video = 2 klip = 48 kredit.

Flow'ning API'si yo'q, shuning uchun ish ikki qadam:
  1) python -m xodim flow-reja            -> ish/<papka>/flow-reja.json + flow-promptlar.txt
     Promptlarni Flow loyihasidagi agent oynasiga bittadan yuborasiz (yoki Claude Chrome orqali yuboradi).
  2) python -m xodim flow-montaj <papka> klip1.mp4 klip2.mp4
     -> hook, subtitr va "3 kun tekin — billiardpos.uz" yakuniy kadri bilan tayyor.mp4
"""
import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import holat, montaj
from . import sozlamalar as S
from .ssenarist import Sahna

log = logging.getLogger("flow")
TZ = timezone(timedelta(hours=5))

FLOW_LOYIHA = "https://flow.google.com/project/562dec76-f2ba-4d31-9f9c-953f752ff2fe"
KLIP_KREDIT = 24
KUNLIK_KREDIT = 50
CTA_GAP = "Uch kun tekin sinab ko'ring!"

_QAT_IY = ("with the character Posik (use its saved look and the Puck voice, do not change them)")
_OXIRI = "No on-screen text, no logos, no people. Only one video, x1, no extra images."
_JOY = "a cozy, warmly lit billiard club at night, green felt tables, racked balls, soft lamps"


def _prompt(harakat: str, gap: str, kamera: str) -> str:
    return (f"Make ONE 8-second vertical 9:16 video {_QAT_IY}. Scene: {_JOY}. {harakat} "
            f"Posik says in Uzbek, clearly and cheerfully: \"{gap}\" {kamera} {_OXIRI}")


def reja(epizod: dict, seriya: str) -> dict:
    """Epizoddan 2 klipli Flow rejasi: 1-klip muammo + Posik gapi, 2-klip yechim + CTA."""
    gap1 = epizod.get("posik") or "Salom! Men Posik, klubingiz yordamchisi!"
    mavzu = epizod.get("mavzu", "")
    kliplar = [
        {"prompt": _prompt(f"Posik appears in the club and reacts to this situation: {mavzu}. "
                           "He looks at the camera with a lively, expressive face.",
                           gap1.replace(" —", ",").replace("—", ","), "Slow camera push-in."),
         "ekran_matni": gap1},
        {"prompt": _prompt("Posik hops onto the edge of the billiard table next to the balls, taps a ball "
                           "with his paw, then turns to the camera and smiles.",
                           f"Stol vaqti, bar, qarzlar, hammasini men eslab qolaman. {CTA_GAP}",
                           "Static camera, warm lamp light."),
         "ekran_matni": "3 kun tekin — billiardpos.uz"},
    ]
    return {"seriya": seriya, "epizod": epizod["n"], "nomi": epizod.get("nomi", ""),
            "hook": epizod.get("hook", ""), "kliplar": kliplar,
            "caption": (f"{epizod.get('hook', '')}\n\nPosik — Billiard POS yordamchisi: stol vaqti, bar, qarz va "
                        f"smenalar bitta ilovada.\n\n3 kun tekin — profildagi havola orqali.\n\n"
                        "#billiard #bilyard #billiardpos #toshkent #biznes"),
            "kredit": KLIP_KREDIT * len(kliplar)}


def reja_yoz(epizod: dict, seriya: str) -> Path:
    r = reja(epizod, seriya)
    papka = S.ISH_PAPKA / f"{seriya}-{epizod['n']}-{datetime.now(TZ):%Y%m%d-%H%M%S}"
    papka.mkdir(parents=True)
    (papka / "flow-reja.json").write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    matn = [f"Flow loyihasi: {FLOW_LOYIHA}",
            f"Epizod {r['epizod']} «{r['nomi']}» — {len(r['kliplar'])} klip × {KLIP_KREDIT} = {r['kredit']} kredit "
            f"(kunlik {KUNLIK_KREDIT})", ""]
    for i, k in enumerate(r["kliplar"], 1):
        matn += [f"--- {i}-klip ---", k["prompt"], ""]
    (papka / "flow-promptlar.txt").write_text("\n".join(matn), encoding="utf-8")
    return papka


def montaj_qil(papka: Path, kliplar: list[Path]) -> Path:
    r = json.loads((papka / "flow-reja.json").read_text(encoding="utf-8"))
    if len(kliplar) != len(r["kliplar"]):
        raise SystemExit(f"Rejada {len(r['kliplar'])} klip bor, {len(kliplar)} ta berildi")
    bolaklar = []
    for i, (fayl, k) in enumerate(zip(kliplar, r["kliplar"]), 1):
        # Flow klipida Posik o'zi gapiradi: tovush to'liq, sahna = butun klip (8 s)
        sahna = Sahna(davomiylik=8, kadr="-", harakat="-", poza="idle", posik_gapi="",
                      ekran_matni=k["ekran_matni"])
        bolaklar.append(montaj.sahna_bolagi(Path(fayl), sahna, r["hook"] if i == 1 else None, None,
                                            papka / f"bolak{i}.mp4", klip_ovozi=1.0))
    bolaklar.append(montaj.yakuniy_kadr(papka / "yakun.mp4"))
    tayyor = montaj.yigish(bolaklar, papka / "tayyor.mp4")
    # epizod band qilinadi: keyingi flow-reja navbatdagi epizodni oladi
    holat.saqlash({"seriya": r["seriya"], "epizod": r["epizod"], "nomi": r["nomi"], "caption": r["caption"],
                   "sana": datetime.now(TZ).strftime("%Y-%m-%d"), "video_url": str(tayyor.resolve()),
                   "holat": "tasdiq_kutilmoqda"})
    log.info("Tayyor: %s", tayyor)
    return tayyor
