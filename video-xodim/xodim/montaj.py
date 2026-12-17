"""Montaj (ffmpeg): kliplar 1080×1920 ga keltiriladi, hook va subtitr qo'yiladi, Posik ovozi
qo'shiladi, oxiriga "3 kun tekin — billiardpos.uz" yakuniy kadri ulanadi.

Yozuvlar Instagram xavfsiz zonasida: tepadan 250 px va pastdan 400 px ichkarida."""
import re
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import sozlamalar as S
from .ssenarist import Sahna

W, H = 1080, 1920
TEPA, PAST = 250, 400
FPS = 30
YASHIL = (8, 43, 32)
OLTIN = (201, 162, 39)
BINAFSHA = (155, 120, 215)


def _shrift(o: int) -> ImageFont.FreeTypeFont:
    for f in (S.ASSETS / "shrift.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
              Path("C:/Windows/Fonts/arialbd.ttf")):
        if f.exists():
            return ImageFont.truetype(str(f), o)
    return ImageFont.load_default(o)


def _yozuv(d: ImageDraw.ImageDraw, matn: str, y: int, o: int, fon, rang=(255, 255, 255), tepadan=True) -> None:
    shrift = _shrift(o)
    qatorlar = textwrap.wrap(matn, width=max(10, int(W * 0.82 / (o * 0.58))))
    qh = int(o * 1.25)
    bh = qh * len(qatorlar) + 40
    y0 = y if tepadan else y - bh
    kengl = max(d.textlength(q, font=shrift) for q in qatorlar) + 70
    x0 = (W - kengl) / 2
    d.rounded_rectangle([x0, y0, x0 + kengl, y0 + bh], radius=28, fill=fon)
    for i, q in enumerate(qatorlar):
        d.text((W / 2, y0 + 20 + i * qh + qh / 2), q, font=shrift, fill=rang, anchor="mm")


def ustki_qatlam(hook: str | None, matn: str, chiqish: Path) -> Path:
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if hook:
        _yozuv(d, hook, TEPA, 72, fon=(*OLTIN, 235), rang=(20, 20, 20))
    if matn:
        _yozuv(d, matn, H - PAST, 54, fon=(0, 0, 0, 170), tepadan=False)
    img.save(chiqish)
    return chiqish


def _malumot(fayl: Path) -> str:
    # ffprobe shart emas: `ffmpeg -i` stderr'ga davomiylik va oqimlarni yozadi
    return subprocess.run([S.FFMPEG, "-hide_banner", "-i", str(fayl)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace").stderr


def _davom(fayl: Path) -> float:
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", _malumot(fayl))
    if not m:
        raise RuntimeError(f"Davomiylik aniqlanmadi: {fayl}")
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3])


def _ovozi_bormi(fayl: Path) -> bool:
    return "Audio:" in _malumot(fayl)


def sahna_bolagi(klip: Path, sahna: Sahna, hook: str | None, ovoz: Path | None, chiqish: Path,
                 klip_ovozi: float = 0.35) -> Path:
    """klip_ovozi: klipning o'z tovushi balandligi. Flow kliplarida Posik o'zi gapiradi — 1.0 qoldiriladi."""
    qatlam = ustki_qatlam(hook, sahna.ekran_matni, chiqish.with_suffix(".png"))
    d = float(sahna.davomiylik)
    if ovoz:
        d = max(d, _davom(ovoz) + 0.5)
    d = min(d, _davom(klip))
    kirish = ["-i", str(klip), "-i", str(qatlam)]
    if not _ovozi_bormi(klip):
        kirish += ["-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=44100:cl=stereo"]
        fon_audio = "[2:a]"
    else:
        fon_audio = "[0:a]"
    filtr = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={FPS},setsar=1[v0];"
             f"[v0][1:v]overlay=0:0[v];{fon_audio}volume={klip_ovozi},aresample=44100,"
             f"aformat=channel_layouts=stereo[fa]")
    if ovoz:
        oi = len([k for k in kirish if k == "-i"])
        kirish += ["-i", str(ovoz)]
        filtr += (f";[{oi}:a]adelay=300|300,aresample=44100,aformat=channel_layouts=stereo,volume=1.6[va];"
                  f"[fa][va]amix=inputs=2:duration=first:normalize=0[a]")
    else:
        filtr += ";[fa]anull[a]"
    subprocess.run([S.FFMPEG, "-y", "-loglevel", "error", *kirish, "-filter_complex", filtr,
                    "-map", "[v]", "-map", "[a]", "-t", f"{d:.2f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", str(chiqish)], check=True)
    return chiqish


def yakuniy_kadr(chiqish: Path, davomiylik: float = 2.5) -> Path:
    img = Image.new("RGB", (W, H), YASHIL)
    d = ImageDraw.Draw(img)
    posik = Image.open(S.POSIK_DIR / "wave.png").convert("RGBA")
    k = 720 / posik.height
    posik = posik.resize((int(posik.width * k), 720), Image.LANCZOS)
    img.paste(posik, ((W - posik.width) // 2, 1180 - posik.height), posik)
    d.text((W / 2, 1300), "3 kun tekin", font=_shrift(96), fill=OLTIN, anchor="mm")
    d.text((W / 2, 1420), "billiardpos.uz", font=_shrift(72), fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 1510), "Posik — Billiard POS yordamchisi", font=_shrift(40),
           fill=BINAFSHA, anchor="mm")
    png = chiqish.with_suffix(".png")
    img.save(png)
    n = int(davomiylik * FPS)
    subprocess.run([S.FFMPEG, "-y", "-loglevel", "error", "-loop", "1", "-i", str(png),
                    "-f", "lavfi", "-t", str(davomiylik), "-i", "anullsrc=r=44100:cl=stereo",
                    "-filter_complex", f"[0]scale=1620:-1,zoompan=z='min(zoom+0.0015,1.06)':d={n}:s={W}x{H}:fps={FPS},setsar=1[v]",
                    "-map", "[v]", "-map", "1:a", "-t", str(davomiylik),
                    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-ar", "44100", "-ac", "2", str(chiqish)], check=True)
    return chiqish


def yigish(bolaklar: list[Path], chiqish: Path) -> Path:
    royxat = chiqish.with_suffix(".txt")
    royxat.write_text("".join(f"file '{b.resolve().as_posix()}'\n" for b in bolaklar), encoding="utf-8")
    musiqa = S.ASSETS / "musiqa.mp3"
    if musiqa.exists():
        oraliq = chiqish.with_name("oraliq.mp4")
        subprocess.run([S.FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(royxat),
                        "-c", "copy", str(oraliq)], check=True)
        subprocess.run([S.FFMPEG, "-y", "-loglevel", "error", "-i", str(oraliq), "-stream_loop", "-1", "-i", str(musiqa),
                        "-filter_complex", "[1:a]volume=0.12[m];[0:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart",
                        str(chiqish)], check=True)
    else:
        subprocess.run([S.FFMPEG, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(royxat),
                        "-c", "copy", "-movflags", "+faststart", str(chiqish)], check=True)
    return chiqish
