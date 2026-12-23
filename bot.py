import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ContextTypes, filters
)

TOKEN = os.getenv("9146145885:AAHpFUPDZUnCv1osrEsDKimsMN3N6fUOpoM")
ADMIN_ID = int(os.getenv("7104077346", "0"))

SERVICES = {
    "views": ("Telegram Post Views", "100K = 1,000 Ks"),
    "level": ("Telegram Channel Level Boost", "1 Month = 3,000 Ks"),
    "members": ("Telegram Premium Members", "100 = 4,000 Ks"),
    "myanmar": ("Telegram Myanmar Service", "100 = 1,000 Ks"),
}

orders = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(n, callback_data=k)]
        for k, (n, p) in SERVICES.items()
    ]
    await update.message.reply_text(
        "မင်္ဂလာပါ။ ဝယ်ယူလိုသော Service ရွေးပါ။",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def choose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    name, price = SERVICES[q.data]
    orders[q.from_user.id] = {"service": name, "price": price}
    context.user_data["step"] = "link"

    await q.message.reply_text(
        f"{name}\nဈေးနှုန်း: {price}\n\nService Link ပို့ပါ။"
    )

async def messages(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    step = context.user_data.get("step")

    if step == "link":
        orders[uid]["link"] = update.message.text
        context.user_data["step"] = "receipt"
        await update.message.reply_text(
            "ငွေလွှဲပြီး ပြေစာ Screenshot ပို့ပါ။"
        )

    elif step == "receipt" and update.message.photo:
        order = orders[uid]

        await context.bot.send_photo(
            ADMIN_ID,
            update.message.photo[-1].file_id,
            caption=(
                f"NEW ORDER\n"
                f"Customer ID: {uid}\n"
                f"Service: {order['service']}\n"
                f"Price: {order['price']}\n"
                f"Link: {order['link']}"
            ),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("Approve", callback_data=f"approve_{uid}"),
                InlineKeyboardButton("Reject", callback_data=f"reject_{uid}")
            ]])
        )

        context.user_data["step"] = "waiting"
        await update.message.reply_text("ပြေစာလက်ခံရရှိပါပြီ။ Admin စစ်ဆေးနေပါတယ်။")

async def admin_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    if q.from_user.id != ADMIN_ID:
        return

    action, uid = q.data.split("_")
    uid = int(uid)

    if action == "approve":
        await context.bot.send_message(uid, "Admin မှ ငွေလွှဲပြေစာ အတည်ပြုပြီးပါပြီ။")
    else:
        await context.bot.send_message(uid, "ပြေစာကို ပြန်လည်စစ်ဆေးရန် လိုအပ်ပါတယ်။")

    await q.edit_message_reply_markup(reply_markup=None)

def main():
    if not TOKEN or not ADMIN_ID:
        raise ValueError("BOT_TOKEN နှင့် ADMIN_ID ထည့်ပါ။")

    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(choose, pattern="^(views|level|members|myanmar)$"))
    app.add_handler(CallbackQueryHandler(admin_action, pattern="^(approve|reject)_"))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, messages))
    app.run_polling()

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
