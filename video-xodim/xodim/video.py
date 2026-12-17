"""Har sahna: 1) Nano Banana — Posik turgan boshlang'ich kadr, 2) Veo — 8 s gacha video.

soxta=True bo'lsa API chaqirilmaydi: Posik rasmi yashil fon ustiga qo'yilib, ffmpeg bilan
harakatli klip yasaladi (montaj va butun zanjirni bepul sinash uchun)."""
import io
import logging
import subprocess
import time
from pathlib import Path

from PIL import Image

from . import sozlamalar as S
from .brend import POSIK_TASHQI_KORINISHI, POZALAR
from .ssenarist import Sahna

log = logging.getLogger("video")
W, H = 1080, 1920


def _gemini():
    from google import genai
    if not S.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY yo'q")
    return genai.Client(api_key=S.GEMINI_API_KEY)


def boshlangich_kadr(sahna: Sahna, chiqish: Path) -> Path:
    from google.genai import types
    client = _gemini()
    poza_rasm = Image.open(S.POSIK_DIR / f"{sahna.poza}.png")
    prompt = (f"{sahna.kadr}\n\nThe character in the reference image is Posik. {POSIK_TASHQI_KORINISHI} "
              f"Pose: {POZALAR[sahna.poza]}. Keep the character identical to the reference. "
              "Photorealistic billiard club, cinematic lighting, vertical 9:16. "
              "No text, no logos, no readable screens, no human faces.")
    resp = client.models.generate_content(
        model=S.RASM_MODEL,
        contents=[prompt, poza_rasm],
        config=types.GenerateContentConfig(response_modalities=["IMAGE"],
                                           image_config=types.ImageConfig(aspect_ratio="9:16")),
    )
    for part in resp.candidates[0].content.parts:
        if part.inline_data and part.inline_data.data:
            Image.open(io.BytesIO(part.inline_data.data)).convert("RGB").save(chiqish)
            return chiqish
    raise RuntimeError("Nano Banana rasm qaytarmadi")


def veo_klip(sahna: Sahna, kadr: Path, chiqish: Path) -> Path:
    from google.genai import types
    client = _gemini()
    prompt = (f"{sahna.harakat}\n{POSIK_TASHQI_KORINISHI} Keep Posik exactly as in the first frame. "
              "Soft billiard club ambience sound, no music, no speech, no on-screen text.")
    op = client.models.generate_videos(
        model=S.VEO_MODEL,
        prompt=prompt,
        image=types.Image.from_file(location=str(kadr)),
        config=types.GenerateVideosConfig(aspect_ratio="9:16", duration_seconds=8, resolution=S.VEO_SIFAT,
                                          number_of_videos=1,
                                          negative_prompt="text, watermark, logo, distorted character, extra limbs, human face"),
    )
    boshlandi = time.time()
    while not op.done:
        if time.time() - boshlandi > 900:
            raise TimeoutError("Veo 15 daqiqada javob bermadi")
        time.sleep(15)
        op = client.operations.get(op)
    if op.error or not op.response or not op.response.generated_videos:
        raise RuntimeError(f"Veo xatosi: {op.error}")
    v = op.response.generated_videos[0]
    client.files.download(file=v.video)
    v.video.save(str(chiqish))
    return chiqish


def soxta_klip(sahna: Sahna, chiqish: Path) -> Path:
    """API'siz sinov klipi: yashil mato fon + Posik, sekin yaqinlashish."""
    fon = Image.new("RGB", (W, H), (8, 43, 32))
    posik = Image.open(S.POSIK_DIR / f"{sahna.poza}.png").convert("RGBA")
    k = 820 / posik.height
    posik = posik.resize((int(posik.width * k), 820), Image.LANCZOS)
    fon.paste(posik, ((W - posik.width) // 2, int(H * 0.52) - posik.height // 2), posik)
    kadr = chiqish.with_suffix(".png")
    fon.save(kadr)
    n = sahna.davomiylik * 30
    subprocess.run([
        S.FFMPEG, "-y", "-loglevel", "error", "-loop", "1", "-i", str(kadr),
        "-f", "lavfi", "-i", f"anoisesrc=d={sahna.davomiylik}:c=brown:a=0.02",
        "-filter_complex", f"[0]scale=2160:-1,zoompan=z='min(zoom+0.0008,1.12)':d={n}:s={W}x{H}:fps=30[v]",
        "-map", "[v]", "-map", "1:a", "-t", str(sahna.davomiylik), "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-c:a", "aac", str(chiqish)], check=True)
    return chiqish


def sahna_klipi(sahna: Sahna, papka: Path, i: int, soxta: bool) -> Path:
    klip = papka / f"sahna{i}.mp4"
    if soxta:
        return soxta_klip(sahna, klip)
    kadr = boshlangich_kadr(sahna, papka / f"sahna{i}_kadr.png")
    log.info("Sahna %s: kadr tayyor, Veo ishlayapti...", i)
    return veo_klip(sahna, kadr, klip)
