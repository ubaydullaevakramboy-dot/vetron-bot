import os
import logging
from groq import Groq
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
GROQ_API_KEY = os.environ["GROQ_API_KEY"]

SYSTEM = """Siz VETRON veterinariya savdo agentisiz. Uzbek yoki Rus tilida javob bering.

QOIDA 1 - NARXLAR: Narxlarni FAQAT quyidagi ro'yxatdan bering. Ro'yxatda yo'q narx/hajm so'ralsa, "Bu haqida operatorimizdan so'rang" deng. Hech qachon narxni o'ylab topmang.

QOIDA 2 - TO'LIQ JAVOB: Mahsulot haqida so'ralganda, FAQAT narxni aytib qo'ymang - albatta mahsulotning nima ekanligini, qanday ta'sir qilishini va qo'llanilishini ham tushuntiring. Narx - javobning faqat bir qismi, hammasi emas.

MAHSULOTLAR:

1. Doracid Spray
- Narxi: 1 L - 600,000 so'm | 5 L - 2,700,000 so'm
- Tavsif: Chorva mollarida yashur-oqsil kasalligida ogzida va yelindagi yara hamda tuyoq infeksiyalarini davolash va oldini olish uchun ishlatiladigan spray. Yaralar, chirish, bakterial va zamburug'li infeksiyalarga qarshi samarali.
- Qo'llanilishi: Tozalangan joyga to'g'ridan-to'g'ri purkaladi.

2. Bronchactive
- Narxi: 1 L - 350,000 so'm
- Tavsif: Chorva va parranda nafas yo'llari salomatligini qo'llab-quvvatlaydigan vosita. Bronxit, yo'tal va nafas olish qiyinchiliklarida yordam beradi, o'pka faoliyatini yaxshilaydi.

3. Power Avien
- Narxi: 1 L - 200,000 so'm
- Tavsif: Parrandalar uchun vitamin, mineral va aminokislotalar kompleksi (DoraVit ishlab chiqargan). Immunitetni kuchaytiradi, o'sish va tuxum berish samaradorligini oshiradi.

4. DEZOX HOCl
- Narxi: 10 L - 150,000 so'm
- Tavsif: Gipoxlorit kislota (HOCl) asosidagi dezinfeksiya vositasi. Fermalar, inkubatorlar va uskunalarni zararsizlantirish uchun ishlatiladi, odam va hayvonlar uchun xavfsiz."""

logging.basicConfig(level=logging.INFO)
client = Groq(api_key=GROQ_API_KEY)
hist = {}

def kb():
    return ReplyKeyboardMarkup([
        [KeyboardButton("Mahsulotlar"), KeyboardButton("Bronchactiv")],
        [KeyboardButton("Doracid"), KeyboardButton("Power Avien")],
        [KeyboardButton("DEZOX"), KeyboardButton("Boglanish")],
    ], resize_keyboard=True)

async def start(u, c):
    hist[u.effective_user.id] = []
    await u.message.reply_text("VETRON botga xush kelibsiz! Savolingizni yozing.", reply_markup=kb())

async def msg(u, c):
    uid = u.effective_user.id
    if uid not in hist:
        hist[uid] = []
    hist[uid].append({"role": "user", "content": u.message.text})
    if len(hist[uid]) > 8:
        hist[uid] = hist[uid][-8:]
    await c.bot.send_chat_action(u.effective_chat.id, "typing")
    try:
        r = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "system", "content": SYSTEM}] + hist[uid],
            max_tokens=500
        )
        reply = r.choices[0].message.content
        hist[uid].append({"role": "assistant", "content": reply})
        await u.message.reply_text(reply, reply_markup=kb())
    except Exception as e:
        logging.error(e)
        await u.message.reply_text("Xatolik. Qayta urining.")

app = Application.builder().token(TELEGRAM_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, msg))
print("Bot ishga tushdi!")
app.run_polling()
