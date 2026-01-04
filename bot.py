import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler,
    CallbackQueryHandler, MessageHandler,
    ContextTypes, filters
)

# ================= CONFIG =================
TOKEN = "7774752829:AAH_Q61fEWsWmXt_s8BXgJkrA_y1MrirozA"
ADMIN_ID = 6731574095 # oyage Telegram ID eka

BASE_DIR = "papers"
AL_DIR = f"{BASE_DIR}/al"
TERM_DIR = f"{BASE_DIR}/term"
LESSON_DIR = f"{BASE_DIR}/lessons"

for d in [BASE_DIR, AL_DIR, TERM_DIR, LESSON_DIR]:
    os.makedirs(d, exist_ok=True)

# ================= KEYBOARDS =================
def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📝 Past Papers", callback_data="past")],
        [InlineKeyboardButton("📤 Admin Upload", callback_data="admin")],
        [InlineKeyboardButton("ℹ️ Help", callback_data="help")]
    ])

def past_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📘 A/L Past Papers", callback_data="al")],
        [InlineKeyboardButton("🏫 Term Test Papers", callback_data="term")],
        [InlineKeyboardButton("📚 Lesson-wise Papers", callback_data="lesson")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_main")]
    ])

def admin_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("Upload A/L Paper", callback_data="up_al")],
        [InlineKeyboardButton("Upload Term Test", callback_data="up_term")],
        [InlineKeyboardButton("Upload Lesson Paper", callback_data="up_lesson")],
        [InlineKeyboardButton("🔙 Back", callback_data="back_main")]
    ])

# ================= START =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎓 A/L ICT PAST PAPERS BOT\n\nSelect an option 👇",
        reply_markup=main_menu()
    )

# ================= CALLBACK HANDLER =================
async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "back_main":
        await query.edit_message_text("🏠 Main Menu", reply_markup=main_menu())

    elif data == "past":
        await query.edit_message_text("📝 Past Papers", reply_markup=past_menu())

    elif data == "al":
        await send_latest(AL_DIR, query, "A/L Past Paper")

    elif data == "term":
        await send_latest(TERM_DIR, query, "Term Test Paper")

    elif data == "lesson":
        files = os.listdir(LESSON_DIR)
        if not files:
            await query.edit_message_text(
                "❌ No lesson papers available.",
                reply_markup=past_menu()
            )
            return

        keyboard = [
            [InlineKeyboardButton(f.replace(".pdf",""), callback_data=f"lesson|{f}")]
            for f in files
        ]
        keyboard.append([InlineKeyboardButton("🔙 Back", callback_data="past")])

        await query.edit_message_text(
            "📚 Lesson-wise Papers\nSelect lesson 👇",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("lesson|"):
        file = data.split("|")[1]
        await query.message.reply_document(
            open(f"{LESSON_DIR}/{file}", "rb"),
            caption=f"📄 Lesson Paper – {file}"
        )

    elif data == "admin":
        if query.from_user.id != ADMIN_ID:
            await query.edit_message_text("⛔ Admin only section.")
            return
        await query.edit_message_text(
            "👨‍🏫 Admin Upload Panel",
            reply_markup=admin_menu()
        )

    elif data in ["up_al", "up_term", "up_lesson"]:
        context.user_data["upload"] = data
        await query.edit_message_text("📤 Send the PDF file now")

    elif data == "help":
        await query.edit_message_text(
            "ℹ️ Instructions\n\n"
            "• Lesson papers → Term tests → A/L papers\n"
            "• Use back buttons to navigate\n\n"
            "Best of luck for A/L 💪",
            reply_markup=main_menu()
        )

# ================= SEND LATEST FILE =================
async def send_latest(folder, query, caption):
    files = os.listdir(folder)
    if not files:
        await query.edit_message_text(
            "❌ No papers uploaded yet.",
            reply_markup=past_menu()
        )
        return

    latest = sorted(files)[-1]
    await query.message.reply_document(
        open(f"{folder}/{latest}", "rb"),
        caption=f"{caption} – {latest}"
    )

# ================= FILE UPLOAD =================
async def handle_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return
    if "upload" not in context.user_data:
        return

    doc = update.message.document
    file = await doc.get_file()

    if context.user_data["upload"] == "up_al":
        path = f"{AL_DIR}/{doc.file_name}"
    elif context.user_data["upload"] == "up_term":
        path = f"{TERM_DIR}/{doc.file_name}"
    else:
        path = f"{LESSON_DIR}/{doc.file_name}"

    await file.download_to_drive(path)
    context.user_data.pop("upload")

    await update.message.reply_text("✅ PDF uploaded successfully")

# ================= RUN =================
app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CallbackQueryHandler(buttons))
app.add_handler(MessageHandler(filters.Document.PDF, handle_upload))

print("🎓 A/L ICT Papers Bot (NO MCQ) Running...")
app.run_polling()
app.run_polling()