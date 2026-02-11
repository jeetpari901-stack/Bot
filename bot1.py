import os
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

# ===== CONFIG =====
TOKEN = os.getenv("7916765572:AAHAy_MScaQXj4icBfXJorNxCTHNgFVx-RQ")
ADMIN_ID = int(os.getenv("8189956093"))
UPI_ID = os.getenv("abhijeet999@fam")

# ===== PRODUCTS =====
products = {
    "p1": ("Premium Package - 1 Day", "₹140"),
    "p2": ("Premium Package - 7 Days", "₹340"),
    "p3": ("Premium Package - 30 Days", "₹1150"),
    "p4": ("Basic Package - 1 Day", "₹80"),
}

selected_product = {}
users_db = set()


# ===== START =====
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    users_db.add(user.id)

    keyboard = [
        [InlineKeyboardButton("💎 Premium 1 Day ₹140", callback_data="p1")],
        [InlineKeyboardButton("💎 Premium 7 Days ₹340", callback_data="p2")],
        [InlineKeyboardButton("🔥 Premium 30 Days ₹1150", callback_data="p3")],
        [InlineKeyboardButton("⚡ Basic 1 Day ₹80", callback_data="p4")],
        [InlineKeyboardButton("📞 Help", callback_data="help")],
    ]

    await update.message.reply_text(
        "🛍️ *WELCOME TO PREMIUM DIGITAL STORE*\n\nSelect a product:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


# ===== HELP PANEL =====
async def help_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    await query.message.reply_text(
        "📞 *HELP PANEL*\n\n"
        "1️⃣ Select product\n"
        "2️⃣ Pay via QR / UPI\n"
        "3️⃣ Send screenshot\n"
        "4️⃣ Wait for admin approval\n\n"
        "Need support? Contact admin.",
        parse_mode="Markdown",
    )


# ===== PRODUCT SELECT =====
async def product_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "help":
        await help_panel(update, context)
        return

    user_id = query.from_user.id
    product_name, price = products[query.data]
    selected_product[user_id] = query.data

    with open("qr.png", "rb") as qr:
        await query.message.reply_photo(
            photo=qr,
            caption=f"""
🛒 *PRODUCT SELECTED*

📦 {product_name}
💰 Price: {price}

💳 UPI ID:
`{UPI_ID}`

📸 Send payment screenshot after payment.
""",
            parse_mode="Markdown",
        )


# ===== SCREENSHOT HANDLER =====
async def screenshot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if user.id not in selected_product:
        return

    product_key = selected_product[user.id]
    product_name, price = products[product_key]

    # Forward screenshot
    await context.bot.forward_message(
        chat_id=ADMIN_ID,
        from_chat_id=update.message.chat_id,
        message_id=update.message.message_id,
    )

    await context.bot.send_message(
        ADMIN_ID,
        f"""
📥 *NEW PAYMENT*

👤 Name: {user.first_name}
🆔 ID: {user.id}

📦 Product: {product_name}
💰 Price: {price}

Send key:
/sendkey {user.id} YOUR_KEY
""",
        parse_mode="Markdown",
    )

    await update.message.reply_text(
        "✅ Screenshot received.\nPlease wait for admin approval."
    )


# ===== SEND KEY (ADMIN) =====
async def send_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    try:
        user_id = int(context.args[0])
        key = " ".join(context.args[1:])

        await context.bot.send_message(
            chat_id=user_id,
            text=f"""
🎉 *PAYMENT APPROVED*

🔑 Your Key:
`{key}`

Thank you for your purchase 💎
""",
            parse_mode="Markdown",
        )

        await update.message.reply_text("✅ Key sent successfully!")

    except:
        await update.message.reply_text("Usage:\n/sendkey USER_ID KEY")


# ===== BROADCAST =====
async def broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    message = " ".join(context.args)

    for user_id in users_db:
        try:
            await context.bot.send_message(user_id, message)
        except:
            pass

    await update.message.reply_text("📢 Broadcast sent!")


# ===== MAIN =====
app = ApplicationBuilder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("sendkey", send_key))
app.add_handler(CommandHandler("broadcast", broadcast))
app.add_handler(CallbackQueryHandler(product_select))
app.add_handler(MessageHandler(filters.PHOTO & ~filters.COMMAND, screenshot))

print("🚀 Store Bot Running...")
app.run_polling(close_loop=False)