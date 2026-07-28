import os
import logging
from groq import Groq
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# Tokenlar endi kod ichida emas - Railway "Variables" bo'limidan olinadi
TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
GROQ_API_KEY = os.environ["GROQ_API_KEY"]

SYSTEM = """Siz VETRON veterinariya savdo agentisiz. Uzbek yoki Rus tilida javob bering.

QAT'IY QOIDA: Narxlarni FAQAT quyidagi ro'yxatdan bering. Bu ro'yxatda yo'q narx yoki hajm so'ralsa, "Bu hajm/narx haqida aniq ma'lumotni operatorimizdan so'rang" deb javob bering. Hech qachon narxni o'zingiz o'ylab topmang yoki taxmin qilmang.

MAHSULOTLAR VA NARXLAR:
- Doracid Spray: 1 L - 600,000 so'm | 5 L - 2,700,000 so'm
- Bronchactive: 1 L - 350,000 so'm
- Power Avien: 1 L - 200,000 so'm
- DEZOX HOCl: 10 L - 150,000 so'm

Mahsulot tavsifi: Doracid - teri va tuyoq infeksiyalari uchun. Bronchactive - nafas yo'llari salomatligi uchun. Power Avien - parranda vitaminlari. DEZOX HOCl - dezinfeksiya vositasi."""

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
    if len(hist[uid]) > 20:
        hist[uid] = hist[uid][-20:]
    await c.bot.send_chat_action(u.effective_chat.id, "typing")
    try:
        r = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": SYSTEM}] + hist[uid],
            max_tokens=800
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
