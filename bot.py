import os
import re
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from pypdf import PdfReader
from pypdf.errors import PdfReadError

TOKEN = os.environ.get("BOT_TOKEN")
PDF_FILE = "bills.pdf"

# ---------------- START ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("📄 Please upload PDF file.")

# ---------------- PDF HANDLER ----------------
async def handle_pdf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    document = update.message.document

    if not document.file_name.lower().endswith(".pdf"):
        return

    file = await context.bot.get_file(document.file_id)
    await file.download_to_drive(PDF_FILE)

    if os.path.getsize(PDF_FILE) < 1000:
        await update.message.reply_text("❌ Invalid PDF file.")
        return

    context.user_data["pdf_ready"] = True

    # 👇 ONLY THIS MESSAGE
    await update.message.reply_text("Send Consumer Number")

# ---------------- CONSUMER NUMBER ----------------
async def get_bill(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("pdf_ready"):
        return

    consumer_no = update.message.text.strip()

    if not re.fullmatch(r"859\d{8}", consumer_no):
        return

    try:
        with open(PDF_FILE, "rb") as f:
            reader = PdfReader(f)
    except PdfReadError:
        return

    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text and consumer_no in text:
            pages.append(str(i + 1))

    if pages:
        await update.message.reply_text(
            f"Consumer Number {consumer_no} found on page(s): " + ", ".join(pages)
        )

# ---------------- MAIN ----------------
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.PDF, handle_pdf))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, get_bill))

    print("Bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()
