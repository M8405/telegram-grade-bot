import json
from telegram.ext import (
    ApplicationBuilder, CommandHandler, MessageHandler, filters, ConversationHandler
)
app = ApplicationBuilder().token("8415546015:AAG-w0wPRXjUh1RQWDJSW98IEMAXUtC8Smw").build()


# -------- تنظیمات --------
REPRESENTATIVE_ID = 5676374519   # <-- اینجا ID نماینده را وارد کن

SCORES_FILE = "scores.json"

# -------- بارگذاری/ذخیره‌سازی --------
def load_scores():
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_scores(data):
    with open(SCORES_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# -------- حالت‌ها --------
ASK_SUBJECT, ASK_LIST = range(2)

# -------- /start --------
async def start(update, context):
    await update.message.reply_text(
        "سلام! کد ملی خود را بفرست تا نمراتت را ببینی.\n"
        "اگر نماینده هستی، دستور /add برای افزودن نمرات.\n"
        "برای پاک کردن نمرات یک درس: /clear"
    )

# -------- شروع افزودن نمره --------
async def add(update, context):
    if update.message.from_user.id != REPRESENTATIVE_ID:
        return await update.message.reply_text("شما اجازه افزودن نمره ندارید ❌")

    await update.message.reply_text("نام درس را وارد کن:")
    return ASK_SUBJECT

# -------- دریافت نام درس --------
async def get_subject(update, context):
    subject = update.message.text.strip()
    context.user_data["subject"] = subject
    await update.message.reply_text(
        "لیست نمرات را ارسال کن (در هر خط: کدملی فاصله نمره)\n"
        "نمونه:\n1234567890 18"
    )
    return ASK_LIST

# -------- دریافت لیست نمره‌ها --------
async def get_list(update, context):
    subject = context.user_data["subject"]
    text = update.message.text.strip().split("\n")

    scores = load_scores()
    if subject not in scores:
        scores[subject] = {}

    for line in text:
        parts = line.split()
        if len(parts) != 2:
            continue
        national_id, score = parts[0], parts[1]
        scores[subject][national_id] = score

    save_scores(scores)

    await update.message.reply_text("نمرات درس با موفقیت ثبت شد ✔️")
    return ConversationHandler.END

# -------- پاک کردن نمرات یک درس --------
async def clear(update, context):
    if update.message.from_user.id != REPRESENTATIVE_ID:
        return await update.message.reply_text("فقط نماینده اجازه این دستور را دارد ❌")

    await update.message.reply_text("نام درس برای حذف:")
    return ASK_SUBJECT

async def clear_subject(update, context):
    subject = update.message.text.strip()
    scores = load_scores()

    if subject in scores:
        del scores[subject]
        save_scores(scores)
        await update.message.reply_text("نمرات این درس پاک شد ✔️")
    else:
        await update.message.reply_text("این درس در سیستم نبود ❌")

    return ConversationHandler.END

# -------- دریافت کد ملی دانش‌آموز --------
async def check_score(update, context):
    user_text = update.message.text.strip()

    if not user_text.isdigit():
        return await update.message.reply_text("لطفاً فقط کد ملی ارسال کنید.")

    national_id = user_text
    scores = load_scores()

    result = ""
    for lesson, data in scores.items():
        if national_id in data:
            result += f"{lesson}: {data[national_id]}\n"

    if result == "":
        await update.message.reply_text("هیچ نمره‌ای برای این کد ملی ثبت نشده ❌")
    else:
        await update.message.reply_text("نمرات شما:\n" + result)

# -------- اجرای برنامه --------
def main():
    # Conversation handler برای افزودن
    add_handler = ConversationHandler(
        entry_points=[CommandHandler("add", add)],
        states={
            ASK_SUBJECT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_subject)],
            ASK_LIST: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_list)]
        },
        fallbacks=[]
    )

    clear_handler = ConversationHandler(
        entry_points=[CommandHandler("clear", clear)],
        states={
            ASK_SUBJECT: [MessageHandler(filters.TEXT & ~filters.COMMAND, clear_subject)]
        },
        fallbacks=[]
    )

    app = ApplicationBuilder().token("8415546015:AAG-w0wPRXjUh1RQWDJSW98IEMAXUtC8Smw").build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(add_handler)
    app.add_handler(clear_handler)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_score))

    app.run_polling()

main()
