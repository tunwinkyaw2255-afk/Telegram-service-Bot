import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

SERVICES = {
    "views": ("Telegram Post Views", "100K = 1,000 Ks"),
    "level": ("Telegram Channel Level Boost", "1 Month = 3,000 Ks"),
    "members": ("Telegram Premium Members", "100 = 4,000 Ks"),
    "myanmar": ("Telegram Myanmar Service", "100 = 1,000 Ks"),
}

orders = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(name, callback_data=key)]
        for key, (name, price) in SERVICES.items()
    ]
    await update.message.reply_text(
        "မင်္ဂလာပါ။ ဝယ်ယူလိုသော Service ကိုရွေးချယ်ပါ။",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def choose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    key = query.data
    name, price = SERVICES[key]

    orders[query.from_user.id] = {
        "service": name,
        "price": price
    }

    context.user_data["step"] = "link"

    await query.message.reply_text(
        f"ရွေးချယ်ထားသော Service: {name}\n"
        f"ဈေးနှုန်း: {price}\n\n"
        "Service လုပ်ဆောင်မည့် Link ကို ပို့ပေးပါ။"
    )

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    step = context.user_data.get("step")

    if step == "link":
        orders[user_id]["link"] = update.message.text
        context.user_data["step"] = "receipt"

        await update.message.reply_text(
            "KPay ဖြင့် ငွေလွှဲပြီး ပြေစာ Screenshot ပို့ပေးပါ။"
        )

    elif step == "receipt" and update.message.photo:
        order = orders[user_id]

        caption = (
            f"NEW ORDER\n"
            f"Customer: {update.effective_user.full_name}\n"
            f"User ID: {user_id}\n"
            f"Service: {order['service']}\n"
            f"Price: {order['price']}\n"
            f"Link: {order['link']}"
        )

        await context.bot.send_photo(
            chat_id=ADMIN_ID,
            photo=update.message.photo[-1].file_id,
            caption=caption,
            reply_markup=InlineKeyboardMarkup([
                [
                    InlineKeyboardButton(
                        "Approve",
                        callback_data=f"approve_{user_id}"
                    ),
                    InlineKeyboardButton(
                        "Reject",
                        callback_data=f"reject_{user_id}"
                    )
                ]
            ])
        )

        context.user_data["step"] = "waiting"
        await update.message.reply_text(
            "ပြေစာလက်ခံရရှိပါပြီ။ Admin စစ်ဆေးနေပါတယ်။"
        )

async def admin_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.from_user.id != ADMIN_ID:
        await query.message.reply_text("Admin only.")
        return

    action, user_id = query.data.split("_")
    user_id = int(user_id)

    if action == "approve":
        await context.bot.send_message(
            user_id,
            "ငွေလွှဲပြေစာကို Admin မှ အတည်ပြုပြီးပါပြီ။"
        )
    else:
        await context.bot.send_message(
            user_id,
            "ပြေစာကို ပြန်လည်စစ်ဆေးရန် လိုအပ်ပါတယ်။ Admin ကို ဆက်သွယ်ပါ။"
        )

    await query.edit_message_reply_markup(reply_markup=None)

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(choose, pattern=r"^(views|level|members|myanmar)$"))
    app.add_handler(CallbackQueryHandler(admin_action, pattern=r"^(approve|reject)_"))
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, message_handler))

    app.run_polling()

if __name__ == "__main__":
    main()
