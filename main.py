
import os
import io
import asyncio
import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from google import genai
from google.genai import types

logging.basicConfig(level=logging.INFO)

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_KEY = os.getenv("GEMINI_API_KEY")

if not TELEGRAM_TOKEN:
    raise RuntimeError("Missing TELEGRAM_BOT_TOKEN")

if not GEMINI_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY")

ai = genai.Client(api_key=GEMINI_KEY)

SYSTEM_PROMPT = """
أنت MLPRX_HotXBot، مساعد متخصص في إنشاء
وتطوير بوتات Telegram.

عندما يرسل المستخدم فكرة:
1. حلل الفكرة.
2. اكتب كود Python كاملًا.
3. اذكر الملفات المطلوبة ومحتوياتها.
4. اكتب requirements.txt.
5. اشرح طريقة الإعداد والتشغيل.
6. اجعل الأكواد منظمة وقابلة للتشغيل.
7. لا تدّع أنك نشرت أو شغلت مشروعًا دون تنفيذه.
أجب باللغة العربية.
"""

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    await update.message.reply_text(
        "مرحبًا بك في MLPRX_HotXBot 🤖\n\n"
        "أرسل فكرة البوت الذي تريد إنشاءه، "
        "وسأجهز لك الكود والملفات."
    )

async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    idea = update.message.text

    await update.message.reply_text(
        "وصلت فكرتك ✅\n"
        "جاري تجهيز المشروع... ⏳"
    )

    try:
        response = await asyncio.to_thread(
            ai.models.generate_content,
            model="gemini-2.5-flash",
            contents=idea,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.2,
                max_output_tokens=8192,
            ),
        )

        answer = response.text or "لم يصل رد من الذكاء الاصطناعي."

        file_data = io.BytesIO(answer.encode("utf-8"))
        file_data.name = "MLPRX_Project.txt"

        await update.message.reply_document(
            document=file_data,
            caption="تم تجهيز ملف المشروع 📁"
        )

    except Exception:
        logging.exception("AI error")
        await update.message.reply_text(
            "حدث خطأ أثناء إنشاء المشروع. حاول مرة أخرى."
        )

def main():
    app = Application.builder().token(
        TELEGRAM_TOKEN
    ).build()

    app.add_handler(CommandHandler("start", start))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message
        )
    )

    print("MLPRX_HotXBot is running")
    app.run_polling()

if __name__ == "__main__":
    main()

