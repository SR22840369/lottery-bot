
import os, asyncio, threading, re, requests
from http.server import BaseHTTPRequestHandler, HTTPServer
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes, ConversationHandler, MessageHandler, filters, CallbackQueryHandler
from bs4 import BeautifulSoup

TOKEN = "9094713293:AAGL_yTfiGmNzQ0NQA2yWad7J0GEySBM8VQ"
ASK_TICKET = 1

TODAY_RESULT = {"date": "29-11-2026", "first": "AB 123456 - 1 Crore", "second": "CD 789012 - 10 Lakh"}
WINNING = {"AB123456": ("1st Prize", "₹1,00,00,000")}

def main_menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🎯 Today's Result", callback_data="result"), InlineKeyboardButton("🎫 Ticket Check", callback_data="check")],
        [InlineKeyboardButton("🏆 Prize List", callback_data="prize"), InlineKeyboardButton("❓ Help", callback_data="help")],
    ])

def get_live_result():
    try:
        r = requests.get("https://www.keralalotteries.com/index.php/quick-view", timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(r.text, "html.parser")
        text = soup.get_text(" ", strip=True)[:1200]
        return f"🎯 Today's Live Result\n\n{text}"
    except:
        return None

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Vanakkam Mama! 🎉\nLottery Bot Live!", reply_markup=main_menu())

async def show_result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    live = get_live_result()
    if live:
        text = live
    else:
        text = f"🎯 Today's Result\n\n🥇 1st: {TODAY_RESULT['first']}\n🥈 2nd: {TODAY_RESULT['second']}\n\n(Net slow, backup result)"
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.message.reply_text(text, reply_markup=main_menu())
    else:
        await update.message.reply_text(text, reply_markup=main_menu())

async def show_prize(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "🏆 Prize List\n\n🥇 1st - ₹1 Crore\n🥈 2nd - ₹10 Lakh\n🥉 3rd - ₹1 Lakh"
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.message.reply_text(text, reply_markup=main_menu())
    else:
        await update.message.reply_text(text, reply_markup=main_menu())

async def show_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "❓ Help\n\n/result - Result\n/check - Ticket check\nFormat: AB 123456"
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.message.reply_text(text, reply_markup=main_menu())
    else:
        await update.message.reply_text(text, reply_markup=main_menu())

async def check_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.callback_query:
        await update.callback_query.answer()
    await (update.callback_query.message if update.callback_query else update.message).reply_text("🎫 Ticket number anuppu da! Ex: AB 123456")
    return ASK_TICKET

async def check_ticket(update: Update, context: ContextTypes.DEFAULT_TYPE):
    raw = update.message.text.strip().upper().replace(" ", "")
    if raw in WINNING:
        prize, amount = WINNING[raw]
        await update.message.reply_text(f"🎉 WIN MAMA!\n{prize} - {amount}", reply_markup=main_menu())
    else:
        await update.message.reply_text(f"😔 Win illa mama. Ticket: {raw}", reply_markup=main_menu())
    return ConversationHandler.END

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Cancel panniten", reply_markup=main_menu())
    return ConversationHandler.END

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    d = update.callback_query.data
    if d == "result": await show_result(update, context)
    elif d == "prize": await show_prize(update, context)
    elif d == "help": await show_help(update, context)
    elif d == "check":
        await check_start(update, context)
        return ASK_TICKET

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
    conv = ConversationHandler(entry_points=[CommandHandler("check", check_start), CallbackQueryHandler(button_handler, pattern="^check$")], states={ASK_TICKET: [MessageHandler(filters.TEXT & ~filters.COMMAND, check_ticket)]}, fallbacks=[CommandHandler("cancel", cancel)], allow_reentry=True)
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("result", show_result))
    app.add_handler(CommandHandler("prize", show_prize))
    app.add_handler(CommandHandler("help", show_help))
    app.add_handler(conv)
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling()

if __name__ == "__main__":
    main()
