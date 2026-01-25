import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("BOT_TOKEN")

# /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send Consumer Number")

# handle text
async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    consumer = update.message.text.strip()
    await update.message.reply_text(f"Received: {consumer}")

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    print("Nano bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()
