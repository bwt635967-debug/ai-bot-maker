
import os
import logging
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)
from openai import AsyncOpenAI

logging.basicConfig(level=logging.INFO)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")

if not TELEGRAM_TOKEN or not OPENAI_KEY:
    raise RuntimeError("Missing API keys")

ai = AsyncOpenAI(api_key=OPENAI_KEY)

SYSTEM_PROMPT = """
أنت MLPRX_HotXBot، مساعد ذكاء اصطناعي متخصص
في إنشاء وتطوير برمجيات بوتات Telegram.

استقبل فكرة المستخدم، وحللها، ثم أنشئ له:
1. كود Python كامل.
2. ملفات المشروع المطلوبة.
3. ملف requirements.txt.
4. شرح إعداد وتشغيل البوت.
5. تعليمات إصلاح الأخطاء.

اجعل الأكواد منظمة وقابلة للتشغيل.
لا تدّعِ أنك نشرت أو شغّلت مشروعاً دون تنفيذه فعلياً.
"""

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "مرحباً بك في MLPRX_HotXBot 🤖\n\n"
        "اكتب فكرة البوت الذي تريد إنشاءه وسأجهز لك كوده وملفاته."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    idea = update.message.text

    await update.message.reply_text("⏳ جاري تصميم مشروع البوت...")

    try:
        response = await ai.responses.create(
            model="gpt-5.5",
            instructions=SYSTEM_PROMPT,
            input=idea
        )

        answer = response.output_text

        for i in range(0, len(answer), 4000):
            await update.message.reply_text(answer[i:i+4000])

    except Exception:
        logging.exception("AI error")
        await update.message.reply_text(
            "حدث خطأ أثناء إنشاء المشروع. حاول مرة أخرى."
        )

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    print("MLPRX_HotXBot is running")
    app.run_polling()

if __name__ == "__main__":
    main()
