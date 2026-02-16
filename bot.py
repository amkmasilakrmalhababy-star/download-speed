import logging
import os
import tempfile
import yt_dlp
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
MAX_SIZE_MB = 45

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

ydl_opts = {
    "quiet": True,
    "no_warnings": True,
    "format": "best[ext=mp4]/best",
    "merge_output_format": "mp4",
    "noplaylist": True,
    "nocheckcertificate": True,
    "js_runtimes": ["node"],
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أرسل رابط الفيديو وسأقوم بتحميله لك.")

async def download_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if not url.startswith("http"):
        return

    msg = await update.message.reply_text("جاري التحميل...")

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            ydl_opts["outtmpl"] = os.path.join(tmpdir, "%(title)s.%(ext)s")

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)

            size_mb = os.path.getsize(filename) / (1024 * 1024)

            if size_mb > MAX_SIZE_MB:
                await msg.edit_text("الفيديو أكبر من 50 ميغا.")
                return

            await msg.edit_text("جاري الإرسال...")

            with open(filename, "rb") as f:
                await update.message.reply_document(
                    document=f,
                    caption=info.get("title", "Video")
                )

            await msg.delete()

    except Exception as e:
        await msg.edit_text("حدث خطأ أثناء التحميل.")

def main():
    if not TOKEN:
        print("BOT_TOKEN غير موجود!")
        return

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download_video))

    print("Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
