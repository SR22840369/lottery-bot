
import os, asyncio, threading, re
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, ConversationHandler, MessageHandler, filters, CallbackQueryHandler

TOKEN = "9094713293:AAGL_yTfiGmNzQ0NQA2yWad7J0GEySBM8VQ"
ASK_TICKET = 1

# === INGA RESULT-A MAATHU MAMA ===
# Daily itha maathina pothum
TODAY_RESULT = {
    "date": "29-11-2026",
    "lottery": "Kerala Win-Win W-850",
    "first": "AB 123456 - 1 Crore",
    "second": "CD 789012 - 10 Lakh",
    "third": "EF 345678, GH 901234 - 1 Lakh",
    "consolation": "AB 123457 - 5000",
}

# Ticket check-ku winning numbers
WINNING = {
    "AB123456": ("1st Prize", "₹1,00,00,000"),
    "CD789012": ("2nd Prize", "₹10,00,000"),
    "EF345678": ("3rd Prize", "₹1,00,000"),
    "GH901234": ("3rd Prize", "₹1,00,000"),
}

def main_menu():
    kb = [
        [InlineKeyboardButton("🎯 Today's Result", callback_data="result"),
         InlineKeyboardButton("🎫 Ticket Check", callback_data="check")],
        [InlineKeyboardButton("🏆 Prize List", callback_data="prize"),
         InlineKeyboardButton("❓ Help", callback_data="help")],
    ]
    return InlineKeyboardMarkup(kb)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Vanakkam Mama! 🎉\nLottery Bot Live!\n\nKeela button-a click pannu:",
        reply_markup=main_menu()
    )

async def show_result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = f"🎯 **Today's Result**\n\n📅 Date: {TODAY_RESULT['date']}\n🎲 Lottery: {TODAY_RESULT['lottery']}\n\n🥇 1st: {TODAY_RESULT['first']}\n🥈 2nd: {TODAY_RESULT['second']}\n🥉 3rd: {TODAY_RESULT['third']}\n🎁 Consolation: {TODAY_RESULT['consolation']}"
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.message.reply_text(text, reply_markup=main_menu())
    else:
        await update.message.reply_text(text, reply_markup=main_menu())

async def show_prize(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "🏆 **Prize List**\n\n🥇 1st - ₹1 Crore\n🥈 2nd - ₹10 Lakh\n🥉 3rd - ₹1 Lakh\n🏅 4th - ₹5000\n🎁 5th - ₹1000\n🎁 6th - ₹500\n🎁 7th - ₹100"
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.message.reply_text(text, reply_markup=main_menu())
    else:
        await update.message.reply_text(text, reply_markup=main_menu())

async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "❓ **Help**\n\n/result - Today's result\n/check - Ticket check pannu\n/prize - Prize list\n\nTicket format: AB 123456"
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.message.reply_text(text, reply_markup=main_menu())
    else:
        await update.message.reply_text(text, reply_markup=main_menu())

async def check_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    if q:
        await q.answer()
        await q.message.reply_text("🎫 Un ticket number-a anuppu da!\nFormat: `AB 123456`\nCancel panna /cancel nu anuppu")
    else:
        await update.message.reply_text("🎫 Un ticket number-a anuppu da!\nFormat: `AB 123456`")
    return ASK_TICKET

async def check_ticket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw = update.message.text.strip().upper().replace(" ", "").replace("-", "")
    if not re.match(r"^[A-Z]{2}\d{6}$", raw):
        await update.message.reply_text("❌ Format thappu da! `AB 123456` maari anuppu.")
        return ASK_TICKET

    if raw in WINNING:
        prize, amount = WINNING[raw]
        await update.message.reply_text(f"🎉🎉 JACKPOT MAMA!!!\n\n🎫 Ticket: {raw}\n🏆 {prize} WIN pannita!\n💰 Amount: {amount}\n\nScreenshot eduthu vechiko!", reply_markup=main_menu())
    else:
        # Last 4 digits match check - consolation feel
        last4 = raw[-4:]
        near = [k for k in WINNING if k[-4:] == last4]
        if near:
            await update.message.reply_text(f"😮 Ayoo close da!\nTicket: {raw}\nLast 4 digits match aaguthu, aana full number illa. Next time pakka win!", reply_markup=main_menu())
        else:
            await update.message.reply_text(f"😔 Sorry mama, win illa.\nTicket: {raw}\n\nAdutha ticket try pannu, luck varum!", reply_markup=main_menu())
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Cancel panniten da.", reply_markup=main_menu())
    return ConversationHandler.END

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    data = update.callback_query.data
    if data == "result": await show_result(update, context)
    elif data == "prize": await show_prize(update, context)
    elif data == "help": await show_help(update, context)
    elif data == "check":
        await check_start(update, context)
        return ASK_TICKET

# Render Free-ku web server
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"Bot is Live!")
    def log_message(self, *args): pass

def run_web():
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), Handler).serve_forever()

def main():
    threading.Thread(target=run_web, daemon=True).start()
    loop = asyncio.new_event_loop(); asyncio.set_event_loop(loop)
    app = Application.builder().token(TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("check", check_start), CallbackQueryHandler(button_handler, pattern="^check$")],
        states={ASK_TICKET: [MessageHandler(filters.TEXT & ~filters.COMMAND, check_ticket)]},
        fallbacks=[CommandHandler("cancel", cancel)],
        allow_reentry=True,
    )
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("result", show_result))
    app.add_handler(CommandHandler("prize", show_prize))
    app.add_handler(CommandHandler("help", show_help))
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling()

if __name__ == "__main__":
    main()
