# Posik video xodimi — kuniga 1–2 ta Instagram Reels

AI xodim, uning yagona ishi: Billiard POS uchun har kuni 1–2 ta Reels yasab, Instagram'ga joylash.

```
Ssenariy banki ──► Claude (ssenarist) ──► Nano Banana (boshlang'ich kadr, Posik bilan)
                                         ──► Veo (8 s video har sahnaga)
                                         ──► ElevenLabs (Posik ovozi, ixtiyoriy)
                                         ──► ffmpeg montaj: hook + subtitr + "3 kun tekin — billiardpos.uz"
                                         ──► Telegram'da sizga: ✅ Joylash / ❌ Bekor
                                         ──► Instagram Reels (belgilangan soatda)
```

## Google Flow rejimi (standart, bepul)

Kliplar Google Flow'da yasaladi: Flow'da **Posik** personaji bir marta yaratilgan
([loyiha](https://flow.google.com/project/562dec76-f2ba-4d31-9f9c-953f752ff2fe)), ko'rinishi va ovozi (Puck) saqlangan.
Har klip shu personaj bilan yasalgani uchun yuzi ham, ovozi ham o'zgarmaydi. Veo/Gemini API kaliti kerak emas.

- Bitta 8 s klip (Omni 1.2 Flash, 9:16, x1) = **24 kredit**. Kuniga **50 kredit** (19:50 da yangilanadi).
- Shuning uchun **kuniga 1 video = 2 klip = 48 kredit**, montajdan keyin ~18 s.

```bash
python -m xodim flow-reja --epizod 6                               # 2 ta prompt: ish/<papka>/flow-promptlar.txt
# promptlarni Flow loyihasidagi agent oynasiga bittadan yuboring, "Одобрить" bosing, 720p'da yuklab oling
python -m xodim flow-montaj ish/<papka> klip1.mp4 klip2.mp4        # hook + subtitr + yakuniy kadr -> tayyor.mp4
```

Flow'ning API'si yo'q: kliplarni yasash noutbuk va Chrome ochiq turganda bo'ladi (qo'lda yoki Claude Chrome orqali).
ffmpeg alohida o'rnatilmagan bo'lsa, `imageio-ffmpeg` paketidagi ffmpeg ishlatiladi.

## Ssenariy: `posik-klub` tanlangan

15 epizod, kuniga 2 tadan — taxminan 8 kunga yetadi. Birinchi bo'lib 6-epizod (Tanishuv) chiqadi,
keyin 1, 2, 3... Seriya tugasa, xodim Telegram'da ogohlantiradi va to'xtaydi — keyin `erkin` ga o'tish mumkin.
`ssenariylar.json` dagi variantlar:

| Seriya | Nima | AI bilan yasash |
|---|---|---|
| `posik-klub` | 15 epizod, 15–20 s: muammo → Posik yechadi → 3 kun tekin | To'liq mos: faqat Posik, odam yo'q |
| `30-kun` | 15 qismli serial (Jasur, Malika, Bekzod...) | Qiyin: odam qahramonlar va o'zbekcha dialog bor. Jonli syomka + Posik montaji yaxshiroq |
| `erkin` | Claude har kuni rubrika bo'yicha yangi mavzu topadi (80/20) | To'liq mos, cheksiz |

## Sinab ko'rish

```bash
pip install -r requirements.txt      # ffmpeg ham kerak
python -m xodim sinov --seriya posik-klub --epizod 4 --soxta   # API'siz, bepul: montajni tekshirish
python -m xodim sinov --seriya posik-klub --epizod 4           # haqiqiy AI video (kalitlar kerak), joylamaydi
```

Natija `ish/<seriya>-<epizod>-<vaqt>/tayyor.mp4` da, yonida `ssenariy.json`.

## Ishga tushirish (Railway)

1. Supabase → SQL Editor: `supabase.sql` ni bir marta ishga tushiring (`video_posts` jadvali va ochiq `reels` bucket).
2. @BotFather'dan **alohida** bot oching (Posik bot tokenini ishlatmang — ikki dastur bitta botni o'qisa, xabarlar yo'qoladi).
3. Instagram: akkaunt Business yoki Creator bo'lsin. Meta Developers'da ilova → "Instagram API with Instagram Login" →
   `instagram_business_basic` va `instagram_business_content_publish` ruxsatlari → uzoq muddatli token va IG user ID.
   Token ~60 kunda eskiradi, uni yangilab turish kerak.
4. Railway: shu papkadan yangi servis (Dockerfile bor), `.env.example` dagi o'zgaruvchilarni kiriting.
5. `SERIYA=posik-klub` (standart). Boshqa seriyaga o'tish — faqat shu qiymatni o'zgartirish.

Har kuni `JOYLASH_VAQTLARI` dan `TAYYORLASH_OLDIN_DAQIQA` oldin video yasaladi va Telegram'ga keladi.
✅ bossangiz — o'z vaqtida joylanadi. 6 soat ichida javob bo'lmasa, o'sha video o'tkazib yuboriladi.
Ishonch hosil bo'lgach `AVTO_JOYLASH=true` qilsangiz, tasdiqsiz joylaydi (Telegram'ga faqat xabar keladi).

## Taxminiy xarajat (narxlarni o'zingiz tekshiring, tez o'zgaradi)

| Qism | Bitta videoga | Kuniga 2 ta video, oyiga |
|---|---|---|
| Veo 3.1 Fast, 2–3 klip × 8 s | ~$2–4 | ~$120–240 |
| Nano Banana, 2–3 rasm | ~$0.1 | ~$6 |
| Claude ssenariy | <$0.1 | <$5 |
| ElevenLabs ovoz | tarifga qarab | $5–22 |
| Railway | — | ~$5 |

Eng katta xarajat — Veo. Arzonlashtirish: kuniga 1 ta video, 2 sahnali ssenariy, yoki `VEO_MODEL` ga arzonroq model.

## Fayllar

- `ssenariylar.json` — ssenariy banki (yangi seriya shu yerga qo'shiladi)
- `xodim/brend.py` — Posik tashqi ko'rinishi va Billiard POS faktlari (ssenarist faqat shulardan foydalanadi)
- `xodim/ssenarist.py` — Claude: epizod → sahnalar, Posik gaplari, caption
- `xodim/video.py` — Nano Banana kadr + Veo klip (`--soxta` da bepul o'rinbosar)
- `xodim/ovoz.py` — Posik ovozi (Aisha API ulanishi uchun joy qoldirilgan)
- `xodim/montaj.py` — ffmpeg montaj, Instagram xavfsiz zonasi
- `xodim/instagram.py`, `xodim/telegram.py`, `xodim/holat.py` — joylash, tasdiq, holat
- `assets/posik/` — Posikning 4 pozasi (saytdan olingan); `assets/musiqa.mp3` qo'ysangiz, fon musiqa bo'ladi
