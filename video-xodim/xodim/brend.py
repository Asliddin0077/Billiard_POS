"""Posik va Billiard POS haqidagi o'zgarmas faktlar — ssenarist faqat shulardan foydalanadi.

Manba: Billiard POS sayti kodi (src/App.jsx), Posik bot (bot.py) va
"Posik va klub — suratga olish ssenariysi" hujjati.
"""

POSIK_TASHQI_KORINISHI = (
    "Posik: a small, cute, fluffy lavender-purple monster mascot with soft felt-like fur, "
    "two small cream-colored horns, round floppy ears, big glossy dark eyes, pink blush cheeks, "
    "a tiny pink nose, a pale lavender belly, and a knitted pastel rainbow-striped scarf "
    "(lilac, mint, yellow, peach). Pixar-like 3D style, about 20 cm tall. "
    "Always keep this exact design: same colors, same scarf, same proportions."
)

POZALAR = {
    "happy": "eyes closed in a big smile, both arms raised happily",
    "idle": "standing calmly, gentle smile, arms down",
    "point": "surprised 'oh!' face, pointing with one hand to the side",
    "wave": "big smile, waving one hand hello",
}

BREND_FAKTLAR = """
MAHSULOT: Billiard POS — bilyard klublari uchun boshqaruv ilovasi (PWA, telefonga o'rnatiladi).
SAYT: billiardpos.uz   TELEGRAM BOT: @Billiard_pos_bot
SINOV: ro'yxatdan o'tganlarga 3 kun tekin.
MASKOT: Posik — ilova ichidagi yordamchi. Mehribon, quvnoq, hech narsani unutmaydi, "💜" ishlatadi.
  Posikning gaplari ilovadan: "Salom! Men Posik 💜", "Rahmat, Posik! 💜",
  "Pauzani bosing — vaqt to'xtaydi!", "Qarz daftariga yozib qo'ysangiz, hech narsa unutilmaydi".

IMKONIYATLAR (faqat shulardan gapiring, boshqasini to'qimang):
- Stollar va vaqt hisobi: "Vaqtni ochish", Cheksiz (VIP) yoki summa bo'yicha o'yin, Pauza (vaqt to'xtaydi)
- Bar menyu: ichimlik/mahsulot stol chekiga qo'shiladi, hammasi bitta chekda
- Smenalar: kim qancha ishlagani aniq
- Statistika: qaysi soatda klub to'la, kunlik tushum
- Sklad (ombor): bar sotilganda zaxira o'zi kamayadi (Pro)
- Qarz daftari: kim, qancha qarz — hammasi yozilgan (Pro)
- Xodimlar va oylik: kim qaysi stolni ochib-yopgani ko'rinadi (Pro)
- Moliya, Aksiya soatlari (chegirmali soatlar) (Pro)
- Telegram'da kunlik hisobot: har kuni ertalab 09:00 da kechagi kun hisoboti (Pro)
- Posik tabriklari: kuniga 50/100/150/200 stol yopilganda tabriklaydi
- O'zbek va rus tilida ishlaydi

AUDITORIYA: O'zbekistondagi bilyard klub egalari va administratorlari. Og'riqlari: daftar bilan hisob,
kassada kamomad, unutilgan stol vaqti, "keyin beraman" qarzlar, tugab qolgan bar, xodimga ishonch.
TON: samimiy, kulgili, qisqa. "Siz" deb murojaat. Kitobiy so'z yo'q.
TAQIQ: narx, raqamli natija yoki va'dani o'ylab topmang; raqib klub nomini aytmang; real odamni ko'rsatmang.
"""
