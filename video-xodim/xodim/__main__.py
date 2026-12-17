"""AI video xodim — kuniga 1–2 ta Instagram Reels.

  python -m xodim sinov --seriya posik-klub --epizod 1 --soxta   # API'siz, bepul sinov
  python -m xodim sinov --seriya posik-klub --epizod 1           # haqiqiy AI video, joylamaydi
  python -m xodim ishla                                           # jadval bo'yicha doimiy ish (Railway)

Flow rejimi (bepul, Posik personaji bilan — yuzi va ovozi o'zgarmaydi):
  python -m xodim flow-reja [--epizod 6]                          # Flow uchun 2 ta prompt
  python -m xodim flow-montaj ish/<papka> klip1.mp4 klip2.mp4     # Flow kliplaridan tayyor video
"""
import argparse
import json
import logging
import shutil
import time
import traceback
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import flow, holat, instagram, montaj, ovoz, telegram, video
from . import sozlamalar as S
from .ssenarist import Ssenariy, yoz

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s: %(message)s")
log = logging.getLogger("xodim")
TZ = timezone(timedelta(hours=5))  # Toshkent
BANK = json.loads((S.ILDIZ / "ssenariylar.json").read_text(encoding="utf-8"))


def epizod_tanla(seriya: str, n: int | None = None) -> tuple[dict, str, str | None]:
    """(epizod, seriya formati, rubrika) qaytaradi."""
    if seriya not in BANK or seriya.startswith("_"):
        raise SystemExit(f"Seriya topilmadi: {seriya!r}. Bor: {[k for k in BANK if not k.startswith('_')]}")
    s = BANK[seriya]
    if seriya == "erkin":
        n = n or len([y for y in holat.yozuvlar(seriya) if y["holat"] == "joylandi"]) + 1
        rubrika = s["rubrikalar"][(n - 1) % len(s["rubrikalar"])]
        return {"n": n, "nomi": rubrika}, s["format"], rubrika
    if n:
        return next(e for e in s["epizodlar"] if e["n"] == n), s["format"], None
    e = holat.keyingi_epizod(seriya, s["epizodlar"])
    if not e:
        raise RuntimeError(f"'{seriya}' seriyasining hamma epizodlari chiqib bo'ldi — yangi seriya tanlang")
    return e, s["format"], None


def soxta_ssenariy(e: dict) -> Ssenariy:
    return Ssenariy.model_validate({
        "sarlavha": e.get("nomi", "Sinov"), "hook": e.get("hook", "Sinov video"),
        "sahnalar": [
            {"davomiylik": 5, "kadr": "-", "harakat": "-", "poza": "point", "posik_gapi": "", "ekran_matni": e.get("hook", "Muammo")[:40]},
            {"davomiylik": 6, "kadr": "-", "harakat": "-", "poza": "happy", "posik_gapi": e.get("posik", ""), "ekran_matni": e.get("posik", "Posik yechadi")[:60]},
        ],
        "caption": "Sinov caption", "heshteglar": ["#billiard"], "izoh_savoli": "Sizda qanday?"})


def video_yasa(seriya: str, n: int | None = None, soxta: bool = False) -> tuple[dict, Ssenariy, Path]:
    e, fmt, rubrika = epizod_tanla(seriya, n)
    papka = S.ISH_PAPKA / f"{seriya}-{e['n']}-{datetime.now(TZ):%Y%m%d-%H%M%S}"
    papka.mkdir(parents=True)
    log.info("Epizod %s «%s»: ssenariy yozilmoqda", e["n"], e.get("nomi"))
    ss = soxta_ssenariy(e) if soxta else yoz(e, fmt, rubrika)
    (papka / "ssenariy.json").write_text(ss.model_dump_json(indent=2), encoding="utf-8")
    bolaklar = []
    for i, sahna in enumerate(ss.sahnalar, 1):
        log.info("Sahna %s/%s", i, len(ss.sahnalar))
        klip = video.sahna_klipi(sahna, papka, i, soxta)
        tovush = None if soxta else ovoz.gapir(sahna.posik_gapi, papka / f"sahna{i}_ovoz.mp3")
        bolaklar.append(montaj.sahna_bolagi(klip, sahna, ss.hook if i == 1 else None, tovush, papka / f"bolak{i}.mp4"))
    bolaklar.append(montaj.yakuniy_kadr(papka / "yakun.mp4"))
    tayyor = montaj.yigish(bolaklar, papka / "tayyor.mp4")
    log.info("Tayyor: %s", tayyor)
    return e, ss, tayyor


def caption_yasa(ss: Ssenariy) -> str:
    return f"{ss.caption}\n\n{ss.izoh_savoli}\n\n{' '.join(ss.heshteglar)}"


# ---------------- Jadval ----------------
def _slot_vaqti(kun: datetime, slot: str) -> datetime:
    h, m = map(int, slot.split(":"))
    return kun.replace(hour=h, minute=m, second=0, microsecond=0)


