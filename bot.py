from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = "8525754119:AAEBx2EzuGUPL3pzeS3-GWs7ppadnr6fRT8"
import re
assert re.fullmatch(r"\d{9,12}:[A-Za-z0-9_-]{35,}", BOT_TOKEN.strip()), "Token format looks wrong"
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hi! Send me any file (document/photo/video/audio). "
        "I’ll ask you for a new name."
    )

async def collect_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    doc = update.message.document
    vid = update.message.video
    aud = update.message.audio
    photos = update.message.photo  # list of sizes if it's a photo

    file_id, file_name = None, None

    if doc:
        file_id = doc.file_id
        file_name = doc.file_name or "file.bin"
    elif vid:
        file_id = vid.file_id
        file_name = vid.file_name or "video.mp4"
    elif aud:
        file_id = aud.file_id
        file_name = aud.file_name or "audio.mp3"
    elif photos:
        # take the largest size
        file_id = photos[-1].file_id
        file_name = "photo.jpg"  # Telegram photos don’t carry a filename

    if not file_id:
        await update.message.reply_text("Please send a file (document/photo/video/audio).")
        return

    context.user_data["file_id"] = file_id
    await update.message.reply_text(
        f"📄 Current name: {file_name}\n\n"
        "Reply with a **new name including extension** (e.g., `image.jpg`, `clip.mp4`, `doc.pdf`)."
    )

async def rename(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if "file_id" not in context.user_data:
        await update.message.reply_text("Send a file first, then the new name.")
        return

    new_name = update.message.text.strip()
    if "." not in new_name or len(new_name) < 3:
        await update.message.reply_text("❗Include an extension, e.g., `image.jpg`.")
        return

    file = await context.bot.get_file(context.user_data["file_id"])
    await file.download_to_drive(new_name)
    await update.message.reply_document(open(new_name, "rb"))
    await update.message.reply_text("✅ Renamed and sent back!")
    context.user_data.clear()
async def ping(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print(f"Got update from {update.effective_user.id}")
    if update.effective_message and update.effective_message.text:
        await update.message.reply_text("👋 I'm alive! Send me a file (document/video/photo).")
app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.Document.ALL | filters.PHOTO | filters.VIDEO | filters.AUDIO, collect_file))
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, rename))

print("🤖 Bot started... Send a file to your bot on Telegram!")

app.add_handler(MessageHandler(filters.ALL, ping))  # ping test handler
app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)