def tayyorla(sana: str, slot: str) -> None:
    yozuv = holat.saqlash({"seriya": S.SERIYA, "epizod": 0, "sana": sana, "slot": slot, "holat": "tayyorlanmoqda"})
    try:
        e, ss, fayl = video_yasa(S.SERIYA)
        cap = caption_yasa(ss)
        url = instagram.ochiq_havola(fayl, f"{S.SERIYA}-{e['n']}-{sana}-{slot.replace(':', '')}.mp4")
        yozuv = holat.saqlash({**yozuv, "epizod": e["n"], "nomi": ss.sarlavha, "caption": cap, "video_url": url,
                               "holat": "tasdiqlandi" if S.AVTO_JOYLASH else "tasdiq_kutilmoqda"})
        if S.AVTO_JOYLASH:
            telegram.xabar(f"🎬 {slot} da joylanadi: {ss.sarlavha}\n{url}")
        else:
            telegram.tasdiqqa_yubor(fayl, f"🎬 {sana} {slot} — {ss.sarlavha}\n\n{cap}", yozuv["id"])
        shutil.rmtree(fayl.parent, ignore_errors=True)
    except Exception as ex:
        log.error("Video yasalmadi: %s", traceback.format_exc())
        holat.saqlash({**yozuv, "holat": "xato", "xato": str(ex)[:500]})
        telegram.xabar(f"⚠️ {sana} {slot} videosi yasalmadi: {str(ex)[:300]}")


def joyla(yozuv: dict) -> None:
    try:
        media_id = instagram.reels_joylash(yozuv["video_url"], yozuv["caption"])
        holat.saqlash({**yozuv, "holat": "joylandi", "media_id": media_id})
        telegram.xabar(f"✅ Instagram'ga joylandi: {yozuv.get('nomi')}")
    except Exception as ex:
        log.error("Joylanmadi: %s", traceback.format_exc())
        holat.saqlash({**yozuv, "holat": "xato", "xato": str(ex)[:500]})
        telegram.xabar(f"⚠️ Joylanmadi: {str(ex)[:300]}")


def ishla() -> None:
    if not S.SERIYA:
        log.warning("SERIYA tanlanmagan — xodim kutmoqda. .env da SERIYA=posik-klub (yoki 30-kun / erkin) qiling.")
    telegram.xabar(f"🤖 Video xodim ishga tushdi. Seriya: {S.SERIYA or 'tanlanmagan'}, vaqtlar: {', '.join(S.JOYLASH_VAQTLARI)}")
    while True:
        try:
            if S.SERIYA:
                hozir = datetime.now(TZ)
                sana = hozir.strftime("%Y-%m-%d")
                bugungi = [y for y in holat.yozuvlar(S.SERIYA) if y.get("sana") == sana]
                for yid, amal in telegram.javoblar().items():
                    y = next((y for y in holat.yozuvlar(S.SERIYA) if str(y["id"]) == yid), None)
                    if y and y["holat"] == "tasdiq_kutilmoqda":
                        holat.saqlash({**y, "holat": "tasdiqlandi" if amal == "ok" else "bekor"})
                for slot in S.JOYLASH_VAQTLARI:
                    t = _slot_vaqti(hozir, slot)
                    y = next((y for y in bugungi if y.get("slot") == slot), None)
                    if y is None and t - timedelta(minutes=S.TAYYORLASH_OLDIN_DAQIQA) <= hozir < t + timedelta(hours=1):
                        tayyorla(sana, slot)
                    elif y and y["holat"] == "tasdiqlandi" and hozir >= t:
                        joyla(y)
                    elif y and y["holat"] == "tasdiq_kutilmoqda" and hozir > t + timedelta(hours=6):
                        holat.saqlash({**y, "holat": "muddati_otdi"})
        except Exception:
            log.error("Jadval xatosi: %s", traceback.format_exc())
        time.sleep(30)


def main() -> None:
    p = argparse.ArgumentParser(prog="xodim")
    sub = p.add_subparsers(dest="buyruq", required=True)
    s = sub.add_parser("sinov", help="Bitta video yasaydi, joylamaydi")
    s.add_argument("--seriya", default=S.SERIYA or "posik-klub")
    s.add_argument("--epizod", type=int)
    s.add_argument("--soxta", action="store_true", help="API'siz bepul sinov")
    sub.add_parser("ishla", help="Jadval bo'yicha doimiy ish")
    f = sub.add_parser("flow-reja", help="Google Flow uchun 2 klipli prompt rejasi")
    f.add_argument("--seriya", default=S.SERIYA or "posik-klub")
    f.add_argument("--epizod", type=int)
    m = sub.add_parser("flow-montaj", help="Flow'dan yuklangan kliplardan tayyor video")
    m.add_argument("papka", type=Path)
    m.add_argument("kliplar", nargs="+", type=Path)
    a = p.parse_args()
    if a.buyruq == "flow-reja":
        e, _, _ = epizod_tanla(a.seriya, a.epizod)
        papka = flow.reja_yoz(e, a.seriya)
        print(f"\nReja: {papka}\n")
        print((papka / "flow-promptlar.txt").read_text(encoding="utf-8"))
    elif a.buyruq == "flow-montaj":
        print(f"\nVideo: {flow.montaj_qil(a.papka, a.kliplar)}")
    elif a.buyruq == "sinov":
        _, ss, fayl = video_yasa(a.seriya, a.epizod, a.soxta)
        print(f"\nVideo: {fayl}\n\nCaption:\n{caption_yasa(ss)}")
    else:
        ishla()


if __name__ == "__main__":
    main()
